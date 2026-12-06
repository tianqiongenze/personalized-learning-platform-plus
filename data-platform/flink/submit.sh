#!/bin/sh
# Flink SQL 作业提交(默认流批引擎)
# 前置: flink-iceberg + flink-pulsar connector jars 已放入 ${FLINK_HOME}/lib
# 1) 提交作业
kubectl -n infra exec deploy/flink-jobmanager -- \
  /opt/flink/bin/sql-client.sh -f /flink/dwd_job.sql
# 2) 校验作业运行
kubectl -n infra exec deploy/flink-jobmanager -- \
  curl -s http://localhost:8081/jobs | python3 -c "import json,sys; d=json.load(sys.stdin); print('jobs:', [(j['id'], j['status']) for j in d.get('jobs',[])])"
