# ĐẶC TẢ YÊU CẦU (SRS) & THIẾT KẾ HỆ THỐNG (SDD)

**Đề tài:** Xây dựng Website Hệ thống Tư vấn Sinh viên tích hợp AI Chatbot RAG (HCMUTE)  
**Nhóm thực hiện:** Phạm Hoàng Thái Tuấn (`24810104`), Thân Thành Nam (`24810090`)  
**Repository:** `https://github.com/tuanbhbh27092005/Xay-dung-website-he-thong-tu-van-sinh-vien`

---

## PHẦN A — ĐẶC TẢ YÊU CẦU PHẦN MỀM (SRS)

### 1. Phạm vi thực hiện và phần không thực hiện
- **Phần thực hiện trong phạm vi đề tài:**
  - Cổng hỏi đáp học vụ công khai & ẩn danh (`questions`), bình chọn tính hữu ích (`AnswerVote`), đánh giá CSAT (`QuestionFeedback`), tìm kiếm đa tiêu chí.
  - Trợ lý AI Chatbot RAG (`chatbot`) dùng Gemini API + Cosine Similarity 768 chiều, cơ chế Fallback Broadening 4 tầng, trích dẫn nguồn (`Source Citations`), lịch sử hội thoại & báo cáo vi phạm (`ContentReport`).
  - Đặt lịch tư vấn 1-1 (`appointments`) chia slot 30 phút chống trùng lịch 2 chiều.
  - Cẩm nang học đường & Tin tức (`news`) tự động đồng bộ vector `NewsEmbedding`.
  - Thông báo realtime (`notifications`) lọc chưa đọc & đọc hàng loạt.
  - Bảng điều khiển Quản trị & Thống kê Chart.js + xuất CSV UTF-8 BOM (`admin_panel`, `stats`).
- **Phần không thực hiện (ngoài phạm vi):**
  - Không tích hợp gửi Email SMTP thực tế hay tệp lịch `.ics` (thay bằng hệ thống thông báo realtime nội bộ).
  - Không tích hợp thanh toán trực tuyến hay đăng nhập SSO nội bộ trường (sử dụng tài khoản `CustomUser` với PBKDF2).

### 2. Yêu cầu chức năng (Functional Requirements)
| Mã | Tên chức năng | Mô tả ngắn | Module |
| :--- | :--- | :--- | :--- |
| FR-01 | Phân quyền 4 vai trò (RBAC) | Guest, Student, Advisor, Admin | `accounts`, `admin_panel` |
| FR-02 | Hỏi-Đáp, Ẩn danh, Vote & CSAT | Đặt câu hỏi ẩn danh, Upvote/Downvote, đánh giá 1-5★ | `questions` |
| FR-03 | AI Chatbot RAG 4 tầng | Tìm kiếm vector + Fallback Broadening + Source Citations | `chatbot` |
| FR-04 | Đặt lịch tư vấn 1-1 | Cấu hình ca 30p, chống trùng lịch, chặn IDOR | `appointments` |
| FR-05 | Cẩm nang & Tin tức RAG | Phân loại `handbook`, auto-index `NewsEmbedding` | `news` |
| FR-06 | Thông báo realtime | Chuông thông báo, lọc chưa đọc, đánh dấu hàng loạt | `notifications` |
| FR-07 | Thống kê & Xuất CSV | Chart.js, bộ lọc thời gian, xuất CSV `utf-8-sig` | `stats` |

### 3. Yêu cầu phi chức năng (Non-Functional Requirements)
- **Hiệu năng:** Thời gian phản hồi các trang trọng tâm `< 1500 ms` (thực đo `TC-30`: `0.5 - 43.2 ms`; tải 10 luồng song song `p95 <= 602.7 ms`).
- **Bảo mật:** Mã hóa mật khẩu PBKDF2, chống CSRF/XSS/IDOR 3 lớp, Rate Limiting (`20 req/60s` Chatbot, `5 req/60s` Đặt câu hỏi), cấu hình bí mật qua `.env`.
- **Trải nghiệm & Tiếp cận:** Responsive Mobile, Dark/Light Mode (`[data-theme="dark"]`), chuẩn WCAG AA (`skip-link`, `:focus-visible`, `aria-label`).

---

## PHẦN B — THIẾT KẾ HỆ THỐNG (SDD)

### 1. Kiến trúc phân tầng 4 lớp (Layered Architecture)
1. **Presentation Layer:** Django Templates + Bootstrap 5.3 + Chart.js + CSS Variables Dark/Light Mode (`hssv/templates/`, `hssv/static/css/site.css`).
2. **Application & Business Logic Layer:** Các Django apps độc lập (`accounts`, `questions`, `appointments`, `news`, `notifications`, `admin_panel`, `stats`) + `rate_limit.py`.
3. **AI & RAG Engine Layer (`chatbot/services/`):**
   - `embedding_service.py`: Sinh vector 768 chiều qua `gemini_client.embed_text`.
   - `rag_service.py`: Cosine Similarity + Fallback Broadening 4 tầng (ngưỡng `0.55` / `0.40`).
   - `conversation.py`: Ghép ngữ cảnh RAG + lịch sử hội thoại 8 lượt + đính kèm metadata `citations`.
4. **Persistence Layer:** MySQL 8.0 (`tuvansinhvien`) với các composite index (`q_status_pub_created_idx`, `q_status_views_idx`, `chatmsg_sess_role_time_idx`).
