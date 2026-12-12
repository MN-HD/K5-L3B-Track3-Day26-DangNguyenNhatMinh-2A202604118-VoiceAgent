from types import SimpleNamespace
from unittest.mock import AsyncMock

from voice_agent.config import load_config
from voice_agent.knowledge import KnowledgeBase
from voice_agent.local import LocalQA
from voice_agent.prompts import NOT_FOUND_REPLY


def test_local_config_without_cloud_keys(base_env):
    base_env.pop("OPENAI_API_KEY")
    cfg = load_config({
        **base_env,
        "LOCAL_VOICE": "true",
        "LLM_MODEL": "qwen3:4b-instruct",
        "STT_MODEL": "small",
        "TTS_VOICE": "vi_VN-vais1000-medium",
        "AGENT_GREETING": "Xin chào",
    })
    cfg.validate()
    assert not cfg.required_providers()


async def test_missing_tool_call_cannot_bypass_retrieval(base_env):
    cfg = load_config(base_env)
    kb = KnowledgeBase.from_file(cfg.knowledge_path)
    message = SimpleNamespace(tool_calls=[], content="Unsupported answer")
    create = AsyncMock(return_value=SimpleNamespace(choices=[SimpleNamespace(message=message)]))
    agent = SimpleNamespace(
        cfg=cfg,
        kb=kb,
        client=SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create))),
    )
    assert await LocalQA.answer(agent, "giá vàng hôm nay") == NOT_FOUND_REPLY["vi"]
    create.assert_awaited_once()
