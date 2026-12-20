# BÁO CÁO KIỂM THỬ TẢI (LOAD / CONCURRENCY TEST) - TUẦN 9

**Đề tài:** Xây dựng Website Hệ thống Tư vấn Sinh viên tích hợp AI Chatbot RAG (HCMUTE)  
**Người thực hiện:** Phạm Hoàng Thái Tuấn (`24810104`)  
**Ngày đo:** 21/12/2026

---

## 1. PHƯƠNG PHÁP & CÁCH ĐO

- **Công cụ & kịch bản:** `hssv/scripts/load_test_week9.py` (Python `concurrent.futures.ThreadPoolExecutor` + `urllib.request` gửi HTTP GET đồng thời).
- **Môi trường đích:** Django `runserver --noreload` tại `http://127.0.0.1:8099` kết nối trực tiếp MySQL 8.0 (`tuvansinhvien`).
- **Thông số tải:**
  - Số luồng đồng thời (`concurrency`): **10 workers**.
  - Tổng số request mỗi endpoint (`requests`): **60 requests/endpoint** (tổng **180 requests**).
- **Lệnh thực thi:**
  ```powershell
  python scripts/load_test_week9.py --base-url http://127.0.0.1:8099 --requests 60 --concurrency 10
  ```

---

## 2. KẾT QUẢ ĐO THỰC TẾ

```text
Load Test Target: http://127.0.0.1:8099 | Requests/endpoint=60 | Concurrency=10
--------------------------------------------------------------------------------------------
/          | OK=60/60 Err=0 | RPS= 46.57 | avg= 209.2ms | p50= 135.8ms | p95= 602.7ms | max= 614.2ms
/search/   | OK=60/60 Err=0 | RPS= 72.41 | avg= 132.8ms | p50= 122.1ms | p95= 218.5ms | max= 224.5ms
/health/   | OK=60/60 Err=0 | RPS=647.89 | avg=  13.7ms | p50=  13.2ms | p95=  23.6ms | max=  29.1ms
```

| Endpoint | Thành công | Tỷ lệ lỗi | Throughput (RPS) | Trung bình (avg) | Trung vị (p50) | p95 | Max | Đánh giá SLA (`p95 < 1500ms`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `/` (Trang chủ) | 60/60 | 0% | 46.57 req/s | 209.2 ms | 135.8 ms | 602.7 ms | 614.2 ms | Đạt |
| `/search/` (Tìm kiếm đa tiêu chí) | 60/60 | 0% | 72.41 req/s | 132.8 ms | 122.1 ms | 218.5 ms | 224.5 ms | Đạt |
| `/health/` (Health Check DB) | 60/60 | 0% | 647.89 req/s | 13.7 ms | 13.2 ms | 23.6 ms | 29.1 ms | Đạt |

---

## 3. NHẬN XÉT HIỆU NĂNG

- Toàn bộ **180/180** request đồng thời đều trả về HTTP `200`, **không có lỗi kết nối hoặc timeout (`Err=0`)**.
- Nhờ các composite indexes đã bổ sung ở Tuần 6 (`q_status_pub_created_idx`, `q_status_views_idx`) và `select_related`, trang `/search/` đạt `p95 = 218.5 ms` và `/` đạt `p95 = 602.7 ms` dưới tải 10 luồng song song.
- Endpoint `/health/` thực hiện `SELECT 1` trên MySQL đạt **647.89 req/s** với `p95 = 23.6 ms`.
