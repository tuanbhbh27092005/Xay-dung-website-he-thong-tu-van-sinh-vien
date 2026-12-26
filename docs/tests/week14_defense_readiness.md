# BIÊN BẢN TỔNG DUYỆT THỜI GIAN THUYẾT TRÌNH & KIỂM TRA MÔI TRƯỜNG TRÌNH DIỄN - TUẦN 14

**Đề tài:** Xây dựng Website Hệ thống Tư vấn Sinh viên tích hợp AI Chatbot RAG (HCMUTE)  
**Người thực hiện:** Thân Thành Nam (`24810090`)  
**Ngày tổng duyệt:** 26/12/2026

---

## 1. PHÂN BỔ THỜI GIAN THUYẾT TRÌNH & DEMO HỘI ĐỒNG (15 PHÚT)
1. **Phần 1 — Giới thiệu & Bài toán thực tế (Slide 1–2 | `2 phút`):** Nêu bối cảnh quá tải tư vấn học vụ tại HCMUTE, mục tiêu kết hợp AI Chatbot RAG + Cố vấn 1-1 + Hỏi đáp ẩn danh.
2. **Phần 2 — Kiến trúc, CSDL & Bảo mật (Slide 3–5 | `3 phút`):** Trình bày kiến trúc 4 lớp, cơ chế RAG Fallback Broadening 4 tầng (ngưỡng `0.55`/`0.40`/`0.45`), 3 composite index, chống IDOR 3 lớp & Rate Limiting.
3. **Phần 3 — Demo trực tiếp 3 vai trò (Slide 6 | `6 phút`):**
   - *Sinh viên (`sinhvien_demo` — `2.5 phút`):* Dark Mode -> Lọc câu hỏi -> Upvote AJAX -> Hỏi AI Chatbot RAG (hiển thị Source Citations) -> Đặt lịch 1-1 -> Lọc thông báo chưa đọc.
   - *Cố vấn (`covan_demo_cntt` — `2 phút`):* Xem tên thật câu hỏi ẩn danh -> Trả lời -> Duyệt lịch hẹn -> Xử lý hàng loạt `moderation_queue`.
   - *Admin (`role='admin'` — `1.5 phút`):* Chart.js `/stats/` -> Xuất CSV UTF-8 BOM -> `/health/`.
4. **Phần 4 — Kiểm thử, Load Test, Kiểm soát AI & Kết luận (Slide 7–10 | `4 phút`):** Báo cáo 24/24 tests OK, GitHub Actions xanh 12/12 bước, tải 180/180 requests (`Err=0`), các lỗi AI đã tự sửa và hướng phát triển.

## 2. KIỂM TRA MÔI TRƯỜNG TRÌNH DIỄN ỔN ĐỊNH
- **Dữ liệu mẫu (`seed_defense_demo`):** Đã kiểm chứng idempotent (`+0 cam nang, +0 Q&A, +0 lich truc co van`), sẵn sàng tài khoản demo 3 vai trò.
- **API Key & Biến môi trường (`hssv/.env`):** `GEMINI_API_KEY` hoạt động ổn định, không phát sinh lỗi `403` hay `503`.
- **Kiểm tra hệ thống & Test Suite (`DJANGO_DEBUG=False`):** Lưu kết quả chạy đối chiếu Tuần 14 tại `docs/tests/week14_test_log.txt`.
