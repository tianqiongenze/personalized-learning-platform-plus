# 数据中台架构设计(TOGAF ADM)——Data Agent·流批一体·Iceberg 湖·10 外部系统对接
> 版本 v1.0 | 2026-12-05 | 依据申报书①"多源教育数据融合与治理体系构建" | TEI embedding(NodePort 30137, 1024 维)已接入
> 方法:TOGAF ADM——A(架构愿景)→B(业务架构)→C(数据架构)→D(应用架构)→E(技术架构)→迁移治理

## Phase A: 架构愿景(Architecture Vision)

**干系人与诉求**: 教务处(数据权威)/学生(个性化服务)/企业(人才画像)/平台(AI 生成底座)。
**能力缺口基线(现状实测)**:
| 能力 | 现状 | 目标 |
|---|---|---|
| Data Agent(自然语言数据问答/自主取数) | ✗ 无 | ✅ NL2SQL+多表编排+可解释 |
| 流批一体 | ✗ 仅 Pulsar 流事件, 批处理为临时脚本 | ✅ 同一存储层(Iceberg)流写+批读,Flink SQL 统一 |
| 数据湖 | ✗ 无(Iceberg) | ✅ Iceberg 表格式(MOR), TiDB=操作库, Iceberg=分析湖 |
| 10+ 系统对接 | ✗ 仅采集器接口位 | ✅ 10 adapter 全实现+联调 |

## Phase B: 业务架构

### B.1 十大外部系统清单(申报书①实名单)
| # | 系统 | 数据域 | 主对接物 | 方向 | 同步模式 |
|---|---|---|---|---|---|
| 1 | 教务系统 | 学生/课程/成绩/课表 | 学生成绩变更、开课计划 | 双向(取数+回写学分) | CDC 增量(流)+每日全量对账(批) |
| 2 | 超星泛雅(在线课程) | 课程资源/学习行为 | 观看进度、资源元数据 | 单向拉取 | Webhook 事件(流)+周全量(批) |
| 3 | 实训系统 | 实训任务/工位/提交 | 实训完成与评分 | 双向 | 事件(流)+对账(批) |
| 4 | 竞赛系统 | 赛项/获奖/团队 | 获奖记录→学分互认 | 单向拉取 | 事件(流)+月对账(批) |
| 5 | 企业实践系统 | 岗位/实习/企业评价 | 实习鉴定→学分+画像 | 双向 | 事件(流)+月对账(批) |
| 6 | 1+X 技能等级证书平台 | 证书/考核 | 证书获取→学分互认 | 单向拉取 | 事件(流)+季对账(批) |
| 7 | 招生就业系统 | 生源/就业去向 | 就业岗位志向→推荐 | 单向拉取 | 每日批 |
| 8 | 学工系统 | 资助/心理/请假 | 风险信号(脱敏) | 单向拉取 | 每日批(分级脱敏) |
| 9 | 图书馆系统 | 借阅/电子资源 | 阅读行为→画像 | 单向拉取 | 每日批 |
| 10 | OA 协同办公 | 通知/流程 | 教学通知→平台消息 | 单向推送 | 事件(流) |

### B.2 业务流程(学生学分互认闭环)
竞赛系统获奖事件 → adapter(流)→ Pulsar `integration/credit-evidence` → data-platform 规则引擎(申报书⑤学分折算) → TiDB credit_records → PLPP 学分页展示;同时 Iceberg 落湖供学期末批对账。

## Phase C: 数据架构

### C.1 分层
- **ODL(操作数据层)**: TiDB 五库(现状保留,OLTP);
- **LZ(贴源层)**: Iceberg 表 `lake.raw.{system}_{table}`(append-only, 原样落湖);
- **DWD(明细层)**: `lake.dwd.*`(清洗/脱敏/统一学号编码, Flink 流批一体作业);
- **ADS(应用层)**: `lake.ads.student_profile_daily` 等物化视图供 Data Agent 检索。

### C.2 Iceberg 表规范
- 格式 v2(MOR), 分区 `days(ts)`, 快照保留 7 天;
- catalog: REST(Hive-Metastore 兼容位, 教学环境用 Hadoop catalog 起步);
- 脱敏分级: `raw` 不出中台; `dwd` 手机号/身份证掩码; `ads` 仅聚合。

