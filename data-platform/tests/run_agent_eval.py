"""Data Agent 自动评测: 标注集→真实 Agent→LLM-as-judge 打分(表命中/守卫通过/语义匹配)。
用法: 部署后 RUN_EVAL=1 容器内执行, 输出 nDCG 式指标。"""
import json, os, re, sys, urllib.request

BASE = os.getenv("DP_BASE", "http://localhost:8095")
EVAL = os.path.join(os.path.dirname(__file__), "eval_agent.jsonl")

def call_agent(q):
    req = urllib.request.Request(f"{BASE}/api/v1/agent/data-query",
        data=json.dumps({"question": q}).encode(),
        headers={"Content-Type": "application/json"}, method="POST")
    return json.load(urllib.request.urlopen(req, timeout=600))

def judge(question, sql, expected_tables):
    """LLM-as-judge: SQL 是否正确回答问题(1-5 分)+表命中硬指标。"""
    from server.main import _llm, _route_model
    model = _route_model(question)
    prompt = (f"评判生成的SQL是否正确回答了用户问题。问题: {question}\nSQL: {sql}\n"
              f"期望涉及表: {expected_tables}\n输出JSON: {{\"score\": 1-5, \"reason\": \"...\"}} /no_think")
    try:
        raw = _llm(model, [{"role": "user", "content": prompt}])
        m = re.search(r"</think>\s*(.+)", raw, re.S)
        body = (m.group(1) if m else raw).strip()
        j = body[body.find("{"): body.rfind("}")+1]
        return json.loads(j).get("score", 0)
    except Exception:
        return 0

def main():
    rows = [json.loads(l) for l in open(EVAL, encoding="utf-8") if l.strip()]
    n = len(rows); table_hit = 0; guard_ok = 0; scores = []
    for r in rows:
        try:
            d = call_agent(r["question"])
        except Exception as e:
            scores.append(0); print(f"#{r['id']} ERR {str(e)[:60]}"); continue
        guard_ok += 1
        hit = any(t in d.get("lineage", []) for t in r["expected_tables"])
        table_hit += hit
        s = judge(r["question"], d.get("sql",""), r["expected_tables"])
        scores.append(s)
        print(f"#{r['id']} hit={hit} judge={s} sql={d.get('sql','')[:60]}")
    print(f"\n[eval] n={n} table_hit={table_hit}/{n} ({table_hit/n:.0%}) "
          f"guard_ok={guard_ok}/{n} avg_judge={sum(scores)/n:.2f}/5")

main()
