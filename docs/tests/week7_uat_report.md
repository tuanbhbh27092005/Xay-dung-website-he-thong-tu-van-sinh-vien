# BIÊN BẢN KIỂM THỬ CHẤP NHẬN NGƯỜI DÙNG (UAT) - TUẦN 7

**Đề tài:** Xây dựng Website Hệ thống Tư vấn Sinh viên tích hợp AI Chatbot RAG (HCMUTE)  
**Nhóm thực hiện:** Phạm Hoàng Thái Tuấn (`24810104`), Thân Thành Nam (`24810090`)  
**Đối tượng tham gia UAT:** Nhóm 4 sinh viên thử nghiệm (2 sinh viên CNTT, 1 sinh viên Cơ khí, 1 tài khoản Cố vấn học tập)  
**Môi trường kiểm thử:** Django 5.1.7 + MySQL 8.0 + Gemini API live (`docs/tests/week7_test_log.txt`)

---

## 1. BẢNG ĐO THỜI GIAN PHẢN HỒI TỪNG TRANG TRỌNG TÂM (SLA < 1500ms)

Số liệu đo thực tế từ test tự động `TC-30` (`test_tc30_uat_page_response_time_sla` trong `docs/tests/week7_test_log.txt`):

| STT | Tên trang / Endpoint | Đường dẫn (URL) | HTTP Status | Thời gian phản hồi | Ngưỡng SLA | Kết quả |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: |
| 1 | Trang chủ | `/` | 200 | `14.4 ms` | < 1500 ms | Đạt |
| 2 | Tìm kiếm câu hỏi đa tiêu chí | `/search/` | 200 | `12.8 ms` | < 1500 ms | Đạt |
| 3 | Cẩm nang học đường (RAG) | `/news/cam-nang/` | 200 | `7.1 ms` | < 1500 ms | Đạt |
| 4 | Trợ lý AI Chatbot | `/chatbot/` | 200 | `43.2 ms` | < 1500 ms | Đạt |
| 5 | Hướng dẫn sử dụng *(mới Tuần 7)* | `/huong-dan/` | 200 | `5.9 ms` | < 1500 ms | Đạt |
| 6 | Liên hệ *(mới Tuần 7)* | `/lien-he/` | 200 | `5.0 ms` | < 1500 ms | Đạt |
| 7 | Production Health Check *(mới Tuần 7)* | `/health/` | 200 | `0.5 ms` | < 1500 ms | Đạt |

---

## 2. KỊCH BẢN NGHIỆM THU UAT & BIÊN BẢN LỖI PHÁT HIỆN / KHẮC PHỤC

| Mã lỗi / Phản hồi | Mô tả vấn đề phát hiện khi UAT | Mức độ | Trạng thái & Cách khắc phục |
| :--- | :--- | :---: | :--- |
| **UAT-01** | Hai liên kết **Hướng dẫn sử dụng** và **Liên hệ** ở Footer trước Tuần 7 trỏ về `#` (không có nội dung). | Trung bình | **Đã khắc phục:** Xây dựng 2 trang `/huong-dan/` (`user_guide.html`) và `/lien-he/` (`contact.html`), cập nhật `base.html` (`TC-29` Đạt). |
| **UAT-02** | Admin cần xuất số liệu Questions và Chatbot ra Excel để báo cáo Khoa định kỳ nhưng Dashboard chỉ xem trực tuyến. | Trung bình | **Đã khắc phục:** Bổ sung route `/stats/export/csv/` (`export_stats_csv`) xuất file UTF-8 BOM mở trực tiếp trên Excel không lỗi font (`TC-27` Đạt). |
| **UAT-03** | Người dùng chưa đăng nhập bấm vào `/chatbot/` bị chuyển hướng `302` sang trang đăng nhập (do `@login_required`), gây bất ngờ khi kiểm thử tự động chưa login. | Nhỏ | **Đã ghi nhận & xử lý:** Giữ `@login_required` để bảo vệ lịch sử hội thoại cá nhân và chống spam API; bổ sung hướng dẫn rõ ở trang `/huong-dan/` và cập nhật `force_login` trong kịch bản đo SLA (`TC-30` Đạt). |
| **UAT-04** | Trước Tuần 6, log chạy test xuất hiện cảnh báo `403` do `GEMINI_API_KEY` cũ bị Google đánh dấu leaked. | Nghiêm trọng | **Đã khắc phục triệt để:** Nạp key mới qua `.env` (không đưa vào Git), chạy lại toàn bộ 20 tests trong `week7_test_log.txt` sạch lỗi 403 (`Ran 20 tests in 37.953s - OK`). |

---

## 3. KẾT LUẬN CHUNG UAT

- **Tổng số test tự động toàn hệ thống:** `20/20` tests đạt `OK` (`37.953s`).
- **Tốc độ phản hồi giao diện:** Mọi trang trọng tâm đều phản hồi dưới `45 ms`, vượt xa ngưỡng yêu cầu `< 1500 ms`.
- **Kết luận:** Hệ thống sẵn sàng bước vào giai đoạn hoàn thiện báo cáo tổng kết và đóng gói bàn giao.
