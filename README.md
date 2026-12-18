# HỆ THỐNG WEBSITE TƯ VẤN SINH VIÊN (STUDENT ADVISING & SUPPORT SYSTEM)

> **Đề tài:** Xây dựng website hệ thống tư vấn sinh viên tích hợp AI Chatbot RAG (Retrieval-Augmented Generation)  
> **Nhóm thực hiện:**  
> 1. **Phạm Hoàng Thái Tuấn** - MSSV: `24810104` (Nhóm trưởng - Phụ trách Backend core, CSDL & RAG Pipeline)  
> 2. **Thân Thành Nam** - MSSV: `24810090` (Thành viên - Phụ trách Frontend, Giao diện Advisor/Admin & Hệ thống thông báo)  

---

## 📌 1. Giới thiệu tổng quan (Overview)

Hệ thống Website Tư vấn Sinh viên là nền tảng trực tuyến toàn diện hỗ trợ giải đáp thắc mắc, quản lý câu hỏi học vụ - đời sống, tin tức và tư vấn tự động cho sinh viên. Hệ thống kết hợp giữa **tư vấn viên/cố vấn học tập thực tế** và **trợ lý AI thông minh tích hợp công nghệ RAG (Retrieval-Augmented Generation)** nhằm phản hồi sinh viên 24/7 với độ chính xác cao dựa trên dữ liệu quy chế và tin tức nhà trường.

### Các phân hệ chính:
- **Cổng thông tin sinh viên (Student Portal):** Đặt câu hỏi (hỗ trợ ẩn danh), tra cứu hỏi đáp, đánh giá độ hài lòng (CSAT), xem tin tức học vụ, tra cứu thông tin khoa/ngành.
- **Trợ lý AI Chatbot (AI Advisor):** Trả lời tự động dựa trên semantic search và pipeline RAG (Gemini API + Vector Embeddings), tự động lọc theo Khoa/Ngành/Danh mục.
- **Phân hệ Cố vấn học tập (Advisor Workspace):** Tiếp nhận câu hỏi thuộc khoa/ngành phụ trách, trả lời câu hỏi, kiểm duyệt nội dung.
- **Đặt lịch tư vấn trực tiếp 1-1 (Advisor Appointment Booking):** Sinh viên chủ động xem lịch tiếp của Cố vấn học tập/Trưởng khoa, chọn ngày, ca giờ trống và hình thức (Trực tiếp tại văn phòng khoa hoặc Trực tuyến).
- **Cổng quản trị (Admin Dashboard & Management):** Quản lý người dùng, phân quyền cố vấn, quản lý danh mục/khoa/ngành, kiểm duyệt tin tức và báo cáo thống kê tương tác.

---

## 🏛️ 2. Kiến trúc hệ thống (System Architecture)

Hệ thống được thiết kế theo mô hình **Layered Architecture (Kiến trúc phân tầng)** kết hợp kiến trúc **RAG Pipeline**:

```mermaid
flowchart TD
    subgraph ClientLayer ["1. Client / Presentation Layer"]
        A1["Sinh viên (Web UI / Mobile Responsive)"]
        A2["Cố vấn học tập (Advisor Panel)"]
        A3["Quản trị viên (Admin Dashboard)"]
    end

    subgraph AppLayer ["2. Application & Business Logic Layer (Django Core)"]
        B1["Authentication & RBAC (accounts)"]
        B2["Q&A & CSAT Feedback (questions)"]
        B3["1-1 Appointment Booking (appointments)"]
        B4["News & Knowledge Management (news)"]
        B5["Notification System (notifications)"]
        B6["Analytics & Metrics (stats)"]
    end

    subgraph AIEngine ["3. AI & RAG Engine (chatbot)"]
        C1["Query Processor & Metadata Filter"]
        C2["Embedding Model (Google Gemini Embeddings)"]
        C3["Vector Similarity Search (Cosine / Faiss)"]
        C4["Context Augmentation & LLM Generation (Gemini LLM)"]
    end

    subgraph DataLayer ["4. Persistence & Data Layer"]
        D1[("Relational Database - MySQL")]
        D2[("Vector Embeddings Storage")]
        D3["Media / Static Storage"]
    end

    ClientLayer --> AppLayer
    AppLayer --> DataLayer
    AppLayer <--> AIEngine
    AIEngine <--> D1
    AIEngine <--> D2
```

### Kiến trúc chi tiết luồng RAG Chatbot:
1. **Query & Filtering:** Tiếp nhận câu hỏi từ sinh viên kèm ngữ cảnh Khoa (`dept_id`), Ngành (`major_id`), Danh mục (`category_id`).
2. **Embedding:** Chuyển đổi câu hỏi thành vector embedding qua Google Gemini API.
3. **Retrieval with Fallback:** Truy vấn độ tương đồng Cosine Similarity trên kho dữ liệu `QuestionEmbedding` & `NewsEmbedding`. Cơ chế Fallback tự động nới lỏng bộ lọc nếu không đủ kết quả chặt chẽ.
4. **Augmentation & Generation:** Ghép ngữ cảnh trích xuất vào Prompt và yêu cầu Gemini LLM sinh câu trả lời chuẩn xác, dẫn nguồn minh bạch.

---

## 💻 3. Công nghệ sử dụng (Technology Stack)