### C.3 元数据与血缘
- 每张 Iceberg 表注册元数据行(source_system/etl_job/schema_version/敏感级);
- Data Agent 回答时必须输出血缘(用了哪些表)——可解释性(申报书② LIME/SHAP 同源精神)。

## Phase D: 应用架构

### D.1 data-platform 服务(新建, Python FastAPI)
| 模块 | 职责 | 技术 |
|---|---|---|
| `adapter-kit` | 10 系统统一接入框架: BaseAdapter(pull_stream/pull_batch/health) | 每系统一个子类, 契约测试 |
| `stream-ingest` | Pulsar 消费→Iceberg append(微批 1min) | pulsar-client + pyiceberg |
| `batch-recon` | 对账作业(全量 diff→补录) | pyiceberg scan + TiDB |
| `data-agent` | NL 问答→受控 SQL 生成(白名单表+只读)→执行→血缘回显 | TEI embedding(30137) 语义检索表目录 + qwen3 NL2SQL + SQLGuard |
| `credit-rules` | 岗课赛证学分折算规则引擎(申报书⑤) | 规则表驱动 |
| `governance` | 元数据注册/脱敏策略/质量巡检 | 声明式 YAML |

### D.2 Data Agent 设计(对标"是否支持 Data Agent")
- 入口 `POST /api/v1/agent/data-query {question, studentId?}`;
- 流程: 意图识别→表召回(TEI 向量, 表目录 1024 维)→SQL 生成(LLM, 只读 SELECT, 白名单 ads/dwd)→SQLGuard 校验(禁 DML/禁 raw)→执行→结果+血缘+SQL 回显(可解释);
- 安全: 只读账号; 超时 5s; 行数上限 1000; 全审计。

### D.3 流批一体设计(对标"是否支持流批一体")
- **统一存储**: 流(adapter 事件)与批(对账脚本)都写同一 Iceberg 表;
- **统一计算**: DWD 清洗作业同一份 SQL 语义, 流式微批(1min)与批(每日)共用;
- **统一服务**: Data Agent/推荐/生成读同一 ADS 层, 不区分流批来源。

## Phase E: 技术架构

| 层 | 选型 | 教学环境落地 |
|---|---|---|
| 湖存储 | Iceberg v2 on MinIO(S3 API) | 复用 milvus-minio(独立 bucket `lake`) |
| 表格式 | pyiceberg 0.8(REST/Hadoop catalog) | 单机 catalog 起步 |
| 流 | Pulsar 3.x(现有) | platform/edu + integration/* 主题族 |
| 批 | Flink SQL 位(声明式)/简化为 pyiceberg 批作业 | 教学环境批优先, Flink 接口位预留 |
| Data Agent LLM | qwen3(ollama-worker, 经 ollama-v1-proxy) + TEI 30137 | 已就绪 |
| 部署 | data-platform Deployment + Service(k8s/base/data-platform.yaml) | 1 副本起步 |

### E.1 十系统适配器契约(统一)
```python
class BaseAdapter:
    system_id: str            # jw/fanya/training/contest/enterprise/cert/career/student-affair/library/oa
    def health() -> bool
    def pull_stream(since) -> list[Event]     # 流增量(事件)
    def pull_batch(day) -> list[Record]       # 批全量/对账
    def push(event) -> Ack                    # 回写(学分/消息), 仅教务/实训实现
```
- 每系统一个 `adapters/{system_id}.py` + `contract_test_{system_id}.py`;
- 真实系统未开放 API 时: **Mock-Upstream 模式**(显式 MOCK 标注, 供联调) + `simulation/` 内置真实结构模拟器(生产域 Mock 零残留铁律: mock 只存在于测试/模拟域)。

## 迁移与治理(Phase F)
- 冲刺1: 湖底座+3 adapter(教务/超星/实训)+Data Agent MVP;
- 冲刺2: 其余 7 adapter+学分规则引擎+对账;
- 冲刺3: 联调联测+压测+文档回写。
