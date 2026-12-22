# BIÊN BẢN LUYỆN TẬP DEMO 3 VAI TRÒ & ĐỐI CHIẾU CUỐI - TUẦN 11

**Người thực hiện:** Thân Thành Nam (`24810090`)  
**Kịch bản tham chiếu:** `docs/tests/week9_demo_script.md`  
**Ảnh minh chứng đối chiếu:** `docs/screenshots/` (`01_student_home.png`, `01_student_chatbot.png`, `02_advisor_panel.png`, `03_admin_stats.png`)

---

## 1. KẾT QUẢ LUYỆN TẬP DEMO THEO TỪNG VAI TRÒ

| Vai trò | Luồng kiểm tra trực tiếp | Trạng thái | Ghi chú chuẩn bị bảo vệ |
| :--- | :--- | :---: | :--- |
| **Sinh viên** (`sinhvien_demo`) | Đăng nhập -> Bật Dark Mode -> Lọc câu hỏi -> Upvote AJAX -> Xem Cẩm nang RAG -> Hỏi Chatbot -> Đặt lịch 1-1 -> Lọc thông báo chưa đọc | Đạt | Đã có sẵn dữ liệu mẫu từ `python manage.py seed_defense_demo`. |
| **Cố vấn** (`covan_demo_cntt`) | Đăng nhập -> Xem tên thật câu hỏi ẩn danh -> Trả lời câu hỏi -> Duyệt lịch hẹn -> Lọc & ẩn hàng loạt `moderation_queue` | Đạt | Đảm bảo thông báo realtime phát tức thời về tài khoản sinh viên. |
| **Admin** (`AdvisorProfile.role='admin'`) | Đăng nhập -> Xem Chart.js `/stats/` -> Xuất CSV `/stats/export/csv/` -> Kiểm tra `/health/` | Đạt | File `hcmute_stats_report.csv` mở trên Excel chuẩn tiếng Việt (UTF-8 BOM). |

## 2. ĐỐI CHIẾU LƯU Ý API KEY TRƯỚC BẢO VỆ
- Trong log Tuần 10, `chatbot` có 1 lần fallback sang `gemini-flash-lite-latest` khi `gemini-3.5-flash` gặp HTTP `503` từ phía Google API; cơ chế fallback trong `gemini_client.py` xử lý mượt mà không làm gián đoạn phản hồi.
- Khuyến nghị trước giờ bảo vệ: kiểm tra lại biến `GEMINI_API_KEY` trong `hssv/.env` còn hạn mức (quota) và mạng ổn định.
