# BIÊN BẢN RÀ SOÁT HỒ SƠ LMS & ĐỒNG BỘ SỐ LIỆU TRƯỚC BẢO VỆ - TUẦN 14

**Đề tài:** Xây dựng Website Hệ thống Tư vấn Sinh viên tích hợp AI Chatbot RAG (HCMUTE)  
**Người thực hiện:** Phạm Hoàng Thái Tuấn (`24810104`)  
**Ngày rà soát:** 26/12/2026

---

## 1. ĐỒNG BỘ SỐ LIỆU CUỐI TRƯỚC BẢO VỆ
- Cập nhật `docs/final_report.md` và `docs/defense_slides.md` đồng bộ về số chạy kiểm thử cuối Tuần 13 (`docs/tests/week13_test_log.txt`: **`48.375s`**, `24/24 tests OK`, `System check: 0 silenced`, UAT 7 trang `0.5–12.8 ms`).
- Cập nhật trạng thái GitHub Actions Run #6 (`51640985943`, commit `ef9763c`) đạt **`completed / success` (12/12 bước xanh)** và bổ sung đầy đủ Tuần 13 vào bảng tổng kết Tuần 8–13 trong `docs/final_report.md`.

## 2. KIỂM TRA DANH MỤC HẠNG MỤC HỒ SƠ TRÊN HỆ THỐNG LMS
- **Phạm vi thực hiện của đề tài (SRS/Phân tích nghiệp vụ):** Đã bổ sung đầy đủ 6 mục Out-of-Scope rõ ràng.
- **Đặc tả Yêu cầu & Thiết kế (SRS/SDD):** Đã trình bày dạng văn bản & cấu trúc rõ ràng từ `docs/srs_sdd.md`.
- **Kế hoạch kiểm thử, bộ test case, độ phủ & danh sách defect:** Đầy đủ 24 test cases (`TC-11`..`TC-34`), độ phủ 6/6 app nghiệp vụ & 14/14 routes, `DEF-01`..`DEF-06` đã đóng.
- **Phân tích tĩnh, Quét secret & Coding Convention:** Đối chiếu `django_ci.yml`, `week9_security_audit.md`, `docs/coding_convention.md`.
- **Cấu hình Pipeline CI/CD & Lịch sử các lần chạy:** Đầy đủ lịch sử Run #1–#6, xác minh `DJANGO_DEBUG=False` xanh 12/12 bước.
- **Báo cáo thực nghiệm người dùng (UAT):** Kịch bản tác vụ, 4 người tham gia ẩn danh (`UAT-P01`..`UAT-P04`), chỉ số SLA/Load test và 6 cải tiến.
- **Nhật ký sử dụng AI (AI Usage Log):** Đầy đủ Tuần 1–10 (dưới 20.000 ký tự) + khai báo hàng tuần đến Tuần 14.
- **Bản cam kết sản phẩm cuối & Bộ metric đánh giá:** Đầy đủ metric đo lường được.
- **Danh mục Tài liệu tham khảo:** Có phân nhóm và đánh dấu rõ `[Tài liệu ngoại ngữ - Tiếng Anh]`.
- **Báo cáo Tổng kết & Slide bảo vệ:** `docs/final_report.md`, `docs/defense_slides.md`, `docs/screenshots/`.
