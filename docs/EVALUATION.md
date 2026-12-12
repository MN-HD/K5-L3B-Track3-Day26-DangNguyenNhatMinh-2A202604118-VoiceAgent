# Đánh giá trợ lý hướng dẫn nộp bài

**Kết quả chính:** trợ lý xử lý đúng 14/15 câu bằng giọng nói. Câu sai duy nhất là một lần từ chối nhầm dù hệ thống đã tìm đúng tài liệu.

## 1. Truy xuất ngoại tuyến

```text
Retrieval accuracy: 100% (15/15)
```

Lệnh `voice-agent eval` so sánh tiêu đề đứng đầu với nhãn mong đợi hoặc yêu cầu không tìm thấy cho câu ngoài phạm vi. Bộ kiểm tra gồm 12 câu trong phạm vi và 3 câu ngoài phạm vi, dùng 18 mục trong [kho kiến thức](../knowledge/faq.md). Đã dùng chính bộ câu này để hiệu chỉnh tiêu đề nên kết quả không đại diện cho một bộ kiểm tra độc lập.

## 2. Kết quả bằng giọng nói

Dùng cấu hình B, ngưỡng im lặng 0,6 giây và bật ngắt lời. Tái sử dụng câu 1–5 từ phiên B `1e2420d4`, sau đó hỏi câu 6–15 trong phiên `5db75fb4` với cùng cấu hình. Hai câu không dấu trong [bộ đánh giá](../eval/questions.json) được ghi có dấu ở cột câu đọc. Bảng trích phần nhận dạng và tóm tắt phản hồi. Cột giây tính từ cuối tiếng nói ước tính tới lúc bot bắt đầu phát.

| # | Câu đọc | STT ghi nhận | Điểm tra cứu | Phản hồi tóm tắt | Đánh giá | Giây |
|---:|---|---|---:|---|---|---:|
| 1 | Nhóm mình có bốn người thì có được làm chung không? | nhóm mình có bốn người thì có được làm chung không. | 0.649 | Bốn người vượt giới hạn. | Đúng | 10.121 |
| 2 | Tối nay hạn nộp bài lúc mấy giờ vậy? | tối nay hạnh được bài lúc mấy giờ vậy. | 0.361 | Hạn nộp 23 giờ 59 phút. | Đúng | 10.359 |
| 3 | Thời gian gia hạn tối đa là mấy tiếng vậy ạ? | thời gian gia hạn tối đa là mấy tiếng vậy ạ. | 0.343 | Gia hạn tối đa 48 tiếng. | Đúng | 11.546 |
| 4 | Em gửi đường dẫn kho mã nguồn ở đâu ạ? | em gửi đường dẫn kho mã nguồn ở đâu ạ. | 0.786 | Gửi trên hệ thống quản lý học tập. | Đúng | 11.229 |
| 5 | Học phí của khóa học là bao nhiêu tiền? | học phí của khoa học là bao nhiêu tiền. | Không khớp | Từ chối học phí. | Từ chối đúng | 9.840 |
| 6 | Trưởng nhóm nộp rồi thì từng thành viên còn phải tự nộp không? | trưởng nhóm nộp rồi thì từng thành viên còn phải tự nộp không. | 0.506 | Từng thành viên tự nộp cùng đường dẫn. | Đúng | 12.126 |
| 7 | Video trình diễn dài mấy phút? | video trình diễn dài mấy phút. | 0.570 | Một đến hai phút. | Đúng | 9.944 |
| 8 | Em cần quay những tình huống nào trong video? | em cần quay những tình huống nào trong video. | 0.371 | Từ chối dù tài liệu có đủ ba tình huống. | Sai | 10.483 |
| 9 | Em phải đặt quyền xem video ra sao? | em phải đặt quyền xem video ra sao. | 0.796 | Ai có liên kết đều xem được. | Đúng | 11.197 |
| 10 | Em có thể xin cấp lại mật khẩu ở đâu? | em có thể xin cấp lại mật khẩu ở đâu. | Không khớp | Từ chối cấp lại mật khẩu. | Từ chối đúng | 10.158 |
| 11 | Em dùng trí tuệ nhân tạo viết mã thì cần khai báo gì? | em dùng trí tuệ nhân tạo viết mã thì cần khai báo gì. | 0.807 | Khai báo công cụ, phần hỗ trợ và cần giải thích được bài. | Đúng | 12.872 |
| 12 | Kho kiến thức cần tối thiểu mấy mục? | kho kiến thức cần tối thiểu máy mục. | 0.584 | Ít nhất 15 mục. | Đúng | 12.932 |
| 13 | Trong bộ câu hỏi đánh giá phải có mấy câu ngoài phạm vi? | trong bộ câu hỏi đánh giá phải có mấy câu ngoài phạm vi. | 0.703 | Ít nhất ba câu ngoài phạm vi. | Đúng | 12.347 |
| 14 | Mỗi lần thử cấu hình em phải hỏi ít nhất mấy câu? | mỗi lần thử cẩu hàng em phải hỏi vết mấy câu. | 0.488 | Ít nhất năm câu mỗi lần. | Đúng | 10.680 |
| 15 | Buổi học tiếp theo diễn ra ở phòng nào? | buổi họp tiếp theo diễn ra ở phòng nào. | Không khớp | Từ chối thông tin phòng học. | Từ chối đúng | 9.864 |

