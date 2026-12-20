# BIÊN BẢN RÀ SOÁT BẢO MẬT CUỐI KỲ (SECURITY AUDIT) - TUẦN 9

**Đề tài:** Xây dựng Website Hệ thống Tư vấn Sinh viên tích hợp AI Chatbot RAG (HCMUTE)  
**Người thực hiện:** Phạm Hoàng Thái Tuấn (`24810104`)  
**Ngày rà soát:** 21/12/2026

---

## 1. SECRET SCANNING (QUÉT KHÓA BÍ MẬT TRONG MÃ NGUỒN)

- **Lệnh kiểm tra thực tế trên toàn bộ tệp được Git theo dõi:**
  ```powershell
  git grep -n -E "AIzaSy|AQ\.Ab8RN|sk-[A-Za-z0-9]{20,}" -- . ":!docs/tests/"
  ```
- **Kết quả:** `EXIT:1` — **0 phát hiện (No secrets leaked in tracked source code)**.
- **Xác minh bổ sung:**
  - `hssv/.env` đã được khai báo loại trừ trong `.gitignore` (không có trong `git ls-files`).
  - `GEMINI_API_KEY` trong `hssv/tuvansinhvien/settings.py` (dòng 188) đọc hoàn toàn qua `os.environ.get('GEMINI_API_KEY', '')` kèm file mẫu `hssv/.env.example`.

---

## 2. KIỂM TRA CỜ DEBUG & CẤU HÌNH BẢO MẬT (DEBUG FLAGS & HARDENING)

| Hạng mục kiểm tra | Trạng thái hiện tại trong mã nguồn | Đánh giá |
| :--- | :--- | :---: |
| `DEBUG` (`settings.py:46`) | Đọc động từ `os.environ.get('DJANGO_DEBUG', 'True')`; khi deploy Production chỉ cần đặt `DJANGO_DEBUG=False`. | Đạt |
| `SECRET_KEY` (`settings.py:40`) | Đọc động từ `os.environ.get('DJANGO_SECRET_KEY', ...)` qua `.env`. | Đạt |
| `ALLOWED_HOSTS` (`settings.py:48`) | Đọc động danh sách host từ `DJANGO_ALLOWED_HOSTS`. | Đạt |
| CSRF & XSS | Kích hoạt `CsrfViewMiddleware`; template Django auto-escape toàn bộ đầu vào người dùng (`TC-26` xác nhận). | Đạt |
| Password Hashing | Sử dụng `PBKDF2PasswordHasher` mặc định của Django 5.1.7. | Đạt |
| Rate Limiting | `hssv/tuvansinhvien/rate_limit.py` giới hạn `20 req/60s` cho `chatbot:send_message` và `5 req/60s` cho `ask_question` (`HTTP 429`). | Đạt |

---

## 3. MA TRẬN PHÂN QUYỀN (PERMISSION MATRIX)

| Endpoint / Chức năng | Guest (Chưa đăng nhập) | Student (Sinh viên) | Advisor (Cố vấn) | Admin (Quản trị) | Cơ chế bảo vệ trong code |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `/` , `/search/`, `/news/`, `/huong-dan/`, `/lien-he/`, `/health/` | Cho phép (`200`) | Cho phép (`200`) | Cho phép (`200`) | Cho phép (`200`) | Lọc câu hỏi riêng tư qua `_filter_visible_questions` |
| `/question/<pk>/` (Câu hỏi `is_public=False`) | Chặn (`403`) | Chỉ chủ sở hữu (`200`), người khác (`403`) | Cho phép (`200`) | Cho phép (`200`) | `question.can_view(request.user)` (`questions/views.py:105`) |
| `/answer/<id>/vote/` | Chuyển hướng (`302`) | Được vote câu public; câu private người khác (`403`) | Cho phép (`200`) | Cho phép (`200`) | `@login_required`, `@require_POST`, `question.can_view` |
| `/appointments/cancel/<id>/` | Chuyển hướng (`302`) | Chỉ chủ cuộc hẹn (`200`), người khác (`403`) | Chỉ cố vấn phụ trách (`200`) | Cho phép | Kiểm tra `is_owner` & `is_advisor` chống IDOR |
| `/chatbot/`, `/chatbot/history/`, `/chatbot/api/report/<id>/` | Chuyển hướng (`302`) | Chỉ phiên của chính mình; phiên người khác (`403`) | Chỉ phiên của mình | Chỉ phiên của mình | `@login_required`, `msg.session.user_id == request.user.id` |
| `/notifications/`, `/notifications/read-selected/` | Chuyển hướng (`302`) | Chỉ thông báo của chính mình | Chỉ thông báo của mình | Chỉ thông báo của mình | `request.user.notifications.filter(...)` chống IDOR |
| `/admin-panel/`, `/admin-panel/moderation/` | Chuyển hướng (`302`) | Chặn (`302` về `home`) | Cho phép (`200`) | Cho phép (`200`) | `@login_required` + `is_advisor(request.user)` |
| `/stats/`, `/stats/export/csv/` | Chuyển hướng (`302`) | Chặn (`302` về `home`) | Chặn (`302` về `home`) | Cho phép (`200`) | `@login_required` + `is_admin(request.user)` |

---

## 4. KẾT LUẬN RÀ SOÁT

- Không tồn tại secret hoặc API key hardcode trong toàn bộ mã nguồn được theo dõi trên Git.
- Toàn bộ các điểm nhạy cảm về IDOR, CSRF, XSS, Rate Limiting và phân quyền 4 vai trò đều đã được kiểm chứng bằng unit/integration test tự động (`TC-08`, `TC-13`, `TC-16`, `TC-21`, `TC-22`, `TC-24`, `TC-25`, `TC-26`).
