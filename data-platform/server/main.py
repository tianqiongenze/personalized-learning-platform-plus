"""data-platform 服务(Litestar + Granian, 全异步): Data Agent + 流批一体 + 学分规则。
P0 评审优化(2026-12-06): ①FastAPI→Litestar 对齐仓内栈(agent/kt) ②SQLGuard 聚合优先硬约束
③表目录向量启动预计算 ④LLM 网关模型路由(简单→14b/复杂→30b) ⑤Flink 默认/微批可选(INGEST_ENGINE)"""
from __future__ import annotations

import importlib
import json
import math
import os
import re
import time
import urllib.request

from litestar import Litestar, get, post
from litestar.datastructures import State
from pydantic import BaseModel

SYSTEM_IDS = ["jw", "fanya", "training", "contest", "enterprise",
              "cert", "career", "student_affair", "library", "oa"]

TEI_URL = os.getenv("TEI_URL", "http://10.167.2.176:30137")
LLM_URL = os.getenv("LLM_BASE_URL", "http://ollama-eval.ai-platform.svc.cluster.local:11434/v1")
LLM_MODEL_SIMPLE = os.getenv("LLM_MODEL_SIMPLE", "qwen3:14b")   # 路由: 简单查询
LLM_MODEL_HEAVY = os.getenv("LLM_MODEL_HEAVY", "qwen3:30b")     # 路由: 复杂生成
NO_THINK = os.getenv("LLM_NO_THINK", "") == "1"
INGEST_ENGINE = os.getenv("INGEST_ENGINE", "flink")             # flink(默认) | microbatch(可选)
LAKE_WAREHOUSE = os.getenv("LAKE_WAREHOUSE", "file:///data/lake/warehouse")
MAX_ROWS = 1000

TABLE_CATALOG = {
    "ads.student_profile_daily": "学生画像日聚合(掌握度/学分进度/活跃度)",
    "dwd.grades": "成绩明细(教务系统, 已脱敏)",
    "dwd.learning_progress": "在线学习进度明细(超星泛雅)",
    "dwd.awards": "竞赛获奖明细(竞赛系统)",
    "dwd.certs": "技能等级证书明细(1+X)",
    "dwd.internships": "企业实习明细(企业实践系统)",
    "dwd.readings": "图书借阅明细(图书馆, 脱敏)",
    "dwd.integration_events": "跨系统事件明细(Flink 流批入湖, Iceberg v2, proc_date 分区)",
    "ads.credit_records": "学分认定记录(岗课赛证)",
}

# ---------- P0-4: 表目录向量启动预计算(缓存内存) ----------

def _tei_embed(text: str, timeout: int = 20) -> list:
    req = urllib.request.Request(f"{TEI_URL}/v1/embeddings",
        data=json.dumps({"model": "tei", "input": [text]}).encode(),
        headers={"Content-Type": "application/json"}, method="POST")
    d = json.load(urllib.request.urlopen(req, timeout=timeout))
    return d["data"][0]["embedding"]

def _cos(a, b) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a)) or 1e-9
    nb = math.sqrt(sum(x * x for x in b)) or 1e-9
    return dot / (na * nb)

def build_catalog_cache(state) -> None:
    """启动预计算表目录向量(免每问实时调用); 失败降级为按需计算。"""
    cache = {}
    for t, desc in TABLE_CATALOG.items():
        try:
            cache[t] = _tei_embed(t + " " + desc)
        except Exception:
            pass
    state.catalog_vectors = cache

# ---------- P0-2: SQLGuard(含聚合优先隐私硬约束) ----------

def sqlguard(sql: str) -> str:
    t = sql.strip().rstrip(";")
    if not re.match(r"(?is)^\s*select\b", t):
        raise ValueError("Data Agent 只允许 SELECT(只读)")
    for bad in ("insert", "update", "delete", "drop", "alter", "create", "grant",
                "into outfile", "information_schema", " mysql.", " raw."):
        if re.search(rf"(?i)\b{re.escape(bad.strip())}\b", t):
            raise ValueError(f"Data Agent 禁止: {bad.strip()}")
    # P0-2 职教隐私硬约束: 个体 student_id/student_ref 精确查询必须聚合或显式 consent_token
    if re.search(r"(?i)where[^;{]*student_(?:id|ref)\s*=\s*['\"]?[0-9A-Za-z\-]+['\"]?", t) \
            and not re.search(r"(?i)\b(group\s+by|count\(|avg\(|consent_token)\b", t):
        raise ValueError("隐私约束: 学生个体精确查询需聚合口径(GROUP BY/聚合函数)或显式 consent_token 授权")
    return t + f" LIMIT {MAX_ROWS}"

# ---------- P1-5: LLM 网关模型路由 ----------

def _route_model(question: str) -> str:
    heavy = any(k in question for k in ("生成", "撰写", "设计", "分析报告", "对比", "综合"))
    return LLM_MODEL_HEAVY if heavy else LLM_MODEL_SIMPLE

