# QUY CHUẨN MÃ NGUỒN (CODING CONVENTION)

**Đề tài:** Xây dựng Website Hệ thống Tư vấn Sinh viên tích hợp AI Chatbot RAG

---

## 1. QUY CHUẨN PYTHON / DJANGO
- Tuân thủ chuẩn **PEP 8** (thụt lề 4 khoảng trắng, đặt tên `snake_case` cho hàm/biến, `PascalCase` cho Model/Class, `UPPER_CASE` cho hằng số).
- Mọi view thay đổi dữ liệu hoặc nhạy cảm phải khai báo tường minh decorator `@login_required`, `@require_POST`, `@csrf_protect`.
- Kiểm soát quyền sở hữu (anti-IDOR) trực tiếp ở tầng View/Model (`question.can_view(user)`, `recipient=request.user`, `is_admin(user)`).
- Tránh N+1 query bằng `select_related(...)` và `prefetch_related(...)`; luôn dùng `Coalesce(Sum(...), 0)` khi tổng hợp giá trị có thể `NULL`.
- Mọi khóa bí mật (`GEMINI_API_KEY`, `DJANGO_SECRET_KEY`, mật khẩu DB) **bắt buộc** đọc từ `os.environ` / `.env`, tuyệt đối không hardcode vào mã nguồn.

## 2. QUY CHUẨN HTML / CSS / JAVASCRIPT
- Tách biến màu giao diện vào `:root` và `[data-theme="dark"]` trong `hssv/static/css/site.css`.
- Bảo đảm khả năng tiếp cận (WCAG AA): có `.skip-link`, `role="main"`, `aria-label`, `aria-pressed`, `:focus-visible`.
- Không sử dụng `|safe` cho dữ liệu thô do sinh viên nhập; sử dụng auto-escaping mặc định của Django Template.

## 3. QUY TRÌNH GIT & KIỂM THỬ
- Mỗi thành viên cấu hình `user.name` và `user.email` riêng biệt khi commit.
- Mỗi hạng mục công việc đóng gói thành một commit rõ ràng theo cấu trúc: `Bao cao Tuan X: <Họ tên> <mô tả ngắn>`.
- Mọi thay đổi trước khi nộp báo cáo phải chạy qua `python manage.py check` và `python manage.py test -v 2` và lưu log vào `docs/tests/`.
