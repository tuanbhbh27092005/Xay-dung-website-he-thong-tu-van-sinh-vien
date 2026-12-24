# NỘI DUNG SLIDE THUYẾT TRÌNH BẢO VỆ ĐỀ TÀI (10 SLIDE)

**Đề tài:** Xây dựng Website Hệ thống Tư vấn Sinh viên tích hợp AI Chatbot RAG  
**Nhóm thực hiện:** Phạm Hoàng Thái Tuấn (`24810104`), Thân Thành Nam (`24810090`)  
**GVHD:** ThS. Huỳnh Xuân Phụng

---

## SLIDE 1 — TRANG BÌA
- **Tiêu đề:** XÂY DỰNG WEBSITE HỆ THỐNG TƯ VẤN SINH VIÊN TÍCH HỢP AI CHATBOT RAG
- **Đơn vị:** Khoa Công nghệ Thông tin – Trường ĐH Công Nghệ Kỹ thuật TP.HCM (HCMUTE)
- **Sinh viên thực hiện:** Phạm Hoàng Thái Tuấn (`24810104`) – Thân Thành Nam (`24810090`)

## SLIDE 2 — BÀI TOÁN THỰC TẾ & MỤC TIÊU
- **Hiện trạng:** Quá tải câu hỏi phổ thông; phản hồi email 1–3 ngày; sinh viên ngại lộ danh tính khi hỏi cảnh báo học vụ/nợ môn; thiếu lịch hẹn 1-1 chống trùng giờ.
- **Giải pháp:** Kết hợp **AI Chatbot RAG 24/7** + **Cố vấn học tập 1-1** + **Hỏi đáp ẩn danh & CSAT**.

## SLIDE 3 — KIẾN TRÚC 4 LỚP & RAG PIPELINE
- **4 lớp:** Presentation (`Bootstrap 5.3`, `Chart.js`, Dark Mode) -> Business Logic (`8 Django Apps`, `rate_limit.py`) -> AI & RAG Engine (`gemini_client.py`, `rag_service.py`, `conversation.py`) -> Persistence (`MySQL 8.0`).
- **RAG Fallback Broadening 4 tầng:** `(dept, major, category)` -> `(dept, major)` -> `(dept)` -> toàn trường; ngưỡng Cosine động `0.55` / `0.40` / `0.45`; luôn đính kèm `Source Citations`.

## SLIDE 4 — CƠ SỞ DỮ LIỆU & TỐI ƯU HIỆU NĂNG
- **Sơ đồ ERD:** `CustomUser`, `Department`, `Major`, `Question`, `Answer`, `AnswerVote`, `QuestionFeedback`, `AdvisorSchedule`, `Appointment`, `News`, `Notification`, `QuestionEmbedding`, `NewsEmbedding`, `ContentReport`.
- **3 Composite Index:** `q_status_pub_created_idx`, `q_status_views_idx`, `chatmsg_sess_role_time_idx`.
- **Chống N+1:** `select_related` / `prefetch_related` (`CaptureQueriesContext` <= 15 SQL queries trang chủ).

## SLIDE 5 — BẢO MẬT & MA TRẬN PHÂN QUYỀN
- **Chống IDOR 3 lớp:** `question.can_view()`, `is_owner`/`is_advisor` trên `appointments`, `recipient=request.user` trên `notifications`.
- **An toàn ứng dụng:** `GEMINI_API_KEY` nạp qua `.env` (`0` secret leaked), CSRF, XSS auto-escape, Rate Limiting (`20 req/60s` Chatbot, `5 req/60s` Hỏi bài -> HTTP `429`).

## SLIDE 6 — DEMO 3 VAI TRÒ THỰC TẾ
- **Vai trò Sinh viên:** `docs/screenshots/01_student_home.png`, `01_student_chatbot.png` (Dark Mode, tìm kiếm đa tiêu chí, Upvote/Downvote, Chatbot Source Citations, đặt lịch 1-1, lọc thông báo).
- **Vai trò Cố vấn:** `docs/screenshots/02_advisor_panel.png` (xem tên thật câu hỏi ẩn danh, trả lời, duyệt lịch hẹn, xử lý hàng loạt `moderation_queue`).
- **Vai trò Admin:** `docs/screenshots/03_admin_stats.png` (Chart.js, xuất CSV UTF-8 BOM `/stats/export/csv/`, `/health/`).

## SLIDE 7 — KIỂM THỬ TỰ ĐỘNG & CI/CD
- **24/24 test cases PASS (`OK`)** từ `TC-11` đến `TC-34` dưới `DJANGO_DEBUG=False` (`docs/tests/week12_test_log.txt`: `47.399s`, 0 lỗi 403/503).
- **GitHub Actions CI (`.github/workflows/django_ci.yml`):** Tự động chạy MySQL 8.0, secret scan (loại trừ file/thư mục tests), `check`, `makemigrations --check`, `test` — Run #5 (`6da2db4`) đạt `completed / success` (12/12 bước xanh).

## SLIDE 8 — KẾT QUẢ KIỂM THỬ TẢI (LOAD TEST)
- **180/180 requests HTTP 200 (`Err = 0`)** với 10 luồng song song (`docs/tests/week9_load_test_report.md`):
  - `/` : `46.57 RPS` (`p95 = 602.7 ms`)
  - `/search/` : `72.41 RPS` (`p95 = 218.5 ms`)
  - `/health/` : `647.89 RPS` (`p95 = 23.6 ms`)

## SLIDE 9 — KIỂM SOÁT CÔNG CỤ AI
- AI chỉ dùng gợi ý khung; nhóm trực tiếp kiểm chứng và sửa các lỗi thực tế: `Coalesce(Sum(...), 0)`, kiểm tra `can_view` ở `vote_answer`, `get_object_or_404` & unpack tuple ở `chatbot`, chống IDOR `mark_selected_as_read`, sửa mock target `gemini_client.embed_text`.

## SLIDE 10 — KẾT LUẬN & HƯỚNG PHÁT TRIỂN
- Hệ thống hoàn chỉnh nghiệp vụ, đạt chuẩn bảo mật, hiệu năng và CI/CD.
- **Hướng phát triển:** Tích hợp đăng nhập SSO HCMUTE và triển khai Docker Compose / Cloud Production.