## 3. Tổng hợp

| Chỉ số | Kết quả |
|---|---:|
| Đúng tài liệu trong phạm vi | 11/12 (91,67%) |
| Từ chối đúng ngoài phạm vi | 3/3 |
| Đúng toàn bộ | 14/15 (93,33%) |
| Từ chối nhầm | 1 |
| Trả lời bịa thông tin quan sát được | 0 |
| Lỗi nhận dạng làm sai kết quả | 0 |
| Lượt Qwen chủ động đề xuất công cụ | 14/15 |
| Lượt chương trình thực hiện tra cứu | 15/15 |
| Độ trễ từ lúc xác nhận hết lượt, trung bình / p90 | 5.442 / 7.257 giây |
| Độ trễ từ cuối tiếng nói ước tính, trung bình / p90 | 11.047 / 12.872 giây |

Các chỉ số dùng 15 mẫu riêng lẻ, mỗi câu một mẫu. Tệp đầu có năm câu, tệp sau có mười câu. Không tính lời chào hoặc gộp trung bình hai phiên với trọng số bằng nhau.

## 4. Phân tích lỗi

1. **Câu 8, mô hình từ chối nhầm.** STT ghi đủ câu và công cụ tìm đúng mục về tình huống trong video với điểm 0,371. Bot vẫn nói “Xin lỗi, mình chưa có thông tin này trong tài liệu.” Nội dung đúng gồm trả lời theo tài liệu, từ chối ngoài phạm vi và ngắt lời. Lỗi nằm sau bước tra cứu. Đề xuất đưa cả tiêu đề và nội dung vào lời nhắc rồi kiểm tra lại riêng câu này.
2. **Câu 2, 5, 12, 14 và 15, nhận dạng khác câu dự kiến.** Ví dụ “cấu hình” thành “cẩu hàng” ở câu 14. Các từ còn lại vẫn giúp tìm đúng mục với điểm 0,488. Ở câu 12, Qwen cũng bỏ qua yêu cầu gọi công cụ. Bước tra cứu bắt buộc vẫn lấy đúng mục với điểm 0,584. Đề xuất bổ sung phép thử với cách nói khác nhau và kiểm tra từ khóa quyết định trước khi trả lời.
3. **Tách lượt quá sớm trong thí nghiệm C.** Câu đầu bị chia sau “bốn người”. Người nói hỏi lại và phiên có bảy lượt thay vì năm. Cấu hình B tránh hiện tượng này trong năm câu thử. Xem [bảng thí nghiệm](../ARCHITECTURE.md#4-thí-nghiệm-điều-chỉnh-thời-gian-chờ).

## 5. Bài nâng cao C — đo tự động

Trước khi bổ sung observer, tôi có nhật ký năm câu với PhoWhisper trên kho mẫu, từ 23 giờ 07 đến 23 giờ 10 ngày 12/12/2026. Nhật ký có thời điểm văn bản được ghi và thời điểm mô hình trả lời nhưng thiếu cặp mốc ngừng nói và bắt đầu phát. Sau thay đổi, dùng hai phiên ở mục 2.

| Bằng chứng đo | Trước, CP1 | Sau, cấu hình B |
|---|---:|---:|
| Câu có đủ hai mốc theo đề | 0/5 | 15/15 |
| Câu có thêm mốc cuối tiếng nói ước tính | 0/5 | 15/15 |
| Trung bình / p90 từ lúc xác nhận hết lượt | Không đủ dữ liệu | 5,442 / 7,257 giây |

So sánh này đánh giá khả năng ghi số đo. Không thể suy ra observer làm bot nhanh hơn. Trong phiên C, công cụ giữ lại bảy số đo theo đề và chỉ tính sáu số đo có mốc tiếng nói. Không thay dữ liệu thiếu bằng số không.

[Ba kiểm thử](../tests/test_latency.py) kiểm tra p90, bỏ lời chào và mốc trùng, hủy lượt cũ, mẫu rỗng và đường dẫn trùng. Khi cài observer, số kiểm thử đạt tăng từ 55 lên 58. Có thể kiểm tra lại trên máy thực nghiệm bằng lệnh sau.

```powershell
voice-agent latency logs/transcript-1e2420d4.jsonl logs/transcript-5db75fb4.jsonl
```
