# BIÊN BẢN TỔNG DUYỆT SLIDE, DỮ LIỆU DEMO & KỊCH BẢN 3 VAI TRÒ - TUẦN 13

**Đề tài:** Xây dựng Website Hệ thống Tư vấn Sinh viên tích hợp AI Chatbot RAG (HCMUTE)  
**Nhóm thực hiện:** Phạm Hoàng Thái Tuấn (`24810104`), Thân Thành Nam (`24810090`)

---

## 1. ĐỐI CHIẾU ĐỒNG BỘ SỐ LIỆU HỒ SƠ (`final_report.md`, `defense_slides.md`)
- Đã đối chiếu toàn bộ số liệu trong `docs/final_report.md` và `docs/defense_slides.md` khớp 100% với trạng thái mới nhất:
  - Test suite: `24/24` tests (`TC-11`..`TC-34`) đạt `OK` dưới `DJANGO_DEBUG=False`.
  - Load test (`week9_load_test_report.md`): `180/180` requests OK (`Err=0`), `/` `46.57 RPS` (`p95 = 602.7 ms`), `/search/` `72.41 RPS` (`p95 = 218.5 ms`), `/health/` `647.89 RPS` (`p95 = 23.6 ms`).
  - GitHub Actions CI: Run #5 (`6da2db4`) đạt `completed / success` (**12/12 bước xanh**).

## 2. KIỂM CHỨNG DỮ LIỆU DEMO `seed_defense_demo`
- Lệnh thực thi: `python manage.py seed_defense_demo`
- Kết quả xác minh tính idempotent: `Hoan tat seed_defense_demo: +0 cam nang, +0 Q&A, +0 lich truc co van.`
- Kiểm tra hệ thống (`DJANGO_DEBUG=False`): `System check identified no issues (0 silenced).` và `makemigrations --check --dry-run` trả về `No changes detected`.

## 3. TỔNG DUYỆT 10 SLIDE & KỊCH BẢN DEMO 3 VAI TRÒ
- **10 Slide (`docs/defense_slides.md`):** Đủ cấu trúc từ Trang bìa, Bài toán thực tế, Kiến trúc 4 lớp & RAG, CSDL & Composite Index, Bảo mật & RBAC, Demo 3 vai trò (`docs/screenshots/`), Kiểm thử & CI/CD, Load Test, Kiểm soát AI đến Kết luận.
- **Kịch bản Demo 3 vai trò (`docs/tests/week9_demo_script.md`):** Đã tổng duyệt luồng Sinh viên (`sinhvien_demo`), Cố vấn (`covan_demo_cntt`) và Quản trị viên (`role='admin'`) khớp các bước thực tế.
