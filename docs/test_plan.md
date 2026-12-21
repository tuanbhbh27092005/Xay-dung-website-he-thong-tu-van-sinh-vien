# KẾ HOẠCH KIỂM THỬ HỆ THỐNG (TEST PLAN)

**Đề tài:** Xây dựng Website Hệ thống Tư vấn Sinh viên tích hợp AI Chatbot RAG  
**Công cụ kiểm thử:** `django.test.TestCase`, `CaptureQueriesContext`, `Client(enforce_csrf_checks=True)`, `unittest.mock`, `load_test_week9.py`

---

## 1. MỤC TIÊU & PHẠM VI KIỂM THỬ
- Xác minh đúng đắn các chức năng cốt lõi từ Tuần 3 đến Tuần 10 (`TC-11` đến `TC-34`).
- Đảm bảo không phát sinh lỗ hổng bảo mật (IDOR, CSRF, XSS, Secret Leak) và không suy giảm hiệu năng (N+1 query, Rate Limit, Load Test).
- Kiểm chứng khả năng vận hành ở cấu hình Production (`DJANGO_DEBUG=False`).

## 2. DANH MỤC CA KIỂM THỬ TỰ ĐỘNG (24 TEST CASES)

| Nhóm kiểm thử | Tệp mã nguồn | Mã Test Case | Nội dung kiểm chứng |
| :--- | :--- | :--- | :--- |
| Thống kê, Moderation, Export & Production | `hssv/stats/tests.py` | `TC-11` .. `TC-14`, `TC-27`, `TC-28` | Bộ lọc thời gian, aggregate ORM, chặn non-admin, lọc từ thô tục, xuất CSV UTF-8 BOM, `/health/` & `LOGGING`. |
| Hỏi đáp, Vote, Tìm kiếm, UAT | `hssv/questions/tests.py` | `TC-15` .. `TC-17`, `TC-29`, `TC-30` | Upvote/Downvote & toggle, chặn vote câu riêng tư (403), lọc đa tiêu chí, trang `/huong-dan/` & `/lien-he/`, SLA `< 1500ms`. |
| Cẩm nang RAG & Dark Mode/A11y | `hssv/news/tests.py` | `TC-18`, `TC-19` | Auto-index `NewsEmbedding` cho `handbook`, nút `#theme-toggle`, `.skip-link`, `#main-content`. |
| Chatbot AI & ContentReport | `hssv/chatbot/tests.py` | `TC-20`, `TC-21` | Đính kèm `citations` RAG, lọc lịch sử chat, API `report_message` & chặn 403. |
| Thông báo & Integration Test | `hssv/notifications/tests.py` | `TC-22`, `TC-23` | Lọc `?status=unread`, đánh dấu hàng loạt chống IDOR, luồng toàn trình Ẩn danh -> Trả lời -> Thông báo -> 5★. |
| Hiệu năng, Bảo mật, Seed & Demo | `hssv/admin_panel/tests.py` | `TC-24` .. `TC-26`, `TC-31` .. `TC-34` | `CaptureQueriesContext`, Rate Limit 429, Moderation hàng loạt, CSRF/XSS/IDOR, `seed_defense_demo`, Regression 14 routes, Ma trận phân quyền, Demo 3 vai trò. |

## 3. TIÊU CHÍ CHẤP NHẬN (ACCEPTANCE CRITERIA)
1. `python manage.py test -v 2` với `DJANGO_DEBUG=False` đạt **100% PASS (0 fail, 0 error)**.
2. Thời gian phản hồi mọi trang trọng tâm `< 1500 ms`; tải 10 luồng song song `0%` lỗi.
3. `git grep` không phát hiện secret hardcode trong mã nguồn.
