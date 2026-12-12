"""Pipecat turn timing and JSONL summary for the voice lab."""

import glob
import math
from pathlib import Path
from statistics import mean

from pipecat.frames.frames import (
    BotStartedSpeakingFrame,
    UserStoppedSpeakingFrame,
    VADUserStartedSpeakingFrame,
    VADUserStoppedSpeakingFrame,
)
from pipecat.observers.base_observer import BaseObserver, FramePushed

from .transcript import read_transcript


class LatencyObserver(BaseObserver):
    def __init__(self, transcript):
        super().__init__(observe_every_push=False)
        self.log = transcript
        self.end_ns = None
        self.speech_ns = None

    async def on_push_frame(self, data: FramePushed):
        if not data.first_push:
            return
        frame, now = data.frame, data.timestamp
        if isinstance(frame, VADUserStartedSpeakingFrame):
            self.end_ns = self.speech_ns = None
        elif isinstance(frame, VADUserStoppedSpeakingFrame):
            # Backdate VAD confirmation by the configured silence interval.
            self.speech_ns = now - round(frame.stop_secs * 1e9)
        elif isinstance(frame, UserStoppedSpeakingFrame):
            if self.end_ns is None:
                self.end_ns = now
        elif isinstance(frame, BotStartedSpeakingFrame) and self.end_ns is not None:
            end, speech = self.end_ns, self.speech_ns
            self.end_ns = self.speech_ns = None
            if now < end:
                return
            extra = {}
            if speech is not None and speech <= end:
                extra = dict(speech_end_ns=speech, speech_to_bot_s=(now - speech) / 1e9)
            self.log.write(
                "metric", "latency", user_stop_ns=end, bot_start_ns=now,
                latency_s=(now - end) / 1e9, **extra,
            )


def stats(values):
    """Mean and nearest-rank p90, including the first turn."""
    ordered = sorted(values)
    return mean(ordered), ordered[math.ceil(0.9 * len(ordered)) - 1]


def cmd_latency(args):
    paths = sorted({Path(p).resolve() for pattern in args.files for p in glob.glob(pattern)})
    rows = [
        r for path in paths for r in read_transcript(path)
        if r["role"] == "metric" and r["text"] == "latency"
    ]
    if not rows:
        print("No complete turn timings found.")
        return 1
    for field in ("latency_s", "speech_to_bot_s"):
        values = [row[field] for row in rows if field in row]
        if values:
            avg, p90 = stats(values)
            print(f"{field}: n={len(values)} mean={avg:.3f}s p90={p90:.3f}s")
    return 0
