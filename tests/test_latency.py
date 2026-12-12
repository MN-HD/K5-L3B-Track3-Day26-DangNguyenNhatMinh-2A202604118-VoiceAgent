from types import SimpleNamespace

from pipecat.frames.frames import (
    BotStartedSpeakingFrame,
    UserStoppedSpeakingFrame,
    VADUserStartedSpeakingFrame,
    VADUserStoppedSpeakingFrame,
)

from voice_agent.latency import LatencyObserver, cmd_latency, stats
from voice_agent.transcript import TranscriptLogger, read_transcript


def test_nearest_rank_p90():
    assert stats(range(1, 11)) == (5.5, 9)
    assert stats([3]) == (3, 3)


async def test_timing_ignores_greeting_duplicates_and_cancelled_turn(tmp_path):
    log = TranscriptLogger("trial", tmp_path)
    observer = LatencyObserver(log)

    async def send(frame, second, first=True):
        event = SimpleNamespace(frame=frame, timestamp=second * 10**9, first_push=first)
        await observer.on_push_frame(event)

    await send(BotStartedSpeakingFrame(), 0)
    await send(UserStoppedSpeakingFrame(), 1)
    await send(VADUserStartedSpeakingFrame(), 2)
    await send(VADUserStoppedSpeakingFrame(stop_secs=0.8), 4)
    await send(UserStoppedSpeakingFrame(), 5)
    await send(UserStoppedSpeakingFrame(), 6, False)
    await send(BotStartedSpeakingFrame(), 7)
    await send(BotStartedSpeakingFrame(), 8)
    (row,) = read_transcript(log.path)
    assert row["latency_s"] == 2
    assert row["speech_to_bot_s"] == 3.8


def test_cli_glob_and_empty_files(tmp_path, capsys):
    args = SimpleNamespace(files=[str(tmp_path / "*.jsonl")])
    assert cmd_latency(args) == 1
    log = TranscriptLogger("sample", tmp_path)
    log.write("assistant", "Greeting")
    log.write("metric", "latency", latency_s=1.5)
    args.files.append(str(log.path))
    assert cmd_latency(args) == 0
    assert "n=1 mean=1.500s p90=1.500s" in capsys.readouterr().out
