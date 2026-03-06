# Hướng Dẫn Deploy Lên Railway

Railway là một nền tảng cloud miễn phí để deploy ứng dụng web. Hướng dẫn này sẽ giúp bạn deploy ứng dụng SMC Trading Signals lên Railway.

## Yêu Cầu

- Tài khoản GitHub (miễn phí)
- Tài khoản Railway (miễn phí tại [railway.app](https://railway.app))
- Code đã được push lên GitHub repository

## Các Bước Deploy

### Bước 1: Chuẩn Bị Code

Đảm bảo các file sau đã có trong project:
- ✅ `app.py` - File Flask chính
- ✅ `Procfile` - File cấu hình cho Railway
- ✅ `requirements.txt` - Danh sách dependencies
- ✅ Tất cả các file Python cần thiết (`candle.py`, `config.py`, `data_fetcher.py`, `detectors.py`, `signal_engine.py`)
- ✅ Thư mục `templates/` với file `index.html`

### Bước 2: Tạo Tài Khoản Railway

1. Truy cập [railway.app](https://railway.app)
2. Đăng nhập bằng GitHub (khuyến nghị) hoặc email
3. Xác nhận email nếu cần

### Bước 3: Tạo Project Mới

1. Trong dashboard Railway, click **"New Project"**
2. Chọn **"Deploy from GitHub repo"**
3. Chọn repository chứa code của bạn
4. Railway sẽ tự động phát hiện project là Python

### Bước 4: Cấu Hình Deploy

Railway sẽ tự động:
- Phát hiện `Procfile` và sử dụng lệnh `web: python app.py`
- Cài đặt dependencies từ `requirements.txt`
- Chạy ứng dụng trên port được Railway cung cấp (thông qua biến môi trường `PORT`)

**Lưu ý:** Code trong `app.py` đã được cấu hình để sử dụng biến môi trường `PORT`:
```python
port = int(os.environ.get('PORT', 5000))
app.run(host='0.0.0.0', port=port, debug=False)
```

### Bước 5: Lấy URL Public

1. Sau khi deploy thành công, Railway sẽ cung cấp một URL public
2. URL có dạng: `https://your-app-name.up.railway.app`
3. Click vào URL để mở ứng dụng

### Bước 6: Cấu Hình Domain (Tùy chọn)

1. Trong project settings, vào tab **"Settings"**
2. Scroll xuống phần **"Domains"**
3. Click **"Generate Domain"** để tạo domain miễn phí
4. Hoặc thêm custom domain nếu có

## Kiểm Tra Deploy

Sau khi deploy thành công:

1. Truy cập URL được Railway cung cấp
2. Bạn sẽ thấy giao diện web của ứng dụng
3. Thử phân tích một cặp tiền tệ (ví dụ: BTCUSDT)
4. Kiểm tra xem API có hoạt động không

## Troubleshooting

### Lỗi: "No module named 'flask'"

**Giải pháp:** Kiểm tra `requirements.txt` có chứa `flask>=3.0.0` chưa

### Lỗi: "Port already in use"

**Giải pháp:** Đảm bảo code sử dụng biến môi trường `PORT`:
```python
port = int(os.environ.get('PORT', 5000))
```

### Lỗi: "Application failed to respond"

**Giải pháp:**
- Kiểm tra logs trong Railway dashboard
- Đảm bảo `Procfile` có nội dung: `web: python app.py`
- Kiểm tra xem tất cả dependencies đã được cài đặt chưa

### Lỗi: "Cannot connect to Binance API"

**Giải pháp:**
- Kiểm tra kết nối internet của Railway
- Binance API có thể có rate limit, đợi một chút rồi thử lại

## Cập Nhật Code

Khi bạn push code mới lên GitHub:

1. Railway sẽ tự động phát hiện thay đổi
2. Tự động build và deploy lại
3. Quá trình này mất khoảng 1-2 phút

## Giới Hạn Miễn Phí

Railway free tier có giới hạn:
- 500 giờ chạy/tháng
- 5GB bandwidth/tháng
- 1GB storage

Nếu vượt quá, bạn có thể nâng cấp lên plan trả phí.

## Bảo Mật

⚠️ **Lưu ý:** Ứng dụng này không yêu cầu API key, nhưng nếu bạn muốn thêm authentication:

1. Thêm biến môi trường trong Railway dashboard
2. Sử dụng `os.environ.get('API_KEY')` trong code
3. Thêm middleware để kiểm tra API key

## Hỗ Trợ

Nếu gặp vấn đề:
1. Kiểm tra logs trong Railway dashboard
2. Xem documentation tại [docs.railway.app](https://docs.railway.app)
3. Kiểm tra GitHub Issues của project
