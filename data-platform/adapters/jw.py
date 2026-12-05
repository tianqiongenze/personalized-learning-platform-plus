"""教务系统适配器(系统1): 学生/课程/成绩/课表。
MODE=simulation: 真实教务 API 未开放, 使用本地模拟数据源(测试/联调域)。
真实接入: 实现 _real_* 方法, 填 JW_BASE_URL/凭据(走 external-secrets)。"""
from __future__ import annotations

import json
import os
from typing import Iterator

from .base import BaseAdapter, Event, Record

SIM_DATA = os.path.join(os.path.dirname(__file__), "..", "simulation", "jw_students.json")


class JwAdapter(BaseAdapter):
    system_id = "jw"
    display_name = "教务系统"
    MODE = "simulation"

    def __init__(self, base_url: str = ""):
        self.base_url = base_url or os.getenv("JW_BASE_URL", "")

    def health(self) -> bool:
        if self.MODE == "simulation":
            return os.path.exists(SIM_DATA)
        # 真实接入: GET {base}/health
        return False

    def pull_stream(self, since_ms: int) -> Iterator[Event]:
        if self.MODE == "simulation":
            with open(SIM_DATA, encoding="utf-8") as f:
                rows = json.load(f)
            for r in rows:
                ts = int(r.get("updated_ms", 0))
                if ts > since_ms:
                    yield Event(system_id=self.system_id, event_type="grade.changed",
                                student_ref=r["student_no"],
                                payload={"course_code": r["course_code"],
                                         "score": r["score"], "term": r["term"]},
                                ts=ts)
        else:
            yield from self._real_stream(since_ms)

    def pull_batch(self, day: str) -> Iterator[Record]:
        if self.MODE == "simulation":
            with open(SIM_DATA, encoding="utf-8") as f:
                rows = json.load(f)
            for r in rows:
                yield Record(system_id=self.system_id, table="raw_jw_grades",
                             data=r, day=day)
        else:
            yield from self._real_batch(day)

    def push(self, event: Event) -> dict:
        """回写: 学分认定结果→教务(真实系统实现; 模拟域返回确认)"""
        return {"ok": True, "mode": self.MODE, "echo": event.dedup_key()}

    def _real_stream(self, since_ms: int) -> Iterator[Event]:
        raise NotImplementedError("真实教务流接口待开放(API/凭据)")

    def _real_batch(self, day: str) -> Iterator[Record]:
        raise NotImplementedError("真实教务批接口待开放(API/凭据)")
