"""Ghi transcript hội thoại ra JSONL — dùng để đánh giá (docs/EVALUATION.md)."""

from __future__ import annotations

import json
import time
from pathlib import Path

from .config import PROJECT_ROOT

LOG_DIR = PROJECT_ROOT / "logs"


class TranscriptLogger:
    """Mỗi dòng: {"ts", "session", "role", "text", ...extra}. Không ghi audio, không ghi key."""

    def __init__(self, session_id: str, log_dir: Path = LOG_DIR):
        self.session_id = session_id
        log_dir.mkdir(parents=True, exist_ok=True)
        self.path = log_dir / f"transcript-{session_id}.jsonl"

    def write(self, role: str, text: str | None, **extra: object) -> None:
        if not text:
            return
        record = {
            "ts": round(time.time(), 3),
            "session": self.session_id,
            "role": role,
            "text": text,
            **extra,
        }
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, ensure_ascii=False) + "\n")


def read_transcript(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def group_turns(records: list[dict]) -> list[dict]:
    """Gom transcript thành từng lượt: câu người dùng (STT) + câu bot + latency của lượt đó.

    Bỏ câu chào đầu phiên. Nhiều câu ``user`` liên tiếp (STT tách câu) được nối lại.
    Mỗi lượt: {"user", "assistant", "interrupted", "latency_s"}.
    """
    turns: list[dict] = []
    current: dict | None = None
    for r in records:
        role = r.get("role")
        if role == "user":
            if current is not None and not current["assistant"] and current["latency_s"] is None:
                current["user"] = f"{current['user']} {r.get('text', '')}".strip()
                continue
            current = {
                "user": r.get("text", ""),
                "assistant": "",
                "interrupted": False,
                "latency_s": None,
            }
            turns.append(current)
        elif current is None:
            continue
        elif role == "assistant" and not r.get("greeting"):
            current["assistant"] = f"{current['assistant']} {r.get('text', '')}".strip()
            current["interrupted"] = current["interrupted"] or bool(r.get("interrupted"))
        elif role == "latency" and current["latency_s"] is None:
            value = r.get("latency_s")
            if isinstance(value, int | float):
                current["latency_s"] = float(value)
    return turns


def _cell(text: str, limit: int = 160) -> str:
    text = " ".join(str(text).split()).replace("|", "/")
    return text if len(text) <= limit else text[: limit - 1] + "…"


def turns_markdown(turns: list[dict], vad_stop_secs: float = 0.0) -> str:
    """Bảng Markdown để dán vào docs/EVALUATION.md (số liệu lấy nguyên từ transcript)."""
    lines = [
        "| # | STT nghe được | Bot trả lời | Bị ngắt? | Latency (s) |",
        "| --- | --- | --- | --- | ---: |",
    ]
    for i, t in enumerate(turns, 1):
        lat = "" if t["latency_s"] is None else f"{t['latency_s'] + vad_stop_secs:.2f}"
        lines.append(
            f"| {i} | {_cell(t['user'])} | {_cell(t['assistant'])} | "
            f"{'có' if t['interrupted'] else ''} | {lat} |"
        )
    return "\n".join(lines)