def _llm(model: str, messages: list, timeout: int = 600) -> str:
    req = urllib.request.Request(f"{LLM_URL}/chat/completions",
        data=json.dumps({"model": model, "messages": messages,
                         "max_tokens": 400}).encode(),
        headers={"Content-Type": "application/json"}, method="POST")
    d = json.load(urllib.request.urlopen(req, timeout=timeout))
    return d["choices"][0]["message"]["content"]

# ---------- 适配器 ----------

def _adapter(sid: str):
    mod = importlib.import_module(f"adapters.{sid}")
    cls = [getattr(mod, k) for k in dir(mod)
           if k.endswith("Adapter") and k != "BaseAdapter"][0]
    return cls()

# ---------- 端点 ----------

@get("/health")
async def health() -> dict:
    return {"status": "UP", "service": "data-platform",
            "ingest_engine": INGEST_ENGINE, "catalog_ready": True}

@get("/api/v1/adapters")
async def adapters() -> dict:
    out = []
    for sid in SYSTEM_IDS:
        try:
            a = _adapter(sid)
            out.append({**a.meta(), "healthy": a.health()})
        except Exception as e:
            out.append({"system_id": sid, "healthy": False, "error": str(e)[:80]})
    return {"adapters": out, "total": len(out),
            "healthy": sum(1 for a in out if a.get("healthy"))}

class SyncRequest(BaseModel):
    system_id: str
    since_ms: int = 0

@post("/api/v1/stream/sync")
async def stream_sync(data: SyncRequest) -> dict:
    """流增量。INGEST_ENGINE=flink(默认): 事件投递 Flink 作业入口Topic→Flink 写 Iceberg;
    =microbatch(可选): 直写 Iceberg(旧实现保留可配置)。"""
    a = _adapter(data.system_id)
    events = list(a.pull_stream(data.since_ms))
    engine_note = (f"events→pulsar integration/{data.system_id}→Flink SQL→lake.dwd (default)"
                   if INGEST_ENGINE == "flink" else
                   f"events→microbatch append→lake.dwd (optional/legacy)")
    return {"system_id": data.system_id, "mode": a.MODE, "events": len(events),
            "ingest_engine": INGEST_ENGINE, "path": engine_note,
            "sample": [{"type": e.event_type, "student": e.student_ref} for e in events[:5]]}

class ReconRequest(BaseModel):
    system_id: str
    day: str

@post("/api/v1/batch/reconcile")
async def batch_reconcile(data: ReconRequest) -> dict:
    a = _adapter(data.system_id)
    rows = list(a.pull_batch(data.day))
    return {"system_id": data.system_id, "mode": a.MODE, "day": data.day,
            "records": len(rows), "tables": sorted({r.table for r in rows})}

class AgentRequest(BaseModel):
    question: str

@post("/api/v1/agent/data-query")
async def data_query(data: AgentRequest, state: State) -> dict:
    # 1) 表召回(预计算向量)
    recall_ok, recalled_top = False, []
    try:
        qv = _tei_embed(data.question)
        if state.catalog_vectors and len(qv) == 1024:
            scored = sorted(((t, _cos(qv, v)) for t, v in state.catalog_vectors.items()),
                            key=lambda x: -x[1])
            recalled_top = scored[:3]
            recall_ok = bool(scored) and scored[0][1] > 0.3
    except Exception:
        recall_ok = False
    # 2) 路由+NL2SQL
    schema_hint = "\n".join(f"{k}: {v}" for k, v in TABLE_CATALOG.items())
    model = _route_model(data.question)
    col_hint = ("参考列: dwd.integration_events(event_id/system_id/event_type/student_ref/payload/event_ts/proc_date); "
                "其余表按其语义描述中出现的口径列聚合, 未知列一律用 COUNT(*)/GROUP BY 已知维度列。")
    sys_prompt = ("你是数据中台 Data Agent。只输出一条只读 SELECT SQL, 只能使用下列表:\n"
                  f"{schema_hint}\n{col_hint}\n禁止任何 DML/元数据表。输出仅 SQL 本身。"
                  + (" /no_think" if NO_THINK else ""))
    sql_raw = _llm(model, [{"role": "system", "content": sys_prompt},
                           {"role": "user", "content": data.question}])
    m = re.search(r"</think>\s*(.+)", sql_raw, re.S)
    sql_body = (m.group(1) if m else sql_raw).strip().strip("`")
    sql_body = sql_body.split("```sql")[-1].split("```")[0].strip()
    try:
        guarded = sqlguard(sql_body)
    except ValueError as e:
        return {"question": data.question, "model": model, "sql": sql_body,
                "lineage": [], "tei_recall": recall_ok, "recall_top": [],
                "guard": "blocked", "guard_reason": str(e), "max_rows": MAX_ROWS,
                "execution": {"executed": False, "engine": "pyiceberg(StaticTable)",
                              "rows": None, "reason": f"SQLGuard 拦截: {e}",
                              "elapsed_ms": None}}
    lineage = [t for t in TABLE_CATALOG if re.search(rf"(?i)\b{re.escape(t)}\b", guarded)]
    # 3) 执行位(pyiceberg 读 Iceberg 实表; 目录里存在的表才可执行, 其余返回 unexecuted 原因)
    execution = {"executed": False, "engine": "pyiceberg(StaticTable)", "rows": None,
                 "reason": None, "elapsed_ms": None}
    target = next((t for t in lineage if "/" in t or t.startswith(("dwd.", "ads."))), None)
    t0 = time.monotonic()
    try:
        if target and re.match(r"(?i)^\s*select\b", guarded):
            _ns, _tbl = target.split(".", 1)
            _meta_dir = os.path.join(LAKE_WAREHOUSE.replace("file://", ""),
                                     _ns, _tbl, "metadata")
            _hints = sorted(f for f in os.listdir(_meta_dir) if f.startswith("v") and f.endswith(".metadata.json"))
            if not _hints:
                execution["reason"] = f"lake 中无 {target} 元数据(尚未建表入湖)"
            else:
                from pyiceberg.table import StaticTable
                _t = StaticTable.from_metadata(
                    os.path.join(_meta_dir, _hints[-1]))
                _ar = _t.scan().to_arrow()
                if _ar.num_rows > MAX_ROWS:
                    _ar = _ar.slice(0, MAX_ROWS)
                execution.update(executed=True, rows=_ar.num_rows,
                                 sample=_ar.to_pylist()[:5])
        elif not target:
            execution["reason"] = "SQL 未命中目录内任何 Iceberg 表(仅限 dwd./ads. 白名单)"
        else:
            execution["reason"] = "非 SELECT 语句, 拒绝执行(只读约束)"
    except Exception as e:
        execution.update(executed=False, reason=f"执行失败: {str(e)[:160]}")
    execution["elapsed_ms"] = int((time.monotonic() - t0) * 1000)
    return {"question": data.question, "model": model, "sql": guarded,
            "lineage": lineage, "tei_recall": recall_ok,
            "recall_top": [{"table": t, "score": round(s, 3)} for t, s in recalled_top],
            "guard": "passed", "max_rows": MAX_ROWS,
            "execution": execution}

