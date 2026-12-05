"""学工系统适配器(系统8): 资助/心理/请假(脱敏)。MODE=simulation(同铁律, 联调域)。"""
from __future__ import annotations
import json, os
from typing import Iterator
from .base import BaseAdapter, Event, Record

SIM = os.path.join(os.path.dirname(__file__), "..", "simulation", "student-affair_data.json")

class StudentAffairAdapter(BaseAdapter):
    system_id = "student-affair"
    display_name = "学工系统"
    MODE = "simulation"

    def health(self) -> bool:
        return self.MODE == "simulation" and os.path.exists(SIM)

    def pull_stream(self, since_ms: int) -> Iterator[Event]:
        with open(SIM, encoding="utf-8") as f:
            for r in json.load(f):
                if int(r.get("updated_ms", 0)) > since_ms:
                    yield Event(system_id=self.system_id, event_type=r.get("event_type", "affair.flagged"),
                                student_ref=r["student_no"], payload={k: v for k, v in r.items()
                                    if k not in ("student_no", "updated_ms")}, ts=int(r.get("updated_ms", 0)))

    def pull_batch(self, day: str) -> Iterator[Record]:
        with open(SIM, encoding="utf-8") as f:
            for r in json.load(f):
                yield Record(system_id=self.system_id, table="raw_student-affair_data", data=r, day=day)
