# BÁO CÁO TỔNG KẾT ĐỀ TÀI TỐT NGHIỆP (FINAL REPORT)

**Tên đề tài:** Xây dựng Website Hệ thống Tư vấn Sinh viên tích hợp AI Chatbot RAG  
**Đơn vị:** Khoa Công nghệ Thông tin – Trường Đại học Công Nghệ Kỹ thuật TP. Hồ Chí Minh (HCMUTE)  
**Giảng viên hướng dẫn:** ThS. Huỳnh Xuân Phụng  
**Nhóm sinh viên thực hiện:**
1. **Phạm Hoàng Thái Tuấn** – MSSV: `24810104` (Nhóm trưởng – Backend Core, CSDL & RAG Pipeline)
2. **Thân Thành Nam** – MSSV: `24810090` (Thành viên – Frontend, Advisor/Admin Panel, Thông báo & Kiểm thử)

**Kho lưu trữ mã nguồn (Public):** `https://github.com/tuanbhbh27092005/Xay-dung-website-he-thong-tu-van-sinh-vien`

---

## CHƯƠNG 1. ĐẶT VẤN ĐỀ & MỤC TIÊU ĐỀ TÀI

### 1.1. Bối cảnh thực tế tại HCMUTE
Hoạt động tư vấn học vụ truyền thống qua email hoặc văn phòng khoa thường gặp 4 hạn chế: quá tải câu hỏi quy chế lặp đi lặp lại, thời gian chờ phản hồi kéo dài 1–3 ngày, sinh viên e ngại lộ danh tính khi hỏi vấn đề nhạy cảm (cảnh báo học vụ, nợ môn), và thiếu công cụ đặt lịch gặp Cố vấn học tập 1-1 có kiểm soát xung đột giờ.

### 1.2. Mục tiêu và Phạm vi thực hiện (`docs/srs_sdd.md`)
- **Phần thực hiện:** Cổng Hỏi-Đáp học vụ (hỗ trợ ẩn danh 3 mức hiển thị, Upvote/Downvote `AnswerVote`, đánh giá CSAT `QuestionFeedback`, tìm kiếm đa tiêu chí); Trợ lý AI Chatbot RAG 4 tầng kèm trích dẫn nguồn (`Source Citations`); Đặt lịch tư vấn 1-1 chia slot 30 phút chống trùng lịch (`appointments`); Cẩm nang học đường đồng bộ vector `NewsEmbedding` (`news`); Thông báo realtime lọc & đọc hàng loạt (`notifications`); Bảng điều khiển Quản trị, Kiểm duyệt hàng loạt (`moderation_queue`), Thống kê Chart.js & Xuất CSV UTF-8 BOM (`stats`); Dark/Light Mode & Accessibility (`WCAG AA`).
- **Phần không thực hiện:** Không tích hợp gửi Email SMTP thực tế hay tệp lịch `.ics` (thay bằng thông báo realtime nội bộ); không tích hợp thanh toán trực tuyến hay SSO nội bộ trường.

---

## CHƯƠNG 2. KIẾN TRÚC HỆ THỐNG & CÔNG NGHỆ

### 2.1. Kiến trúc phân tầng 4 lớp
1. **Presentation Layer:** Django Templates + Bootstrap 5.3 + Chart.js + CSS Variables Dark/Light Mode (`[data-theme="dark"]`, `.skip-link`, `:focus-visible`).
2. **Application & Business Logic Layer:** 8 Django apps (`accounts`, `questions`, `appointments`, `news`, `notifications`, `admin_panel`, `stats`, `chatbot`) + `tuvansinhvien/rate_limit.py`.
3. **AI & RAG Engine Layer:** Google Gemini API (`google-genai`), Vector Embedding 768 chiều (`gemini-embedding-001`), Cosine Similarity + Fallback Broadening 4 tầng (ngưỡng `0.55` / `0.40` / `0.45`), tự động đính kèm `citations`.
4. **Persistence Layer:** MySQL 8.0 (`tuvansinhvien`) với 3 composite index tối ưu (`q_status_pub_created_idx`, `q_status_views_idx`, `chatmsg_sess_role_time_idx`).

### 2.2. Chuẩn mã nguồn & Bảo mật (`docs/coding_convention.md`, `docs/tests/week9_security_audit.md`)
- Nạp toàn bộ biến nhạy cảm (`GEMINI_API_KEY`, `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DB_*`) qua `.env` / biến môi trường (`settings.py`), loại trừ `.env` trong `.gitignore`.
- Secret scanning (`git grep`) đạt **0 phát hiện**.
- Chống IDOR 3 lớp, CSRF (`CsrfViewMiddleware`), XSS auto-escaping, Rate Limiting (`20 req/60s` Chatbot, `5 req/60s` Đặt câu hỏi -> HTTP `429`).

