"""Data Agent 单测: SQLGuard 白名单/黑名单(不依赖 LLM)。"""
import ast, re, sys, os
# 本机不装 fastapi(容器内跑完整服务): 用 AST 抽取 sqlguard 依赖片段独立执行
_src = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
           "server", "main.py"), encoding="utf-8").read()
_tree = ast.parse(_src)
_ns = {"re": re, "HTTPException": Exception}
for node in _tree.body:
    if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "MAX_ROWS":
        exec(compile(ast.Module(body=[node], type_ignores=[]), "<const>", "exec"), _ns)
    if isinstance(node, ast.FunctionDef) and node.name == "sqlguard":
        exec(compile(ast.Module(body=[node], type_ignores=[]), "<sqlguard>", "exec"), _ns)
        sqlguard = _ns["sqlguard"]; break
else:
    raise RuntimeError("sqlguard not found")

def test_select_passes():
    sql = sqlguard("SELECT student_id, mastery FROM ads.student_profile_daily WHERE dt='2026-12-05'")
    assert sql.upper().startswith("SELECT") and "LIMIT 1000" in sql

def test_dml_blocked():
    for bad in ["DELETE FROM ads.t", "INSERT INTO dwd.t VALUES(1)",
                "UPDATE ads.t SET x=1", "DROP TABLE ads.t",
                "SELECT * FROM raw.jw_grades"]:
        try:
            sqlguard(bad); assert False, bad
        except Exception:
            pass
