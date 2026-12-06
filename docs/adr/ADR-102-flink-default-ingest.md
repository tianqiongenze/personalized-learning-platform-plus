# ADR-102: Flink 作为流批一体默认实现(用户裁定), 微批降级为可配置可选项
状态: Accepted | 日期: 2026-12-06 | 决策人: 用户(明确指令"完整完全引入 Flink 作为默认实现")

## 背景
阶段16 评审曾裁定"当前数据量不需 Flink"(微批 1min append 足够)。用户裁定覆盖该建议: **Flink 为默认实现**, 旧微批实现保留为可选可配置项。

## 决策
1. 部署 Flink Session Cluster(JobManager+TaskManager) 于 infra ns;
2. 流批一体默认路径: adapter 事件 → Pulsar `integration/{system}` → **Flink SQL 作业** → Iceberg lake.dwd/lake.ads;
3. 旧实现保留: data-platform `INGEST_ENGINE` env(`flink` 默认 | `microbatch` 可选), microbatch 直写 Iceberg 路径代码保留;
4. Flink SQL 作业源码入仓 `data-platform/flink/`(建表 DDL+插入作业, SQL 文件+提交脚本);
5. 演进触发条件(评审报告原文保留): 数据量/延迟要求变化时 Flink 天然承接, 上层无感。

## 后果
- 正: 流批一体完整工业形态(event-time 状态/多表 join/exactly-once checkpoint); 用户裁定达成; 大规模数据就绪。
- 负: +2 长驻组件(JM/TM 各 1 资源位), 运维复杂度上升——通过 Flink Web UI(8081)+Prometheus 指标缓解。
- Supersedes: 评审报告"当前阶段不需 Flink"建议 | 关联: ADR-103
