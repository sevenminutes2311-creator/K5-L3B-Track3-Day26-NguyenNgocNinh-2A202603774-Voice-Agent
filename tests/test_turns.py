from __future__ import annotations

import json

from voice_agent.cli import main
from voice_agent.transcript import group_turns, turns_markdown

RECORDS = [
    {"role": "assistant", "text": "Xin chào", "greeting": True},
    {"role": "user", "text": "hạn nộp bài"},
    {"role": "user", "text": "là khi nào"},
    {"role": "latency", "text": "1.200", "latency_s": 1.2},
    {"role": "assistant", "text": "Hạn nộp là 23 giờ 59.", "interrupted": False},
    {"role": "user", "text": "giá vàng hôm nay"},
    {"role": "latency", "text": "0.800", "latency_s": 0.8},
    {"role": "assistant", "text": "Xin lỗi | mình chưa có", "interrupted": True},
]


def test_group_turns_merges_user_fragments_and_skips_greeting():
    turns = group_turns(RECORDS)
    assert [t["user"] for t in turns] == ["hạn nộp bài là khi nào", "giá vàng hôm nay"]
    assert turns[0]["assistant"] == "Hạn nộp là 23 giờ 59."
    assert turns[0]["latency_s"] == 1.2 and not turns[0]["interrupted"]
    assert turns[1]["interrupted"] is True


def test_turns_markdown_adds_vad_and_escapes_pipes():
    table = turns_markdown(group_turns(RECORDS), vad_stop_secs=0.2)
    assert "| 1 | hạn nộp bài là khi nào | Hạn nộp là 23 giờ 59. |  | 1.40 |" in table
    assert "Xin lỗi / mình chưa có" in table and "| có | 1.00 |" in table


def test_cli_turns_prints_summary(tmp_path, capsys):
    path = tmp_path / "transcript-x.jsonl"
    path.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in RECORDS), "utf-8")
    assert main(["turns", str(path), "--vad", "0.2"]) == 0
    out = capsys.readouterr().out
    assert "2 lượt · 1 lượt bị ngắt · latency TB 1.20s" in out


def test_cli_turns_empty_file(tmp_path, capsys):
    path = tmp_path / "transcript-y.jsonl"
    path.write_text("", "utf-8")
    assert main(["turns", str(path)]) == 1
