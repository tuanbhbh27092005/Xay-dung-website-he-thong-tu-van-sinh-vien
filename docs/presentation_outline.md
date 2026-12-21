# DÀN Ý SLIDE BẢO VỆ & SỐ LIỆU TRẢ LỜI HỘI ĐỒNG - TUẦN 10

**Đề tài:** Xây dựng Website Hệ thống Tư vấn Sinh viên tích hợp AI Chatbot RAG (HCMUTE)  
**Nhóm thực hiện:** Phạm Hoàng Thái Tuấn (`24810104`), Thân Thành Nam (`24810090`)

---

## 1. CẤU TRÚC SLIDE THUYẾT TRÌNH (10 SLIDE)

1. **Slide 1 — Trang bìa:** Tên đề tài, Đơn vị (Khoa CNTT - HCMUTE), GVHD (Thầy Huỳnh Xuân Phụng), Sinh viên thực hiện.
2. **Slide 2 — Bài toán thực tế & Mục tiêu:** 4 điểm nghẽn tư vấn truyền thống tại HCMUTE; giải pháp kết hợp Chatbot AI RAG 24/7 + Cố vấn 1-1.
3. **Slide 3 — Kiến trúc 4 lớp & RAG Pipeline:** Sơ đồ Layered Architecture (`docs/srs_sdd.md`) và quy trình Cosine Similarity + Fallback Broadening 4 tầng (ngưỡng `0.55` / `0.40`).
4. **Slide 4 — Thiết kế CSDL & Tối ưu hiệu năng:** Sơ đồ ERD (`README.md`), 3 composite index (`q_status_pub_created_idx`, `q_status_views_idx`, `chatmsg_sess_role_time_idx`), `select_related` chống N+1 (`CaptureQueriesContext` <= 15 queries).
5. **Slide 5 — An toàn thông tin & Phân quyền:** Ma trận 4 vai trò (`docs/tests/week9_security_audit.md`), chặn IDOR 3 lớp, CSRF/XSS, Rate Limiting (`20 req/60s` Chatbot, `5 req/60s` Hỏi bài), bảo mật `.env` (`0` secret leaked).
6. **Slide 6 — Trình diễn Demo 3 vai trò:** Minh họa theo kịch bản `docs/tests/week9_demo_script.md` và ảnh chụp thực tế tại `docs/screenshots/`.
7. **Slide 7 — Kiểm thử tự động & CI/CD:** 24/24 test cases (`TC-11` -> `TC-34`) chạy thành công dưới `DJANGO_DEBUG=False`, tích hợp GitHub Actions (`.github/workflows/django_ci.yml`).
8. **Slide 8 — Kết quả Kiểm thử tải (Load Test):** Số liệu đo thực tế 180 request (`10` luồng đồng thời) trên Django + MySQL.
9. **Slide 9 — Kiểm soát công cụ AI:** Quy trình AI gợi ý -> Sinh viên kiểm chứng, phát hiện lỗi (`Coalesce`, `can_view`, `get_object_or_404`, mock target) -> Hoàn thiện.
10. **Slide 10 — Kết luận & Hướng phát triển:** Tổng kết kết quả đạt được, mở rộng SSO trường & triển khai container.

---

## 2. SỐ LIỆU CHUẨN BỊ TRẢ LỜI CÂU HỎI HỘI ĐỒNG

- **Kiểm thử tự động (Automated Test Suite):** `24/24 tests PASS (OK)` (`TC-11` đến `TC-34`), chạy dưới cấu hình Production `DJANGO_DEBUG=False` (`docs/tests/week10_test_log.txt`).
- **Kiểm thử tải đồng thời (`docs/tests/week9_load_test_report.md`):**
  - Tổng tải: **180 requests** (`60 requests/endpoint`, `10` luồng song song), thành công **180/180 (`0%` lỗi)**.
  - `/` (Trang chủ): **46.57 RPS**, `avg = 209.2 ms`, `p50 = 135.8 ms`, `p95 = 602.7 ms`.
  - `/search/` (Tìm kiếm đa tiêu chí): **72.41 RPS**, `avg = 132.8 ms`, `p50 = 122.1 ms`, `p95 = 218.5 ms`.
  - `/health/` (Health Check MySQL): **647.89 RPS**, `avg = 13.7 ms`, `p50 = 13.2 ms`, `p95 = 23.6 ms`.
- **Ảnh chụp minh chứng Demo 3 vai trò trong repo (`docs/screenshots/`):**
  - `01_student_home.png`: Trang chủ Cổng Tư vấn Sinh viên HCMUTE (`/`).
  - `01_student_chatbot.png`: Vai trò Sinh viên — Giao diện Trợ lý AI Chatbot RAG (`/chatbot/`).
  - `02_advisor_panel.png`: Vai trò Cố vấn học tập — Khu quản trị Cố vấn (`/admin-panel/`).
  - `03_admin_stats.png`: Vai trò Quản trị viên — Bảng điều khiển Thống kê & Xuất CSV (`/stats/`).
