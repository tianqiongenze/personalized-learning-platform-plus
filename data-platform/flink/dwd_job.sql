-- Flink SQL: 流批一体默认作业(ADR-102)
-- 源: Pulsar integration/* 事件 → 湖: Iceberg lake.dwd.*(v2 MOR)
-- 提交: flink/bin/sql-client.sh -f dwd_job.sql (依赖 flink-iceberg/pulsar connector jars)

-- Iceberg catalog(Hadoop catalog 教学环境起步, 可迁 REST)
-- 教学环境: 本地 PVC warehouse(可迁 S3A: 把 warehouse 改 s3a://lake/warehouse 并取消注释 s3.*)
CREATE CATALOG lake WITH (
  'type' = 'iceberg',
  'catalog-type' = 'hadoop',
  'warehouse' = 'file:///data/lake/warehouse'
  -- 'warehouse' = 's3a://lake/warehouse',
  -- 's3.endpoint' = 'http://milvus-minio.infra.svc.cluster.local:9000',
  -- 's3.access-key-id' = 'minioadmin',
  -- 's3.access-key-secret' = 'minioadmin'
);

-- DWD 明细表(v2 MOR, 按日分区)
CREATE TABLE IF NOT EXISTS lake.dwd.integration_events (
  event_id     STRING,
  system_id    STRING,
  event_type   STRING,
  student_ref  STRING,
  payload      STRING,
  event_ts     TIMESTAMP(3),
  proc_date    STRING
) PARTITIONED BY (proc_date) WITH (
  'format-version' = '2',
  'write.distribution-mode' = 'hash'
);

-- Pulsar 源表(flink-pulsar connector)
-- 源表: Pulsar 接入两条路径(二选一):
--  a) flink-pulsar connector(需 streamnative repo jars, 生产推荐);
--  b) kafka 协议 handler(需 broker 启用 kafkaProtocolHandler, 当前教学集群未启用 → 用 a)
-- 当前教学环境数据量用 microbatch 可选引擎写同一表(见 data-platform INGEST_ENGINE)
CREATE TABLE integration_source (
  `value` STRING
) WITH (
  'connector' = 'kafka',
  'properties.bootstrap.servers' = 'pulsar-broker.infra.svc.cluster.local:6650',
  'topic' = 'persistent://public/default/integration-jw',
  'properties.group.id' = 'flink-dwd-group',
  'scan.startup.mode' = 'latest-offset',
  'value.format' = 'raw',
  'format' = 'raw'
);

-- 流写: 事件→DWD(默认引擎路径; 与 data-platform microbatch 写同一物理表)
INSERT INTO lake.dwd.integration_events
SELECT
  MD5(`value`)                    AS event_id,
  JSON_VALUE(`value`, '$.system_id')   AS system_id,
  JSON_VALUE(`value`, '$.event_type')  AS event_type,
  JSON_VALUE(`value`, '$.student_ref') AS student_ref,
  `value`                          AS payload,
  CURRENT_TIMESTAMP                AS event_ts,
  DATE_FORMAT(CURRENT_TIMESTAMP, 'yyyy-MM-dd') AS proc_date
FROM integration_source;