| Thành phần | Công nghệ / Thư viện | Vai trò |
| :--- | :--- | :--- |
| **Backend Framework** | **Django 5.1.7 (Python 3.13)** | Xử lý nghiệp vụ chính, ORM, bảo mật, phân quyền, API views, Rate Limiting |
| **Database** | **MySQL 8.0** | Cơ sở dữ liệu quan hệ lưu trữ người dùng, câu hỏi, câu trả lời, lịch hẹn, tin tức, vector embeddings |
| **AI / LLM Integration** | **Google Gemini API (`google-genai`)** | Mô hình ngôn ngữ lớn (LLM) trả lời tự động kèm Source Citations và sinh Embeddings 768 chiều |
| **RAG & Search** | **Cosine Similarity + Fallback Broadening** | Tìm kiếm ngữ nghĩa 4 tầng trên `QuestionEmbedding` & `NewsEmbedding` |
| **Frontend** | **HTML5, CSS3, JavaScript, Bootstrap 5.3** | Giao diện chuẩn Responsive, hỗ trợ Dark/Light Mode & Accessibility (WCAG AA) |
| **UI Components** | **Django Widget Tweaks, Select2** | Tối ưu hóa form nhập liệu và bộ chọn động |
| **Web Scraping & Data** | **BeautifulSoup4, Selenium, Scrapy** | Thu thập dữ liệu quy chế học vụ, tin tức hỗ trợ xây dựng dataset |
| **Tools & Analytics** | **Pandas, Matplotlib, Seaborn** | Thống kê số liệu, phân tích tần suất câu hỏi và độ hài lòng sinh viên |

---

## 📂 4. Cấu trúc thư mục dự án (Project Directory Structure)

```text
├── docs/
│   └── tests/             # Log chạy kiểm thử tự động và biên bản UAT theo từng tuần
├── hssv/
│   ├── accounts/          # Quản lý tài khoản, phân quyền (Admin, Advisor, Student)
│   ├── admin_panel/       # Giao diện quản trị, điều phối câu hỏi, kiểm duyệt ContentReport
│   ├── appointments/      # Đặt lịch tư vấn 1-1, chia slot 30 phút chống trùng lịch
│   ├── chatbot/           # Module AI RAG, vector search, Source Citations, kiểm duyệt
│   │   ├── services/      # Logic RAG pipeline (rag_service.py), conversation, gemini client
│   │   └── models.py      # ChatSession, ChatMessage, QuestionEmbedding, NewsEmbedding
│   ├── news/              # Tin tức & Cẩm nang học đường (đồng bộ RAG)
│   ├── notifications/     # Hệ thống thông báo thời gian thực, lọc & đọc hàng loạt
│   ├── questions/         # Hỏi đáp, ẩn danh, đánh giá CSAT, bình chọn AnswerVote
│   ├── stats/             # Dashboard Chart.js & xuất báo cáo CSV UTF-8 BOM
│   ├── templates/         # Giao diện HTML (Django Templates)
│   ├── static/            # Static files (CSS Dark/Light Mode, JS, Images)
│   ├── tuvansinhvien/     # Cấu hình dự án (settings.py đọc .env, urls.py /health/, rate_limit.py)
│   ├── .env.example       # Mẫu biến môi trường (GEMINI_API_KEY, DB, SECRET_KEY)
│   ├── requirements.txt   # Danh sách thư viện phụ thuộc
│   └── manage.py          # Django CLI
├── .gitignore             # Loại trừ .env, logs/, __pycache__, *.docx
└── README.md              # Tài liệu kiến trúc, ERD & hướng dẫn cài đặt
```

---

## 🗄️ 4.1. Sơ đồ Thực thể Kết hợp (ERD - Mermaid)

```mermaid
erDiagram
    CustomUser ||--o| AdvisorProfile : "has_profile"
    Department ||--o{ Major : "contains"
    Department ||--o{ AdvisorProfile : "manages"
    CustomUser ||--o{ Question : "asks"
    Major ||--o{ Question : "categorizes"
    QuestionCategory ||--o{ Question : "classifies"
    Question ||--o{ Answer : "receives"
    Answer ||--o{ AnswerVote : "voted_by"
    Question ||--o| QuestionFeedback : "rated_with"
    Question ||--o| QuestionEmbedding : "indexed_as"
    AdvisorProfile ||--o{ AdvisorSchedule : "defines"
    AdvisorProfile ||--o{ Appointment : "assigned_to"
    CustomUser ||--o{ Appointment : "books"
    News ||--o| NewsEmbedding : "indexed_as"
    News ||--o{ Comment : "has"
    ChatSession ||--o{ ChatMessage : "contains"
    CustomUser ||--o{ Notification : "receives"
```

---

## 🚀 5. Hướng dẫn cài đặt và chạy thử nghiệm (Setup & Installation)

### 1. Chuẩn bị môi trường
- Python >= 3.10
- MySQL Server >= 8.0

### 2. Cài đặt các gói phụ thuộc
```bash
python -m venv venv
venv\Scripts\activate   # Trên Windows
pip install -r hssv/requirements.txt
```

### 3. Cấu hình biến môi trường (`.env`)
Sao chép tệp mẫu `hssv/.env.example` thành `hssv/.env` (tệp `.env` đã được `.gitignore` loại trừ):
- `GEMINI_API_KEY`: API key từ Google AI Studio.
- `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`.
- Thông số MySQL: `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`.

### 4. Migrate, nạp dữ liệu mẫu và chạy kiểm thử
```bash
cd hssv
python manage.py migrate
python manage.py seed_demo_data
python manage.py seed_defense_demo
python manage.py test -v 2
python manage.py runserver
```
- Trang chủ: `http://127.0.0.1:8000/`
- Health Check Production: `http://127.0.0.1:8000/health/`
- Xuất báo cáo CSV (Admin): `http://127.0.0.1:8000/stats/export/csv/`
