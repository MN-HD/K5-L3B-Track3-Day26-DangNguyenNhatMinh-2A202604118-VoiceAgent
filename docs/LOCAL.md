# Chạy phiên bản cục bộ trên Windows

Cấu hình đã thử dùng Python 3.13, Pipecat 1.18.0, Faster Whisper 1.2.1, Piper 1.4.1 và [Ollama](https://ollama.com/download/windows). Mở Ollama trước. Cần mạng để cài và tải các mô hình. Sau khi tải, ứng dụng dùng dịch vụ cục bộ. Không cần khóa API.

Thực hiện từ thư mục gốc trong PowerShell trên máy mới. Nếu đã có tệp cấu hình riêng, hãy sao lưu trước khi đặt các tham số bên dưới. Xem [README gốc](../README.md) để dùng các dịch vụ đám mây.

```powershell
py -3.13 -m venv .venv
$env:PYTHONUTF8 = "1"
$python = ".\.venv\Scripts\python.exe"
& $python -m pip install -e ".[dev,local]"
ollama pull qwen3:4b-instruct
if (!(Test-Path .env)) { Copy-Item .env.example .env }
@'
from pathlib import Path
import os
from dotenv import set_key
from huggingface_hub import hf_hub_download

root = Path(os.environ["LOCALAPPDATA"]) / "Day26Local" / "models"
pho = root / "pho-small"
for name in ["model.bin", "config.json", "vocabulary.json"]:
    hf_hub_download("qbsmlabs/PhoWhisper-small", name, local_dir=pho,
                    revision="ca0f393264c86a98ae2b9d39d58db1533474bcc3")
hf_hub_download("Systran/faster-whisper-small", "tokenizer.json", local_dir=pho)
voice = "vi_VN-vais1000-medium"
for suffix in [".onnx", ".onnx.json"]:
    path = hf_hub_download("rhasspy/piper-voices", "vi/vi_VN/vais1000/medium/" + voice + suffix)
    (root / (voice + suffix)).write_bytes(Path(path).read_bytes())
for key, value in {
    "LOCAL_VOICE": "true", "STT_MODEL": "pho-small", "TTS_MODEL": "piper",
    "TTS_VOICE": voice, "TTS_SPEED": "1.0", "LLM_MODEL": "qwen3:4b-instruct",
    "LLM_BASE_URL": "http://127.0.0.1:11434/v1", "LLM_TEMPERATURE": "0",
    "LLM_MAX_TOKENS": "180", "VAD_STOP_SECS": "0.6", "VAD_CONFIDENCE": "0.7",
    "ALLOW_INTERRUPTIONS": "true", "KB_TOP_K": "3", "KB_MIN_SCORE": "0.2",
    "AGENT_LANGUAGE": "vi", "KNOWLEDGE_PATH": "knowledge/faq.md",
    "AGENT_NAME": "Trợ lý học tập Minh",
    "AGENT_GREETING": "Xin chào. Mình là trợ lý hướng dẫn nộp bài. Bạn muốn hỏi gì về bài thực hành hôm nay?",
    "AGENT_PERSONA": "Bạn hỗ trợ học viên tra cứu quy định nộp bài thực hành ngày hai mươi sáu. Trả lời ngắn gọn, rõ ràng, thân thiện. Không suy đoán thông tin ngoài tài liệu. Đọc các con số bằng tiếng Việt."
}.items():
    set_key(".env", key, value)
'@ | & $python -
.\.venv\Scripts\voice-agent.exe check --online
.\.venv\Scripts\voice-agent.exe run
```

Mở [trình duyệt](http://localhost:7860/client/), chọn micro rồi bấm Connect. Dùng tai nghe khi bật ngắt lời. Lệnh kiểm tra trực tuyến ở chế độ cục bộ chỉ xác nhận Ollama có mô hình. Khi kết nối, ứng dụng mới nạp giọng đọc và mô hình nhận dạng. Nếu máy có biến môi trường trùng tên, kiểm tra lại cấu hình thực tế trong nhật ký.

Mã chạy thử ở [tools/voice_trial.py](../tools/voice_trial.py) tự bật ngắt lời, tạo nhật ký cục bộ và dừng tiến trình do nó khởi động sau khi người thử ngắt kết nối và nhấn Enter. Không chạy song song với máy chủ ở trên. Phiên mới có mã riêng. Các tệp nhật ký thô được loại khỏi Git.
