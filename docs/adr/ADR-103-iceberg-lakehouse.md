# ADR-103: 数据湖表格式选 Iceberg(v2 MOR), 否决 Delta Lake/Hudi
状态: Accepted | 日期: 2026-12-06

## 背景
申报书①要求数据中台统一存储。候选: Iceberg / Delta Lake / Hudi。

## 决策
**Iceberg v2(MOR)**。理由(2026-12 联网核实):
1. Iceberg 1.12.0 为生态中心: REST Catalog 一等公民规范、PyIceberg 官方 Python 实现、Flink/Spark/Trino/StarRocks 全引擎支持;
2. 引擎中立(不强绑 Spark 生态, 与本项目 Java(Python)栈无耦合) — Delta 强绑 Databricks/Spark, Hudi 社区活跃度下降;
3. hidden partitioning/schema evolution/time travel/branching 支持 Data Agent 可复现查询与审计;
4. 本仓 Python 侧用 PyIceberg, Java/Flink 侧原生支持。

## 后果
- 正: 多引擎同表并发安全; 学环境单机 catalog 起步后可平滑迁 REST catalog。
- 负: 需要 MinIO bucket 规划与 compaction 运维(已列 P2-4 自动化)。
- Supersedes: 无 | 关联: ADR-102
