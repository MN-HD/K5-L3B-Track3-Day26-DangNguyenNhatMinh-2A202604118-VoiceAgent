# Trợ lý học tập Minh · Kiến trúc và quyết định triển khai

## 1. Người dùng và luồng xử lý

Học viên L3B có thể hỏi bằng tiếng Việt về cách làm nhóm, nộp bài, quay video, đánh giá và chấm điểm bài thực hành ngày 26. Phạm vi giới hạn trong 18 mục do tôi biên soạn từ [hướng dẫn nộp](SUBMISSION.md), [quy định](RULES.md), [tiêu chí chấm](RUBRIC.md), [các mốc thực hành](CHECKPOINTS.md) và [biểu mẫu nhóm](TEAM.md) tại phiên bản đề `59420c8`. Các câu hỏi về học phí, tài khoản hoặc phòng học nằm ngoài phạm vi.

```mermaid
flowchart TD
  A["Micro trên Edge"] --> B["SmallWebRTC và Silero VAD"]
  B --> C["PhoWhisper chuyển âm thanh thành chữ"]
  C --> D["Bộ tổng hợp lượt nói"]
  D --> E["LocalQA yêu cầu Qwen gọi công cụ"]
  E --> F["search_knowledge tra cứu FAQ"]
  F --> G{"Đạt ngưỡng?"}
  G -->|Có| H["Qwen diễn đạt theo mục đầu tiên"]
  G -->|Không| I["Câu từ chối cố định"]
  H --> J["Piper đọc câu trả lời"]
  I --> J
  J --> K["WebRTC phát về trình duyệt"]
  D -.-> L["Nhật ký JSONL theo phiên"]
  K -.-> L
```

Sơ đồ mô tả luồng chức năng. Trong [bot.py](src/voice_agent/bot.py), bộ tổng hợp phía người dùng quản lý VAD và phối hợp với STT qua các khung sự kiện. Bộ tổng hợp phía trợ lý ghi lại phần trả lời của từng lượt. [LatencyObserver](src/voice_agent/latency.py) ghi số đo vào cùng tệp trong `logs/`. Trợ lý cục bộ lấy câu người dùng mới nhất nên câu hỏi tiếp nối cần nêu rõ chủ đề.

## 2. Cấu hình chốt

| Thành phần | Cấu hình | Cơ sở lựa chọn |
|---|---|---|
| STT | PhoWhisper small, tiếng Việt, CPU int8 | Trên cùng đoạn ghi 5,88 giây, Whisper small nhận “giảm đỗ trễ”, PhoWhisper nhận đúng “giảm độ trễ”. Đây chỉ là một phép thử. |
| LLM | Ollama 0.40.22, Qwen3 4B Instruct, nhiệt độ 0, tối đa 180 token | Dùng được công cụ cục bộ. Bước tra cứu bắt buộc bù cho lượt mô hình bỏ qua lời gọi. |
| TTS | Piper 1.4.1, vi_VN-vais1000-medium, tốc độ 1,0 | Đọc tiếng Việt trên máy. Dữ liệu phát âm được sao chép sang đường dẫn cục bộ để tránh lỗi tìm phontab trên Windows. |
| Lượt nói | Silero VAD, độ tin cậy 0,7, chờ 0,6 giây, cho phép ngắt lời | B ghi nhận đủ năm lượt cho năm câu. |
| Tri thức | 18 mục, KB_TOP_K=3, KB_MIN_SCORE=0.2 | Công cụ trả tối đa ba mục. LocalQA chỉ chuyển nội dung mục đầu cho mô hình để hạn chế lẫn quy định. |

Tôi dùng đường chạy cục bộ để tránh chi phí API. Mốc so sánh là cấu hình cục bộ hoạt động sau CP1. Tôi chưa chạy bộ dịch vụ OpenAI mặc định. Khi chạy thử CP1, tôi tắt ngắt lời để cô lập lỗi nhận dạng. Cả ba thí nghiệm CP4 đều bật lại tính năng này.

## 3. Tra cứu và giới hạn câu trả lời

[LocalQA](src/voice_agent/local.py) yêu cầu Qwen gọi công cụ trước. Dù Qwen có đề xuất lệnh hay không, chương trình luôn chạy [search_knowledge](src/voice_agent/tools.py) một lần với nguyên văn câu nhận dạng. Bản trả lời trực tiếp của lượt mô hình đầu tiên bị bỏ qua. Cờ `native` chỉ phản ánh việc mô hình đề xuất công cụ.

Bộ tìm kiếm bỏ dấu, chuẩn hóa chữ thường, loại từ phổ biến và đối chiếu âm tiết đơn cùng cặp âm tiết với trọng số IDF. Tiêu đề có trọng số 1, nội dung 0,6. Khi không đạt ngưỡng, chương trình trả câu từ chối cố định. Khi có kết quả, lời nhắc giới hạn câu trả lời trong hai câu tiếng Việt dựa vào tài liệu. Mô hình vẫn có thể từ chối nhầm như ở câu 8. Nhật ký cục bộ chứa văn bản, thời điểm và kết quả tra cứu. Chỉ trích đoạn đã rà soát được đưa vào báo cáo. Không đưa khóa, âm thanh, video hay toàn bộ nhật ký lên Git.

