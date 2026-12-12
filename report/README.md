# Trợ lý học tập Minh · Bài cá nhân ngày 26

**Đặng Nguyễn Nhật Minh · 2A202604118 · L3B · Track 3**

Trợ lý hướng dẫn học viên chuẩn bị và nộp bài thực hành ngày 26. Tất cả bước suy luận giọng nói, tra cứu và sinh câu trả lời chạy trên máy cá nhân.

## Video trình diễn

[Xem video trình diễn Voice Agent trên Google Drive](https://drive.google.com/file/d/1Gs11CRQtPHjiqxPWs5ILuBLaKHQhMJPL/view?usp=sharing)

## Kết quả

- [Kiến trúc và ba thí nghiệm](../ARCHITECTURE.md). Chọn thời gian chờ 0,6 giây và cho phép ngắt lời.
- [Đánh giá bằng giọng nói](../docs/EVALUATION.md). Truy xuất ngoại tuyến đúng 15/15, trả lời hoặc từ chối đúng 14/15. Câu 8 bị từ chối nhầm.
- [Bài nâng cao C](../src/voice_agent/latency.py). Ghi hai mốc thời gian theo lượt và thống kê trung bình, p90.
- [Cách chạy cục bộ](../docs/LOCAL.md).

## Khai báo sử dụng AI

| Công cụ | Phạm vi sử dụng |
|---|---|
| ChatGPT (Codex) | Đọc đề, đề xuất cấu hình, tạo mã tích hợp PhoWhisper, Ollama và Piper, hỗ trợ gỡ lỗi, viết bộ đo và kiểm thử, soạn câu hỏi từ quy định, phân tích nhật ký và soạn báo cáo tiếng Việt. |
| Qwen3 4B Instruct, PhoWhisper, Piper | Các mô hình chạy trong ứng dụng để xử lý câu hỏi và giọng nói. |

Tôi chạy các lệnh trên máy cá nhân, trực tiếp đặt câu hỏi qua micro và thu kết quả. Số liệu được tổng hợp từ các lần chạy thực tế, gồm cả lượt nhận dạng sai và lần từ chối nhầm.
