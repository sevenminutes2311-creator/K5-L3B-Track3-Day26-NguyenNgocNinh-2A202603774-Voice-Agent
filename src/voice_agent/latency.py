"""Đo latency mỗi lượt: từ lúc người dùng ngừng nói đến lúc bot bắt đầu nói (bài nâng cao C).

Phần tính toán (``TurnLatencyTracker``, ``latencies_from_records``, ``summarize``) thuần Python
để test offline. ``make_latency_observer`` là lớp mỏng nối tracker vào observer của Pipecat.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from pathlib import Path

from .transcript import read_transcript

LATENCY_ROLE = "latency"


class TurnLatencyTracker:
    """Ghép mỗi lần người dùng ngừng nói với lần bot bắt đầu nói kế tiếp.

    Một frame đi qua nhiều processor nên cùng một sự kiện có thể được báo nhiều lần:
    chỉ giữ lần ngừng nói đầu tiên của lượt và lần bot nói đầu tiên sau đó.
    """

    def __init__(self, on_latency: Callable[[float], None]):
        self._on_latency = on_latency
        self._stopped_at: float | None = None

    def user_started(self) -> None:
        self._stopped_at = None

    def user_stopped(self, ts: float) -> None:
        if self._stopped_at is None:
            self._stopped_at = ts

    def bot_started(self, ts: float) -> None:
        if self._stopped_at is None:
            return
        latency = ts - self._stopped_at
        self._stopped_at = None
        if latency >= 0:
            self._on_latency(latency)


@dataclass(frozen=True)
class LatencyStats:
    count: int
    mean: float
    p50: float
    p90: float
    max: float


def percentile(values: list[float], q: float) -> float:
    """Percentile kiểu nearest-rank, ``q`` trong (0, 100]."""
    ordered = sorted(values)
    rank = max(1, math.ceil(q / 100 * len(ordered)))
    return ordered[rank - 1]


def summarize(values: Iterable[float]) -> LatencyStats | None:
    data = [float(v) for v in values]
    if not data:
        return None
    return LatencyStats(
        count=len(data),
        mean=sum(data) / len(data),
        p50=percentile(data, 50),
        p90=percentile(data, 90),
        max=max(data),
    )


def latencies_from_records(records: Iterable[dict]) -> list[float]:
    return [
        float(r["latency_s"])
        for r in records
        if r.get("role") == LATENCY_ROLE and isinstance(r.get("latency_s"), int | float)
    ]


def latencies_from_files(paths: Iterable[Path]) -> list[float]:
    values: list[float] = []
    for path in paths:
        values.extend(latencies_from_records(read_transcript(Path(path))))
    return values


def make_latency_observer(write: Callable[[float], None]):
    """Observer Pipecat gọi ``write(latency_s)`` mỗi khi bot bắt đầu trả lời một lượt."""
    from pipecat.frames.frames import (
        BotStartedSpeakingFrame,
        UserStartedSpeakingFrame,
        UserStoppedSpeakingFrame,
    )
    from pipecat.observers.base_observer import BaseObserver, FramePushed

    class LatencyObserver(BaseObserver):
        def __init__(self):
            super().__init__()
            self.tracker = TurnLatencyTracker(write)

        async def on_push_frame(self, data: FramePushed) -> None:
            ts = data.timestamp / 1e9
            frame = data.frame
            if isinstance(frame, UserStartedSpeakingFrame):
                self.tracker.user_started()
            elif isinstance(frame, UserStoppedSpeakingFrame):
                self.tracker.user_stopped(ts)
            elif isinstance(frame, BotStartedSpeakingFrame):
                self.tracker.bot_started(ts)

    return LatencyObserver()
