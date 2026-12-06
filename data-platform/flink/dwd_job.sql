-- Flink SQL: 流批一体默认作业(ADR-102)
-- 源: Pulsar integration/* 事件 → 湖: Iceberg lake.dwd.*(v2 MOR)
-- 提交: flink/bin/sql-client.sh -f dwd_job.sql (依赖 flink-iceberg/pulsar connector jars)

-- Iceberg catalog(Hadoop catalog 教学环境起步, 可迁 REST)
CREATE CATALOG lake WITH (
  'type' = 'iceberg',
  'catalog-type' = 'hadoop',
  'warehouse' = 's3a://lake/warehouse',
  's3.endpoint' = 'http://milvus-minio.infra.svc.cluster.local:9000',
  's3.access-key-id' = 'minioadmin',
  's3.access-key-secret' = 'minioadmin'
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
  'write.upsert.enabled' = 'true',
  'write.distribution-mode' = 'hash',
  'table.exec.sink.upsert-materialize' = 'NONE'
);

-- Pulsar 源表(flink-pulsar connector)
CREATE TABLE integration_source (
  event_id     STRING,
  system_id    STRING,
  event_type   STRING,
  student_ref  STRING,
  payload      STRING,
  event_ts     TIMESTAMP(3)
) WITH (
  'connector' = 'pulsar',
  'service-url' = 'pulsar://pulsar-broker.infra.svc.cluster.local:6650',
  'admin-url' = 'http://pulsar-broker.infra.svc.cluster.local:8080',
  'topics' = 'integration/jw,integration/fanya,integration/training,integration/contest,integration/enterprise,integration/cert,integration/career,integration/student-affair,integration/library,integration/oa',
  'scan.startup.mode' = 'latest'
);

-- 流写: 事件→DWD(默认引擎路径; 与 data-platform microbatch 写同一物理表)
INSERT INTO lake.dwd.integration_events
SELECT event_id, system_id, event_type, student_ref, payload,
       event_ts, DATE_FORMAT(event_ts, 'yyyy-MM-dd') AS proc_date
FROM integration_source;
