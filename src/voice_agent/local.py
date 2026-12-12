"""Local Vietnamese Pipecat services. Only the loopback Ollama server is used."""

import os
from pathlib import Path

from loguru import logger
from openai import AsyncOpenAI, OpenAIError
from pipecat.frames.frames import (
    LLMContextFrame,
    LLMFullResponseEndFrame,
    LLMFullResponseStartFrame,
    LLMTextFrame,
)
from pipecat.processors.frame_processor import FrameProcessor
from pipecat.transcriptions.language import Language

from .prompts import NOT_FOUND_REPLY
from .tools import search_knowledge

URL = "http://127.0.0.1:11434/v1"
TOOL = {
    "type": "function",
    "function": {
        "name": "search_knowledge",
        "description": "Mandatory first action. Search the Vietnamese knowledge base.",
        "parameters": {
            "type": "object",
            "properties": {"query": {"type": "string", "description": "Original question"}},
            "required": ["query"],
        },
    },
}


def build_local(cfg, kb):
    from pipecat.services.piper.tts import PiperTTSService
    from pipecat.services.whisper.stt import WhisperSTTService

    root = Path(os.getenv("LOCALAPPDATA") or Path.home()) / "Day26Local" / "models"
    models = Path(os.getenv("DAY26_MODELS", str(root)))
    if cfg.stt_model == "pho-small":
        model = models / "pho-small"
    else:
        repo = models / "whisper" / f"models--Systran--faster-whisper-{cfg.stt_model}"
        snapshots = list((repo / "snapshots").glob("*/model.bin"))
        if not snapshots:
            raise FileNotFoundError(f"Missing Whisper model under {repo}")
        model = max(snapshots, key=lambda p: p.stat().st_mtime).parent

    if not (model / "model.bin").is_file():
        raise FileNotFoundError(f"Missing speech model under {model}")

    if not (models / f"{cfg.tts_voice}.onnx").is_file():
        raise FileNotFoundError(f"Missing Piper voice under {models}")

    logger.info("Vietnamese speech model: {}", model)

    stt = WhisperSTTService(
        device="cpu",
        compute_type="int8",
        trailing_silence_secs=0.5,
        settings=WhisperSTTService.Settings(
            model=str(model),
            language=Language.VI,
        ),
    )
    tts = PiperTTSService(
        download_dir=models,
        settings=PiperTTSService.Settings(voice=cfg.tts_voice, length_scale=1 / cfg.tts_speed),
    )
    # Use an ASCII-safe pronunciation data path on Windows.
    if os.name == "nt":
        import shutil

        from piper.phonemize_espeak import ESPEAK_DATA_DIR

        data = root / "espeak-ng-data"
        if not (data / "phontab").is_file():
            shutil.copytree(ESPEAK_DATA_DIR, data, dirs_exist_ok=True)

        if not (data / "phontab").is_file():
            raise FileNotFoundError(f"Missing Piper pronunciation data: {data}")

        tts._voice.espeak_data_dir = data
        logger.info("Piper pronunciation data: {}", data)

    return stt, LocalQA(cfg, kb), tts


class LocalQA(FrameProcessor):
    """Answer the latest question using only the top FAQ result."""

    def __init__(self, cfg, kb):
        super().__init__()
        self.cfg = cfg
        self.kb = kb
        self.client = AsyncOpenAI(base_url=URL, api_key="ollama", timeout=45, max_retries=0)

    async def cleanup(self):
        await self.client.close()
        await super().cleanup()

    async def answer(self, question):
        cfg = self.cfg
        first = await self.client.chat.completions.create(
            model=cfg.llm_model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Your first action MUST be calling search_knowledge for every "
                        "question. Copy the original Vietnamese question verbatim. "
                        "Never answer before receiving the tool result."
                    ),
                },
                {"role": "user", "content": question},
            ],
            tools=[TOOL],
            temperature=0,
            max_tokens=150,
        )
        calls = first.choices[0].message.tool_calls or []
        native = any(c.function.name == "search_knowledge" for c in calls)
        # Preserve the actual STT wording even if the model changes its arguments.
        result = search_knowledge(self.kb, cfg, question)
        best = result["results"][0] if result["found"] else None
        logger.info(
            "search_knowledge native={} query={!r} match={} score={}",
            native, question, best and best["question"], best and best["score"],
        )
        if not best:
            return NOT_FOUND_REPLY["vi"]
        response = await self.client.chat.completions.create(
            model=cfg.llm_model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        f"Bạn là {cfg.agent_name}. {cfg.persona} "
                        "Chỉ trả lời theo tài liệu, tối đa hai câu tiếng Việt ngắn. "
                        "Không dùng markdown. Nếu tài liệu không đủ, hãy nói: "
                        + NOT_FOUND_REPLY["vi"]
                    ),
                },
                {
                    "role": "user",
                    "content": f"Tài liệu: {best['answer']}\nCâu hỏi: {question}",
                },
            ],
            temperature=cfg.llm_temperature,
            max_tokens=cfg.llm_max_tokens,
        )
        return (response.choices[0].message.content or "").strip() or NOT_FOUND_REPLY["vi"]

    async def process_frame(self, frame, direction):
        await super().process_frame(frame, direction)
        if not isinstance(frame, LLMContextFrame):
            await self.push_frame(frame, direction)
            return
        if frame.speculation:
            return
        messages = frame.context.get_messages()
        user = next(
            (m for m in reversed(messages) if isinstance(m, dict) and m.get("role") == "user"),
            None,
        )
        if not user:
            return
        question = user["content"]
        if isinstance(question, list):
            question = " ".join(p.get("text", "") for p in question if isinstance(p, dict))
        if not question or not question.strip():
            return
        try:
            answer = await self.answer(question)
        except OpenAIError as exc:
            logger.error("Local Ollama error: {}", exc)
            answer = "Mình đang gặp lỗi kết nối. Bạn vui lòng thử lại nhé."
        logger.info("Local answer: {}", answer)
        await self.push_frame(LLMFullResponseStartFrame())
        await self.push_frame(LLMTextFrame(answer))
        await self.push_frame(LLMFullResponseEndFrame())