---

## CHƯƠNG 3. KẾT QUẢ KIỂM THỬ, TẢI & NGHIỆM THU

### 3.1. Kiểm thử tự động & CI/CD (`docs/test_plan.md`, `.github/workflows/django_ci.yml`)
- Tổng số ca kiểm thử tự động: **24 test cases (`TC-11` đến `TC-34`)** chạy dưới cấu hình Production `DJANGO_DEBUG=False` đạt **24/24 PASS (OK)** (`docs/tests/week13_test_log.txt`: `48.375s`, `System check: 0 silenced`, UAT 7 trang `0.5–12.8 ms`, 0 lỗi 403/503).
- Tích hợp GitHub Actions tự động chạy MySQL 8.0 service, secret scan (`--exclude-dir=tests --exclude=tests.py --exclude='test_*.py'`), `manage.py check`, `makemigrations --check --dry-run` và `manage.py test -v 2`. Run #6 (`51640985943`, commit `ef9763c`) đạt **`completed / success` (12/12 bước xanh)**.

### 3.2. Kiểm thử tải đồng thời (`docs/tests/week9_load_test_report.md`)
- Đo thực tế bằng `hssv/scripts/load_test_week9.py` (10 luồng song song, 60 request/endpoint, tổng **180 requests** tới server Django + MySQL):
  - `/` (Trang chủ): `60/60` OK, `46.57 RPS`, `avg = 209.2 ms`, `p50 = 135.8 ms`, `p95 = 602.7 ms`.
  - `/search/` (Tìm kiếm): `60/60` OK, `72.41 RPS`, `avg = 132.8 ms`, `p50 = 122.1 ms`, `p95 = 218.5 ms`.
  - `/health/` (Health Check DB): `60/60` OK, `647.89 RPS`, `avg = 13.7 ms`, `p50 = 13.2 ms`, `p95 = 23.6 ms`.

### 3.3. UAT & Ảnh minh chứng 3 vai trò (`docs/tests/week7_uat_report.md`, `docs/screenshots/`)
- Đã kiểm chứng đầy đủ 3 vai trò (Sinh viên, Cố vấn, Admin) kèm ảnh chụp màn hình thực tế trong `docs/screenshots/`.

---

## CHƯƠNG 4. TỔNG KẾT PHÂN CÔNG & THỜI GIAN THỰC HIỆN (TUẦN 8 – TUẦN 13)

*(Đã cập nhật bổ sung 2 giờ thực hiện commit `cd9e41a` chụp ảnh 3 vai trò ở Tuần 10 của Thân Thành Nam và đối chiếu đầy đủ các tuần gần nhất)*:

| Tuần | Phạm Hoàng Thái Tuấn (`24810104`) | Số giờ (Tuấn) | Thân Thành Nam (`24810090`) | Số giờ (Nam) |
| :---: | :--- | :---: | :--- | :---: |
| Tuần 8 | Kiến trúc ERD `README.md`, `seed_defense_demo.py` (`1dcf2b4`) | 12 giờ | Dark Mode/Responsive màn hình phụ, `TC-31`/`TC-32`, UAT (`eeaec5c`) | 12 giờ |
| Tuần 9 | Load Test (`8ea43d5`), Security Audit (`72ab4f0`) | 12 giờ | Demo Script (`c79b225`), `TC-33`/`TC-34` & Full Log (`492756c`) | 12 giờ |
| Tuần 10 | GitHub Actions CI (`e9a9086`), `SRS/SDD`/`Test Plan`/`Coding Convention` (`27afb06`) | 12 giờ | Slide outline (`b154191`), Log `DEBUG=False` (`1c65024`), 3 ảnh demo (`cd9e41a` +2h) | 14 giờ |
| Tuần 11 | Biên tập `final_report.md` (`af91ffd`), tối ưu `requirements-ci.txt` (`cb0bc86`) | 12 giờ | Hoàn thiện `defense_slides.md` & luyện demo (`f3f6708`), log `week11_test_log.txt` (`13991e4`) | 12 giờ |
| Tuần 12 | Sửa secret scan CI (`54745c0`), migration `appointments/0002` (`6da2db4` - Run #5 xanh 12/12 bước) | 12 giờ | Kiểm thử với API key ổn định (`week12_test_log.txt` 24/24 OK trong `47.399s`, `6e9ba0a`) | 12 giờ |
| Tuần 13 | Đồng bộ số liệu `final_report.md` & `defense_slides.md`, kiểm tra `seed_defense_demo` (`f21a7fd`) | 12 giờ | Tổng duyệt 10 slide & demo 3 vai trò (`week13_defense_rehearsal.md`), log `week13_test_log.txt` (`48.375s`, `ef9763c` - Run #6 xanh 12/12 bước) | 12 giờ |
