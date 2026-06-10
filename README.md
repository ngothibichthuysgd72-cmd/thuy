# Hệ Thống Phát Hiện Giao Dịch Bất Thường AI (Streamlit App)

Ứng dụng web được xây dựng bằng **Streamlit** nhằm trực quan hóa và tự động hóa quy trình phát hiện giao dịch tài chính bất thường (outliers) dựa trên thuật toán **Isolation Forest** (Rừng Cô Lập) từ thư viện Scikit-Learn.

Hệ thống được phát triển dựa trên nghiên cứu và xử lý dữ liệu từ Jupyter Notebook [phat_hien_bat_thuong.ipynb](phat_hien_bat_thuong.ipynb) kết hợp tệp dữ liệu giao dịch mẫu [transactions_Q1_demo (1).csv](transactions_Q1_demo%20(1).csv).

---

## 🚀 Tính Năng Chính
1. **📊 Phân Tích Tổng Quan (EDA Dashboard):**
   - Theo dõi các chỉ số tài chính cốt lõi (Tổng số giao dịch, Tổng doanh số, Số lượng khách hàng, ...).
   - Biểu đồ phân bổ giá trị giao dịch và số lượng giao dịch theo khung giờ (phát hiện giao dịch ngoài giờ hành chính).
   - Thống kê tỷ lệ giao dịch theo Chi nhánh và Kênh thanh toán.
2. **🤖 Phát Hiện Bất Thường Bằng AI:**
   - Sử dụng mô hình **Isolation Forest** huấn luyện thời gian thực để lọc ra các giao dịch bất thường (outliers) dựa trên 3 đặc trưng: `amount` (số tiền), `hour` (giờ giao dịch), và `co_nhan_vien` (chỉ số là nhân viên hệ thống).
   - Biểu đồ phân tán giao dịch động **Plotly 2D/3D** (tối ưu hóa hiệu năng render bằng phương pháp downsampling).
   - Theo dõi phân phối điểm bất thường (anomaly score).
3. **📋 Hồ Sơ Rủi Ro & Xuất Kết Quả:**
   - Phân loại các giao dịch bất thường thành: **Khẩn cấp (Emergency)** (25% điểm rủi ro cao nhất) và **Cảnh báo (Warning)** (75% còn lại).
   - Công cụ tìm kiếm, lọc nhanh theo loại giao dịch, mã giao dịch, số tài khoản, chi nhánh.
   - Hỗ trợ xuất dữ liệu báo cáo danh sách giao dịch bất thường ra định dạng Excel (.xlsx).

---

## 🛠️ Hướng Dẫn Cài Đặt Và Chạy Cục Bộ

### 1. Cài đặt Python
Đảm bảo bạn đã cài đặt Python (phiên bản khuyến nghị: `>=3.9`).

### 2. Cài đặt thư viện yêu cầu
Mở Command Prompt (Windows) hoặc Terminal (macOS/Linux) tại thư mục chứa dự án và chạy lệnh sau để cài đặt các thư viện liên quan:
```bash
pip install -r requirements.txt
```

### 3. Khởi chạy ứng dụng
Chạy lệnh Streamlit để mở giao diện web trên trình duyệt:
```bash
streamlit run app.py
```
Ứng dụng sẽ tự động mở tại địa chỉ mặc định `http://localhost:8501`.

---

## ☁️ Hướng Dẫn Deploy Lên Streamlit Community Cloud

Nếu bạn muốn chia sẻ ứng dụng này trực tuyến, bạn có thể triển khai miễn phí lên **Streamlit Cloud** thông qua các bước sau:

### Bước 1: Đẩy mã nguồn lên GitHub
1. Tạo một repository mới trên tài khoản GitHub cá nhân của bạn.
2. Đẩy các tệp tin sau lên nhánh `main` (hoặc `master`):
   - `app.py`
   - `requirements.txt`
   - `transactions_Q1_demo (1).csv` (Tệp dữ liệu mẫu để chạy mặc định)
   - `README.md`

### Bước 2: Liên kết với Streamlit Cloud
1. Truy cập trang web [Streamlit Share](https://share.streamlit.io/) và đăng nhập bằng tài khoản GitHub của bạn.
2. Nhấn vào nút **"New app"**.
3. Điền thông tin cấu hình:
   - **Repository:** Đường dẫn đến repo của bạn (ví dụ: `username/anomaly-detection-app`).
   - **Branch:** Nhánh chính chứa code (ví dụ: `main`).
   - **Main file path:** Nhập `app.py`.
4. Nhấn **"Deploy!"** và chờ hệ thống cài đặt môi trường. Ứng dụng của bạn sẽ hoạt động trực tuyến chỉ sau vài phút.
