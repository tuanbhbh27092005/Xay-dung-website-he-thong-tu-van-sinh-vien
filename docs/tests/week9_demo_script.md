# KỊCH BẢN TRÌNH DIỄN BẢO VỆ ĐỀ TÀI (DEMO SCRIPT 3 VAI TRÒ) - TUẦN 9

**Đề tài:** Xây dựng Website Hệ thống Tư vấn Sinh viên tích hợp AI Chatbot RAG (HCMUTE)  
**Người thực hiện:** Thân Thành Nam (`24810090`)  
**Dữ liệu chuẩn bị trước Demo:** Chạy `python manage.py seed_defense_demo` (tạo sẵn Cẩm nang học đường, Q&A mẫu, Lịch trực 1-1 và tài khoản mẫu).

---

## VAI TRÒ 1: SINH VIÊN (STUDENT PORTAL & AI CHATBOT RAG)

**Tài khoản demo:** `sinhvien_demo` / `DemoStudent123!`

| Bước | Thao tác trình diễn | Đường dẫn (URL) | Kết quả kỳ vọng trên giao diện & hệ thống |
| :---: | :--- | :--- | :--- |
| 1 | Truy cập Trang chủ, bật **Dark Mode** trên thanh header (`#theme-toggle`) | `/` | Giao diện chuyển sang nền tối `[data-theme="dark"]`, lưu trạng thái vào `localStorage`. |
| 2 | Vào **Tìm kiếm câu hỏi**, lọc theo Khoa CNTT và sắp xếp **Hữu ích nhất** | `/search/` | Hiển thị đúng câu hỏi Khoa CNTT, kèm badge điểm hữu ích và lượt xem. |
| 3 | Mở chi tiết một câu hỏi và bấm **Hữu ích (+1)** cho câu trả lời | `/question/<id>/` | Tổng điểm cập nhật realtime qua AJAX (không tải lại trang), câu trả lời điểm cao lên đầu. |
| 4 | Vào **Cẩm nang học đường** | `/news/cam-nang/` | Hiển thị các bài viết quy chế có nhãn **RAG** (đã đồng bộ vector `NewsEmbedding`). |
| 5 | Vào **Trợ lý AI Chatbot** hỏi: *"Điều kiện xét học bổng khuyến khích học tập?"* | `/chatbot/` | Chatbot RAG tìm kiếm 4 tầng, trả lời tiếng Việt và đính kèm **chip Nguồn tham khảo** (Source Citations). |
| 6 | Vào **Đặt lịch 1-1**, chọn Cố vấn Khoa CNTT và đặt ca 30 phút còn trống | `/appointments/` | Đặt lịch thành công ở trạng thái `pending`, slot đã chọn tự động khóa chống trùng lịch. |
| 7 | Vào **Thông báo**, lọc tab **Chưa đọc** và chọn đánh dấu đã đọc hàng loạt | `/notifications/` | Bộ đếm `unread_count` giảm đúng số lượng đã chọn. |

---

## VAI TRÒ 2: CỐ VẤN HỌC TẬP (ADVISOR PANEL)

**Tài khoản demo:** `covan_demo_cntt` / `DemoAdvisor123!`

| Bước | Thao tác trình diễn | Đường dẫn (URL) | Kết quả kỳ vọng trên giao diện & hệ thống |
| :---: | :--- | :--- | :--- |
| 1 | Truy cập **Khu quản trị Cố vấn** | `/admin-panel/` | Thấy Dashboard tổng hợp câu hỏi chờ xử lý của Khoa phụ trách (bị chặn nếu thử vào `/stats/`). |
| 2 | Mở câu hỏi **Ẩn danh** của sinh viên và gửi câu trả lời | `/admin-panel/questions/<id>/answer/` | Cố vấn thấy rõ `[Họ tên - MSSV] [Ẩn danh]`, sau khi trả lời trạng thái chuyển `answered` và gửi chuông thông báo cho sinh viên. |
| 3 | Vào **Quản lý lịch hẹn**, duyệt lịch hẹn `pending` sang `confirmed` | `/appointments/manage/` | Lịch hẹn chuyển `Đã xác nhận`, gửi thông báo realtime cho sinh viên. |
| 4 | Vào **Hàng đợi Kiểm duyệt**, lọc/tìm kiếm báo cáo và xử lý hàng loạt | `/admin-panel/moderation/` | Chọn nhiều báo cáo vi phạm (`ContentReport`) và bấm **Ẩn hàng loạt** / **Cảnh báo hàng loạt**. |

---

## VAI TRÒ 3: QUẢN TRỊ VIÊN (ADMIN DASHBOARD, THỐNG KÊ & VẬN HÀNH)

**Tài khoản demo:** Tài khoản `AdvisorProfile(role='admin')`

| Bước | Thao tác trình diễn | Đường dẫn (URL) | Kết quả kỳ vọng trên giao diện & hệ thống |
| :---: | :--- | :--- | :--- |
| 1 | Truy cập **Báo cáo Thống kê**, lọc theo khoảng thời gian | `/stats/` | Biểu đồ Chart.js (Cột, Tròn, Đường) hiển thị đúng số liệu từng Khoa/Ngành. |
| 2 | Nhấn nút **Xuất báo cáo CSV** | `/stats/export/csv/` | Tải về tệp `hcmute_stats_report.csv` (UTF-8 BOM) mở chuẩn tiếng Việt trên Excel với đủ 3 phần: Hỏi-Đáp, Theo Khoa, Chatbot AI. |
| 3 | Kiểm tra **Health Check** hệ thống | `/health/` | Trả về HTTP 200 JSON `{"status": "ok", "database": "connected"}`. |

---

## BẰNG CHỨNG KIỂM CHỨNG TỰ ĐỘNG & ẢNH CHỤP MÀN HÌNH 3 VAI TRÒ

- Kiểm chứng tự động: `TC-34` (`test_tc34_demo_script_three_roles_end_to_end`) trong `hssv/admin_panel/tests.py` và log tại `docs/tests/week9_test_log.txt`.
- Ảnh chụp màn hình thực tế lưu tại `docs/screenshots/`:
  + Vai trò Sinh viên: [`docs/screenshots/01_student_home.png`](../screenshots/01_student_home.png) (`/`) và [`docs/screenshots/01_student_chatbot.png`](../screenshots/01_student_chatbot.png) (`/chatbot/`).
  + Vai trò Cố vấn học tập: [`docs/screenshots/02_advisor_panel.png`](../screenshots/02_advisor_panel.png) (`/admin-panel/`).
  + Vai trò Quản trị viên: [`docs/screenshots/03_admin_stats.png`](../screenshots/03_admin_stats.png) (`/stats/`).
