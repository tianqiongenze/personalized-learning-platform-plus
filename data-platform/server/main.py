"""data-platform 服务(FastAPI): Data Agent + 流批一体入口 + 10 adapter 管理。
端口 8095; 只读 Data Agent; 湖(Iceberg)接口位; 契约见 docs/TOGAF_DATA_PLATFORM_ARCHITECTURE.md。"""
from __future__ import annotations

import importlib
import json
import os
import re
import time
import urllib.request

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="data-platform", version="1.0.0")

SYSTEM_IDS = ["jw", "fanya", "training", "contest", "enterprise",
              "cert", "career", "student_affair", "library", "oa"]

def _adapter(sid: str):
    mod = importlib.import_module(f"adapters.{sid}")
    return mod.__dict__[  # class 名与模块约定: JwAdapter 等
        [k for k in dir(mod) if k.endswith("Adapter") and k != "BaseAdapter"][0]]()

TEI_URL = os.getenv("TEI_URL", "http://tei-embedding.ai-platform.svc.cluster.local:11437")
LLM_URL = os.getenv("LLM_BASE_URL", "http://ollama-v1-proxy.infra.svc.cluster.local:8091/v1")
LLM_MODEL = os.getenv("LLM_MODEL", "qwen3:30b")
NO_THINK = os.getenv("LLM_NO_THINK", "") == "1"

# ---------- 健康与元数据 ----------

@app.get("/health")
def health():
    return {"status": "UP", "service": "data-platform"}

@app.get("/api/v1/adapters")
def adapters():
    out = []
    for sid in SYSTEM_IDS:
        try:
            a = _adapter(sid)
            out.append({**a.meta(), "healthy": a.health()})
        except Exception as e:
            out.append({"system_id": sid, "healthy": False, "error": str(e)[:80]})
    return {"adapters": out, "total": len(out),
            "healthy": sum(1 for a in out if a.get("healthy"))}

# ---------- 流批一体: 同步(流→湖/库)与对账(批) ----------

class SyncRequest(BaseModel):
    system_id: str
    since_ms: int = 0

@app.post("/api/v1/stream/sync")
def stream_sync(req: SyncRequest):
    """流增量: adapter.pull_stream → (生产上写 Pulsar integration/*; 联调域返回事件摘要)"""
    a = _adapter(req.system_id)
    events = list(a.pull_stream(req.since_ms))
    return {"system_id": req.system_id, "mode": a.MODE, "events": len(events),
            "sample": [{"type": e.event_type, "student": e.student_ref} for e in events[:5]]}

class ReconRequest(BaseModel):
    system_id: str
    day: str

@app.post("/api/v1/batch/reconcile")
def batch_reconcile(req: ReconRequest):
    """批对账: adapter.pull_batch → Iceberg raw(联调域返回记录摘要)"""
    a = _adapter(req.system_id)
    rows = list(a.pull_batch(req.day))
    return {"system_id": req.system_id, "mode": a.MODE, "day": req.day,
            "records": len(rows), "tables": sorted({r.table for r in rows})}

# ---------- Data Agent(自然语言数据问答, 只读+血缘) ----------

class AgentRequest(BaseModel):
    question: str

WHITELIST_PREFIX = ("ads.", "dwd.")   # 只允许 ADS/DWD 层
MAX_ROWS = 1000

def _tei_embed(text: str) -> list:
    req = urllib.request.Request(f"{TEI_URL}/v1/embeddings",
        data=json.dumps({"model": "tei", "input": [text]}).encode(),
        headers={"Content-Type": "application/json"}, method="POST")
    d = json.load(urllib.request.urlopen(req, timeout=30))
    return d["data"][0]["embedding"]

def _llm(messages: list) -> str:
    req = urllib.request.Request(f"{LLM_URL}/chat/completions",
        data=json.dumps({"model": LLM_MODEL, "messages": messages,
                         "max_tokens": 400}).encode(),
        headers={"Content-Type": "application/json"}, method="POST")
    d = json.load(urllib.request.urlopen(req, timeout=600))
    return d["choices"][0]["message"]["content"]

def sqlguard(sql: str) -> str:
    t = sql.strip().rstrip(";")
    if not re.match(r"(?is)^\s*select\b", t):
        raise HTTPException(400, "Data Agent 只允许 SELECT(只读)")
    for bad in ("insert", "update", "delete", "drop", "alter", "create", "grant",
                "into outfile", "information_schema", " mysql.", " raw."):
        if re.search(rf"(?i)\b{re.escape(bad.strip())}\b", t):
            raise HTTPException(400, f"Data Agent 禁止: {bad.strip()}")
    return t + " LIMIT 1000"

@app.post("/api/v1/agent/data-query")
def data_query(req: AgentRequest):
    """NL 问答→受控 SQL→执行位→血缘回显(可解释)。联调域: SQL 生成+守卫验证, 执行返回说明。"""
    table_catalog = {
        "ads.student_profile_daily": "学生画像日聚合(掌握度/学分进度/活跃度)",
        "dwd.grades": "成绩明细(教务, 已脱敏)",
        "dwd.learning_progress": "在线学习进度明细(超星泛雅)",
        "dwd.awards": "竞赛获奖明细(竞赛系统)",
        "dwd.certs": "技能等级证书明细(1+X)",
    }
    # 1) 表召回(TEI 语义: query 与表目录 embedding 余弦 top)
    def _cos(a, b):
        dot = sum(x*y for x, y in zip(a, b))
        na = sum(x*x for x in a) ** 0.5 or 1e-9
        nb = sum(x*x for x in b) ** 0.5 or 1e-9
        return dot / (na * nb)
    recall_ok, recalled_top = False, []
    try:
        qv = _tei_embed(req.question)
        if len(qv) == 1024:
            scored = []
            for t, desc in table_catalog.items():
                try:
                    tv = _tei_embed(t + " " + desc)
                    scored.append((t, _cos(qv, tv)))
                except Exception:
                    pass
            scored.sort(key=lambda x: -x[1])
            recalled_top = scored[:3]
            recall_ok = bool(scored) and scored[0][1] > 0.3
    except Exception:
        recall_ok = False
    # 2) NL→SQL(LLM, 白名单注入)
    schema_hint = "\n".join(f"{k}: {v}" for k, v in table_catalog.items())
    sys_prompt = ("你是数据中台 Data Agent。只输出一条只读 SELECT SQL, 只能使用下列表:\n"
                  f"{schema_hint}\n禁止任何 DML/元数据表。输出仅 SQL 本身。"
                  + (" /no_think" if NO_THINK else ""))
    try:
        sql_raw = _llm([{"role": "system", "content": sys_prompt},
                        {"role": "user", "content": req.question}])
    except Exception as e:
        raise HTTPException(502, f"LLM 不可用: {str(e)[:80]}")
    # qwen3 思考标签剥离
    m = re.search(r"</think>\s*(.+)", sql_raw, re.S)
    sql_body = (m.group(1) if m else sql_raw).strip().strip("`")
    sql_body = sql_body.split("```sql")[-1].split("```")[0].strip()
    guarded = sqlguard(sql_body)
    # 3) 血缘(用了哪些表)
    lineage = [t for t in table_catalog if re.search(rf"(?i)\b{re.escape(t)}\b", guarded)]
    return {"question": req.question, "sql": guarded, "lineage": lineage,
            "tei_recall": recall_ok, "recall_top": [{"table": t, "score": round(s_, 3)} for t, s_ in recalled_top],
            "guard": "passed",
            "note": "联调域: SQL 已守卫校验; 执行需连接 ADS 层(部署后由查询账号执行)",
            "max_rows": MAX_ROWS}
