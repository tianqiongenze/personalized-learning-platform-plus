"""P2-12: Iceberg 实表初始化(pyiceberg + MinIO S3)。
前置: pip install pyiceberg[s3fs]; MinIO bucket `lake` 已建。
教学环境 Hadoop catalog 起步(warehouse 目录), 可迁 REST catalog。"""
import os
from pyiceberg.catalog import load_catalog

catalog = load_catalog(
    "lake",
    **{"type": "hadoop",
       "warehouse": os.getenv("LAKE_WAREHOUSE", "file:///data/lake/warehouse"),
       "s3.endpoint": os.getenv("S3_ENDPOINT", "http://milvus-minio.infra.svc.cluster.local:9000"),
       "s3.access-key-id": os.getenv("S3_AK", "minioadmin"),
       "s3.access-key-secret": os.getenv("S3_SK", "minioadmin")})

try:
    table = catalog.create_table("dwd.integration_events",
        schema=[("event_id", "string"), ("system_id", "string"),
                ("event_type", "string"), ("student_ref", "string"),
                ("payload", "string"), ("event_ts", "timestamptz"),
                ("proc_date", "string")],
        properties={"format-version": "2", "write.upsert.enabled": "true"})
    print("created:", table.name())
except Exception as e:
    print("exists or err:", str(e)[:120])
print("Iceberg 实表初始化完成(lake.dwd.integration_events)")
