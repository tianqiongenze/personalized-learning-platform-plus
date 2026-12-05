"""超星泛雅适配器(系统2): 在线课程/学习行为。MODE=simulation(同铁律)。"""
from __future__ import annotations
import json, os
from typing import Iterator
from .base import BaseAdapter, Event, Record

SIM = os.path.join(os.path.dirname(__file__), "..", "simulation", "fanya_progress.json")

class FanyaAdapter(BaseAdapter):
    system_id = "fanya"
    display_name = "超星泛雅在线课程"
    MODE = "simulation"

    def health(self) -> bool:
        return self.MODE == "simulation" and os.path.exists(SIM)

    def pull_stream(self, since_ms: int) -> Iterator[Event]:
        with open(SIM, encoding="utf-8") as f:
            for r in json.load(f):
                if int(r.get("updated_ms", 0)) > since_ms:
                    yield Event(system_id=self.system_id, event_type="progress.updated",
                                student_ref=r["student_no"],
                                payload={"course_id": r["course_id"], "chapter": r["chapter"],
                                         "percent": r["percent"]}, ts=int(r["updated_ms"]))

    def pull_batch(self, day: str) -> Iterator[Record]:
        with open(SIM, encoding="utf-8") as f:
            for r in json.load(f):
                yield Record(system_id=self.system_id, table="raw_fanya_progress", data=r, day=day)
