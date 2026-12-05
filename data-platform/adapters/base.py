"""数据中台外部系统适配器统一契约(TOGAF Phase D.3)。
10 系统: jw/fanya/training/contest/enterprise/cert/career/student-affair/library/oa
铁律: 生产域 Mock 零残留——真实 API 未开放时, 实现类必须显式声明
`MODE = "simulation"`(仅测试/联调域), 真实接入时改 "real" 并实现真实端点。"""
from __future__ import annotations

import hashlib
import json
import time
from dataclasses import dataclass, field
from typing import Iterator


@dataclass
class Event:
    """流事件(→Pulsar integration/{system_id})"""
    system_id: str
    event_type: str          # grade.changed / progress.updated / award.won / ...
    student_ref: str         # 外部学号(中台统一编码前脱敏)
    payload: dict
    ts: int = field(default_factory=lambda: int(time.time() * 1000))

    def dedup_key(self) -> str:
        raw = json.dumps([self.system_id, self.event_type, self.student_ref,
                          self.payload], sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(raw.encode()).hexdigest()[:32]


@dataclass
class Record:
    """批记录(→Iceberg raw 层)"""
    system_id: str
    table: str               # raw.{system_id}_{table}
    data: dict
    day: str                 # YYYY-MM-DD 分区


class BaseAdapter:
    """契约: health / pull_stream / pull_batch / push(可选回写)"""
    system_id: str = ""
    display_name: str = ""
    MODE: str = "simulation"          # real | simulation(仅测试域)

    def health(self) -> bool:
        raise NotImplementedError

    def pull_stream(self, since_ms: int) -> Iterator[Event]:
        """流增量: 返回 since 之后的业务事件(迭代器, 逐条产生)"""
        raise NotImplementedError

    def pull_batch(self, day: str) -> Iterator[Record]:
        """批全量/对账: 指定日的原始记录(迭代器)"""
        raise NotImplementedError

    def push(self, event: Event) -> dict:
        """回写(学分/消息); 不支持回写的系统抛 NotImplementedError"""
        raise NotImplementedError(f"{self.system_id} 不支持回写")

    def meta(self) -> dict:
        return {"system_id": self.system_id, "display_name": self.display_name,
                "mode": self.MODE}