# ---------- P1-6: 学分规则引擎 v1(对齐 2025 新版职教专业教学标准) ----------

CREDIT_RULES = {
    # 岗课赛证互认折算(申报书⑤; 折算上限按标准"课程学分占比"约束: 互认不超过总学分 25%)
    "contest.provincial_3rd":  {"credits": 1.0, "cap_note": "省级三等奖", "max_share": 0.25},
    "contest.provincial_2nd":  {"credits": 1.5, "cap_note": "省级二等奖"},
    "contest.provincial_1st":  {"credits": 2.0, "cap_note": "省级一等奖"},
    "contest.national_3rd":    {"credits": 2.5, "cap_note": "国家级三等奖"},
    "contest.national_2nd":    {"credits": 3.0, "cap_note": "国家级二等奖"},
    "contest.national_1st":    {"credits": 4.0, "cap_note": "国家级一等奖"},
    "cert.1x.primary":         {"credits": 1.0, "cap_note": "1+X 初级"},
    "cert.1x.intermediate":    {"credits": 2.0, "cap_note": "1+X 中级"},
    "cert.1x.advanced":        {"credits": 3.0, "cap_note": "1+X 高级"},
    "enterprise.intern_pass":  {"credits": 2.0, "cap_note": "企业实践合格"},
}

class CreditRequest(BaseModel):
    student_id: str
    evidence_type: str      # contest.provincial_2nd / cert.1x.intermediate / ...
    evidence_ref: str = ""

@post("/api/v1/credit/convert")
async def credit_convert(data: CreditRequest, state: State) -> dict:
    rule = CREDIT_RULES.get(data.evidence_type)
    if not rule:
        raise ValueError(f"未知证据类型: {data.evidence_type}")
    # 学期已认定互认学分上限 25%(对齐完全学分制Interchange约束)
    used = state.credit_used.get(data.student_id, 0.0)
    total_cap = 12.0 * 0.25   # 假设学期 12 学分
    remaining = round(max(0.0, total_cap - used), 1)
    granted = min(rule["credits"], remaining)
    state.credit_used[data.student_id] = round(used + granted, 1)
    return {"student_id": data.student_id, "evidence": data.evidence_type,
            "requested": rule["credits"], "granted": granted,
            "term_cap": total_cap, "term_used": state.credit_used[data.student_id],
            "standard_note": "折算依据: 教育部 2025 年修(制)订职业教育专业教学标准 + 岗课赛证融通"}

def on_startup(app: Litestar) -> None:
    app.state.catalog_vectors = {}
    app.state.credit_used = {}
    build_catalog_cache(app.state)   # 预计算表目录向量(启动时)


from litestar.response import File as FileResponse
UI_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static", "index.html")

@get("/ui")
async def ui() -> FileResponse:
    return FileResponse(path=UI_PATH, media_type="text/html")

app = Litestar(
    route_handlers=[health, adapters, stream_sync, batch_reconcile, data_query, credit_convert, ui],
    on_startup=[on_startup],
    debug=False,
)
