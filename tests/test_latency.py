from __future__ import annotations

import pytest

from voice_agent.cli import main
from voice_agent.latency import (
    LATENCY_ROLE,
    TurnLatencyTracker,
    latencies_from_files,
    latencies_from_records,
    percentile,
    summarize,
)
from voice_agent.transcript import TranscriptLogger


def make_tracker():
    seen: list[float] = []
    return TurnLatencyTracker(seen.append), seen


def test_tracker_measures_stop_to_bot_start():
    tracker, seen = make_tracker()
    tracker.user_started()
    tracker.user_stopped(10.0)
    tracker.bot_started(11.25)
    assert seen == [pytest.approx(1.25)]


def test_tracker_ignores_duplicate_frames_from_other_processors():
    tracker, seen = make_tracker()
    tracker.user_stopped(10.0)
    tracker.user_stopped(10.3)
    tracker.bot_started(11.0)
    tracker.bot_started(11.4)
    assert seen == [pytest.approx(1.0)]


def test_tracker_skips_bot_speech_without_user_turn():
    tracker, seen = make_tracker()
    tracker.bot_started(1.0)
    assert seen == []


def test_tracker_resets_when_user_speaks_again():
    tracker, seen = make_tracker()
    tracker.user_stopped(5.0)
    tracker.user_started()
    tracker.user_stopped(8.0)
    tracker.bot_started(9.0)
    assert seen == [pytest.approx(1.0)]


def test_percentile_nearest_rank():
    values = [0.5, 1.0, 1.5, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 10.0]
    assert percentile(values, 50) == 3.0
    assert percentile(values, 90) == 7.0
    assert percentile([2.0], 90) == 2.0


def test_summarize_empty_returns_none():
    assert summarize([]) is None


def test_summarize_values():
    stats = summarize([1.0, 2.0, 3.0])
    assert stats.count == 3
    assert stats.mean == pytest.approx(2.0)
    assert stats.p50 == 2.0 and stats.p90 == 3.0 and stats.max == 3.0


def test_latencies_only_from_latency_records():
    records = [
        {"role": "user", "text": "hỏi"},
        {"role": LATENCY_ROLE, "text": "1.200", "latency_s": 1.2},
        {"role": LATENCY_ROLE, "text": "bad", "latency_s": "x"},
        {"role": "assistant", "text": "đáp", "latency_s": 9.9},
    ]
    assert latencies_from_records(records) == [1.2]


def test_latency_cli_reads_transcripts(tmp_path, capsys):
    log = TranscriptLogger("abc", log_dir=tmp_path)
    log.write("user", "deadline khi nào")
    for value in (1.0, 2.0, 3.0):
        log.write(LATENCY_ROLE, f"{value:.3f}", latency_s=value)
    assert latencies_from_files([log.path]) == [1.0, 2.0, 3.0]
    assert main(["latency", str(log.path)]) == 0
    out = capsys.readouterr().out
    assert "3 lượt" in out and "2.00" in out and "p90" in out


def test_latency_cli_fails_without_data(tmp_path, capsys):
    log = TranscriptLogger("empty", log_dir=tmp_path)
    log.write("user", "xin chào")
    assert main(["latency", str(log.path)]) == 1
    assert "Chưa có số đo latency" in capsys.readouterr().out


async def test_pipecat_observer_writes_latency_from_frames():
    from pipecat.frames.frames import (
        BotStartedSpeakingFrame,
        UserStartedSpeakingFrame,
        UserStoppedSpeakingFrame,
    )
    from pipecat.observers.base_observer import FramePushed
    from pipecat.processors.frame_processor import FrameDirection

    from voice_agent.latency import make_latency_observer

    seen: list[float] = []
    observer = make_latency_observer(seen.append)

    async def push(frame, seconds: float) -> None:
        await observer.on_push_frame(
            FramePushed(
                source=None,
                destination=None,
                frame=frame,
                direction=FrameDirection.DOWNSTREAM,
                timestamp=int(seconds * 1e9),
            )
        )

    await push(UserStartedSpeakingFrame(), 1.0)
    await push(UserStoppedSpeakingFrame(), 3.0)
    await push(UserStoppedSpeakingFrame(), 3.1)
    await push(BotStartedSpeakingFrame(), 4.5)
    await push(BotStartedSpeakingFrame(), 4.6)
    assert seen == [pytest.approx(1.5)]
