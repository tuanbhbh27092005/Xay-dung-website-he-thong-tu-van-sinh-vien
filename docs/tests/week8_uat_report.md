# BIÊN BẢN KIỂM THỬ HỒI QUY (REGRESSION) & UAT - TUẦN 8

**Đề tài:** Xây dựng Website Hệ thống Tư vấn Sinh viên tích hợp AI Chatbot RAG (HCMUTE)  
**Nhóm thực hiện:** Phạm Hoàng Thái Tuấn (`24810104`), Thân Thành Nam (`24810090`)  
**Phạm vi kiểm thử:** Toàn bộ 22 ca kiểm thử tự động (`TC-11` đến `TC-32`) + kiểm tra Dark Mode & Responsive các màn hình phụ + dữ liệu mẫu `seed_defense_demo`  
**Log đối chứng trong repo:** `docs/tests/week8_test_log.txt` (`Ran 22 tests in 53.120s - OK`)

---

## 1. BẢNG ĐO THỜI GIAN PHẢN HỒI CÁC TRANG TRỌNG TÂM (TUẦN 8)

Số liệu đo thực tế từ lần chạy hồi quy `week8_test_log.txt`:

| STT | Tên trang / Endpoint | URL | HTTP Status | Thời gian phản hồi | Ngưỡng SLA | Kết quả |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: |
| 1 | Trang chủ | `/` | 200 | `10.3 ms` | < 1500 ms | Đạt |
| 2 | Tìm kiếm câu hỏi đa tiêu chí | `/search/` | 200 | `11.7 ms` | < 1500 ms | Đạt |
| 3 | Cẩm nang học đường (RAG) | `/news/cam-nang/` | 200 | `6.9 ms` | < 1500 ms | Đạt |
| 4 | Trợ lý AI Chatbot | `/chatbot/` | 200 | `8.7 ms` | < 1500 ms | Đạt |
| 5 | Hướng dẫn sử dụng | `/huong-dan/` | 200 | `4.3 ms` | < 1500 ms | Đạt |
| 6 | Liên hệ | `/lien-he/` | 200 | `5.1 ms` | < 1500 ms | Đạt |
| 7 | Production Health Check | `/health/` | 200 | `0.5 ms` | < 1500 ms | Đạt |

---

## 2. KẾT QUẢ RÀ SOÁT MÀN HÌNH PHỤ, DARK MODE & DỮ LIỆU DEMO

| Hạng mục kiểm thử | Kết quả thực tế | Trạng thái |
| :--- | :--- | :---: |
| `seed_defense_demo` (`TC-31`) | Chạy lần 1 tạo đủ 2 bài Cẩm nang học đường, 2 Q&A mẫu và 2 lịch trực Cố vấn 1-1; chạy lần 2 không nhân bản dữ liệu. | Đạt |
| Dark Mode & Responsive màn hình phụ (`TC-32`) | Bổ sung override CSS cho `.mod-card`, `.session-card`, `.q-card`, `.news-card`, `.stat`, `.article-content`, `.btn-light` và quy tắc `@media (max-width: 576px)`. | Đạt |
| Truy cập toàn bộ routes Guest / Student / Advisor (`TC-32`) | Toàn bộ 14 route chính và phụ trả về HTTP 200 đúng phân quyền, không lỗi template hay 500. | Đạt |
| Tài liệu kiến trúc & ERD (`README.md`) | Cập nhật chuẩn phiên bản Django 5.1.7, sơ đồ ERD Mermaid (`erDiagram`), cấu trúc thư mục và hướng dẫn `.env`. | Đạt |

---

## 3. KẾT LUẬN

- **Tổng số test tự động toàn hệ thống:** `22/22` tests đạt `OK` trong `53.120s` với API key thực tế của nhóm.
- **Đánh giá sẵn sàng:** Toàn bộ tính năng, bảo mật, tài liệu và dữ liệu demo đã sẵn sàng cho giai đoạn hoàn thiện báo cáo tổng kết và bảo vệ đề tài.