## 4. Thí nghiệm điều chỉnh thời gian chờ

Ngày 12/12/2026, mỗi phiên dùng năm câu đầu của bộ đánh giá theo cùng thứ tự dự kiến. Chỉ thay đổi VAD_STOP_SECS. Tính đúng khi trả lời đúng hoặc từ chối đúng ngay lần đầu cho một câu trọn vẹn. Không tính lượt hỏi lại để nâng điểm.

| Phiên | Chờ (giây) | Từ lúc ước tính ngừng nói, TB / p90 (giây) | Từ lúc xác nhận hết lượt, TB / p90 (giây) | Câu bị tách quan sát được | Đúng lần đầu |
|---|---:|---:|---:|---:|---:|
| A · 68b54baf | 1,0 | 12,228 / 17,426 | 6,218 / 11,423 | 0 | 5/5 |
| B · 1e2420d4 | 0,6 | 10,619 / 11,546 | 5,016 / 5,942 | 0 | 5/5 |
| C · f161a32a | 0,2 | 10,206 / 11,340 | 5,119 / 6,137 | 1 | 4/5 |

A và B có năm số đo cho mỗi chỉ số. A có lượt đầu mất 17,426 giây. Nếu bỏ lượt đầu ở cả hai phiên, chênh lệch sẽ nhỏ hơn. C có bảy lượt do câu đầu bị tách và được hỏi lại. Chỉ sáu lượt có mốc kết thúc âm thanh. Câu đầu cuối cùng được trả lời đúng, nhưng không đạt tiêu chí hoàn thành ngay lượt đầu. Một phản hồi của bot cũng bị ngắt. Đây là hai hiện tượng khác nhau.

**Chọn B.** B có đủ năm cặp hỏi đáp, thời gian trung bình thấp hơn A và tránh được hiện tượng tách câu đã thấy ở C. Chênh lệch giữa các phiên chưa đủ để kết luận riêng VAD gây ra toàn bộ thay đổi. Số lần thử ít và thời gian xử lý mô hình cũng thay đổi.

## 5. Xử lý lỗi

| Trường hợp | Hành vi và bằng chứng |
|---|---|
| Ngoài tài liệu | Cả ba câu ngoài phạm vi đều được từ chối. |
| Nhận dạng sai hoặc mơ hồ | Câu 14 bị sai nhiều từ nhưng truy xuất đúng. Chưa có cơ chế hỏi lại riêng cho câu mơ hồ. Đề xuất yêu cầu xác nhận khi hai kết quả đầu gần bằng nhau. |
| Người dùng nói chen | Cho phép ngắt. Phiên C ghi một phản hồi bị ngắt và lượt người dùng tiếp theo. |
| Lỗi dịch vụ | Lệnh kiểm tra truy vấn danh sách mô hình Ollama. Khi khách OpenAI báo lỗi trong LocalQA, bot yêu cầu thử lại. Chưa thử chủ động lỗi 401, 429 hoặc hết thời gian chờ. |
| Im lặng dài | Chưa có chính sách tự nhắc hoặc kết thúc phiên. Chưa đo riêng tình huống này. |

## 6. Tái hiện và đo độ trễ

Máy thử chạy Windows, Intel Core i7-12650H, RAM 15,7 GB, RTX 2050 4 GB, Edge, Python 3.13.17 và Pipecat 1.18.0. Trình duyệt và máy chủ chạy trên cùng máy qua localhost. Ollama dùng địa chỉ 127.0.0.1, cổng 11434. Không đo băng thông Internet. Xem [hướng dẫn chạy cục bộ](docs/LOCAL.md).

Chạy `python tools/voice_trial.py 0.6` để thử năm câu hoặc thêm `--full` để thử toàn bộ. Đổi 0.6 thành 1.0 hoặc 0.2 để tái hiện các cấu hình còn lại. Lệnh `voice-agent latency logs/transcript-*.jsonl` gộp các phiên có số đo. Để so sánh cấu hình, truyền riêng từng tệp.

Observer chỉ xử lý lần phát đầu của mỗi khung, bỏ lời chào và xóa mốc chờ khi người dùng nói lại. Chỉ số theo đề lấy hiệu giữa BotStartedSpeakingFrame và UserStoppedSpeakingFrame. Chỉ số bổ sung tính từ VADUserStoppedSpeakingFrame trừ khoảng im lặng xác nhận. Cả hai dùng đồng hồ pipeline và kết thúc khi bot bắt đầu phát ở phía máy chủ. Không đo thời điểm âm thanh tới tai người dùng. Phân vị 90 lấy phần tử thứ ⌈0,9n⌉ sau khi sắp tăng dần, đánh số từ 1.
