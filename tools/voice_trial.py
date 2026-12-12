"""One local microphone trial. The transcript and server log stay under logs/."""

import argparse
import json
import os
import subprocess
import sys
import time
import webbrowser
from urllib.request import urlopen

from voice_agent.config import PROJECT_ROOT, load_config
from voice_agent.evaluation import load_cases
from voice_agent.transcript import read_transcript

URL = "http://localhost:7860/client/"
LOGS = PROJECT_ROOT / "logs"


def ready():
    try:
        with urlopen(URL, timeout=1) as response:
            return response.status == 200
    except OSError:
        return False


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("vad", type=float)
    parser.add_argument("--full", action="store_true")
    args = parser.parse_args()
    os.chdir(PROJECT_ROOT)
    os.environ["VAD_STOP_SECS"] = str(args.vad)
    os.environ["ALLOW_INTERRUPTIONS"] = "true"
    cfg = load_config()
    cfg.validate()
    if not cfg.local_voice or cfg.stt_model != "pho-small":
        raise SystemExit("Expected local PhoWhisper. Check .env")
    if ready():
        raise SystemExit("Port 7860 is already in use. Close the previous trial.")
    LOGS.mkdir(exist_ok=True)
    cases = load_cases(PROJECT_ROOT / "eval/questions.json")
    if not args.full:
        cases = cases[:5]
    before = set(LOGS.glob("transcript-*.jsonl"))
    prefix = time.strftime("trial-%Y%m%d-%H%M%S")
    output = LOGS / (prefix + ".log")
    print("VAD:", args.vad, "interruptions:", cfg.allow_interruptions, flush=True)
    with output.open("wb") as stream:
        server = subprocess.Popen(
            [sys.executable, "-u", "-m", "voice_agent.bot", "--host", "localhost",
             "--port", "7860"],
            stdout=stream, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
        )
        try:
            for _ in range(90):
                if server.poll() is not None:
                    break
                if ready():
                    print("Connect once:", URL)
                    for i, case in enumerate(cases, 1):
                        print(i, case.question)
                    webbrowser.open(URL)
                    input("After all replies, click Disconnect, then press ENTER here. ")
                    time.sleep(2)
                    break
                time.sleep(1)
        finally:
            if server.poll() is None:
                if os.name == "nt":
                    subprocess.run(["taskkill", "/PID", str(server.pid), "/T", "/F"], check=False)
                else:
                    server.terminate()
                server.wait(timeout=10)
    lines = output.read_text(encoding="utf-8", errors="replace").splitlines()
    paths = sorted(set(LOGS.glob("transcript-*.jsonl")) - before)
    print("=== TRIAL REPORT ===", prefix, cfg.summary())
    keys = ("search_knowledge native=", "ERROR", "Transcription:", "Local answer:")
    for line in lines:
        if any(key in line for key in keys):
            print(line.split(" - ", 1)[-1])
    if not paths:
        print("No new transcript.", *lines[-15:], sep="\n")
        return 1
    info = dict(config=cfg.summary(), sessions=[p.name for p in paths], expected=len(cases))
    (LOGS / (prefix + ".json")).write_text(json.dumps(info, ensure_ascii=False), encoding="utf-8")
    valid = len(paths) == 1
    for path in paths:
        rows = read_transcript(path)
        print(path.name)
        for row in rows:
            print(json.dumps(row, ensure_ascii=False))
        users = sum(r["role"] == "user" for r in rows)
        turns = sum("latency_s" in r for r in rows)
        speech = sum("speech_to_bot_s" in r for r in rows)
        print(f"Expected={len(cases)} users={users} timed={turns} speech={speech}")
        valid &= users == turns == speech == len(cases)
        subprocess.run([sys.executable, "-m", "voice_agent.cli", "latency", str(path)], check=False)
    print("TIMING_COUNTS_OK" if valid else "REVIEW_TIMING_COUNTS")
    return 0 if valid else 1


if __name__ == "__main__":
    sys.exit(main())
