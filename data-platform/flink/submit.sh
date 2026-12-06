#!/bin/sh
# Flink SQL 作业提交(默认流批引擎; 镜像 base/flink:1.18-iceberg 已内置
#   iceberg-flink-runtime-1.18-1.9.2 / flink-connector-kafka-3.2.0 / kafka-clients-3.7.0 / flink-shaded-hadoop-2-uber)
# 源: Pulsar Kafka 协议 handler(6650, kafka connector 直连) → 湖: Iceberg lake.dwd(本地 emptyDir warehouse, 可迁 S3A)
set -e
POD=$(kubectl -n infra get pods -l app=flink,component=jobmanager -o jsonpath="{.items[0].metadata.name}")
kubectl -n infra cp "$(dirname "$0")/dwd_job.sql" "$POD:/opt/flink/dwd_job.sql"
kubectl -n infra exec "$POD" -c jobmanager -- sh -c "cd /opt/flink && timeout 300 bin/sql-client.sh -f dwd_job.sql"
# 作业状态校验(Flink REST)
curl -s http://10.167.2.175:30181/jobs | python3 -c "import json,sys; d=json.load(sys.stdin); print('jobs:', [(j['id'][:8], j['status']) for j in d.get('jobs',[])])"
