"""契约测试: 10 adapter 的 health/pull_stream/pull_batch + base 契约(TCG 铁律)。"""
import importlib, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from adapters.base import BaseAdapter, Event  # noqa

SYSTEM_IDS = ["jw", "fanya", "training", "contest", "enterprise",
              "cert", "career", "student_affair", "library", "oa"]

def _load(sid):
    mod = importlib.import_module(f"adapters.{sid}")
    cls = [getattr(mod, k) for k in dir(mod)
           if k.endswith("Adapter") and k not in ("BaseAdapter",)][0]
    return cls()

def test_all_ten_adapters_load():
    assert len(SYSTEM_IDS) == 10
    for sid in SYSTEM_IDS:
        a = _load(sid)
        assert isinstance(a, BaseAdapter)
        assert a.system_id and a.display_name and a.MODE == "simulation"

def test_all_health_ok():
    for sid in SYSTEM_IDS:
        assert _load(sid).health() is True, sid

def test_stream_and_batch_contract():
    for sid in SYSTEM_IDS:
        a = _load(sid)
        events = list(a.pull_stream(0))
        assert all(isinstance(e, Event) for e in events) and events, sid
        dedup = {e.dedup_key() for e in events}
        assert len(dedup) == len(events), f"{sid} dedup key 冲突"
        rows = list(a.pull_batch("2026-12-05"))
        assert rows and all(r.day == "2026-12-05" for r in rows), sid

def test_jw_push_supported_and_others_raise():
    jw = _load("jw")
    ack = jw.push(Event(system_id="jw", event_type="credit.granted",
                        student_ref="2024001", payload={"credits": 3}))
    assert ack["ok"] is True
    for sid in SYSTEM_IDS:
        if sid == "jw":
            continue
        try:
            _load(sid).push(Event(system_id=sid, event_type="x", student_ref="s", payload={}))
            assert False, f"{sid} 不应支持回写"
        except NotImplementedError:
            pass
