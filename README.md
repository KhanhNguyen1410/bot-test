# Công Cụ Tín Hiệu Giao Dịch SMC (Smart Money Concept)

Công cụ phân tích và phát hiện tín hiệu giao dịch tiền điện tử sử dụng Smart Money Concept (SMC) cho khung thời gian 1 giờ.

## Tính Năng

- ✅ Phát hiện **Quét thanh khoản** (Liquidity Sweep) cho LONG và SHORT
- ✅ Phát hiện **Phá vỡ cấu trúc** (Break of Structure - BOS) cho LONG và SHORT
- ✅ Phát hiện **Khoảng giá trị hợp lý** (Fair Value Gap - FVG) cho LONG và SHORT
- ✅ Phát hiện **Khối lệnh** (Order Block) cho LONG và SHORT
- ✅ **Xác nhận khối lượng** (Volume confirmation với MA20)
- ✅ Tính toán **Cắt lỗ và Chốt lời** tự động
- ✅ Hỗ trợ **nhiều cặp tiền tệ** (không hardcode)
- ✅ Phát hiện cả tín hiệu **LONG (MUA)** và **SHORT (BÁN)**
- ✅ Tương thích với **iOS** (iPhone 15)

## Cài Đặt

### Yêu Cầu

- Python 3.7 trở lên
- Kết nối internet để lấy dữ liệu từ Binance API

### Cài Đặt Dependencies

```bash
pip install -r requirements.txt
```

## Sử Dụng

### Chạy Web App (Khuyến nghị)

```bash
python app.py
```

Sau đó truy cập `http://localhost:5000` trên trình duyệt để sử dụng giao diện web.

### Chạy trên Desktop/Server (CLI)

```bash
python main.py
```

Sau đó nhập cặp tiền tệ cần phân tích (ví dụ: `BTCUSDT`, `ETHUSDT`).

## Deploy Lên Cloud

### Deploy Lên Railway (Miễn phí)

Railway là nền tảng cloud miễn phí để deploy ứng dụng web. Xem hướng dẫn chi tiết tại [RAILWAY_DEPLOY.md](RAILWAY_DEPLOY.md).

**Các bước nhanh:**
1. Push code lên GitHub
2. Tạo tài khoản tại [railway.app](https://railway.app)
3. Tạo project mới và kết nối với GitHub repo
4. Railway sẽ tự động deploy

**File cần thiết đã được tạo sẵn:**
- ✅ `Procfile` - Cấu hình cho Railway
- ✅ `requirements.txt` - Dependencies
- ✅ `app.py` - Đã cấu hình sử dụng biến môi trường `PORT`

### Sử dụng trong Code

```python
from main import run_with_symbol
from signal_engine import SignalEngine
from data_fetcher import DataFetcher

# Lấy tín hiệu cho BTCUSDT
signals = run_with_symbol("BTCUSDT")

# Hoặc sử dụng trực tiếp
fetcher = DataFetcher()
engine = SignalEngine()

candles = fetcher.fetch_candles("BTCUSDT", interval="1h", limit=500)
signals = engine.analyze_candles(candles)

for signal in signals:
    print(f"Entry: {signal.entry_price}, SL: {signal.stop_loss}, TP: {signal.take_profit}")
```

## Cấu Trúc Dự Án

```
khanhtest/
├── app.py              # Flask web application
├── main.py             # CLI script chính
├── candle.py           # Class Candle
├── detectors.py        # Các hàm phát hiện SMC
├── signal_engine.py    # Engine phát hiện tín hiệu
├── data_fetcher.py     # Lấy dữ liệu từ Binance API
├── config.py           # Cấu hình
├── requirements.txt    # Dependencies
├── Procfile            # Cấu hình cho Railway
├── templates/          # HTML templates
│   └── index.html     # Giao diện web
├── README.md           # Tài liệu chính
└── RAILWAY_DEPLOY.md   # Hướng dẫn deploy Railway
```

## Logic Phát Hiện

### 1. Đỉnh/Đáy Dao Động (Swing High/Low)

- **Swing High**: `high[i] > high[i-1]` và `high[i] > high[i+1]`
- **Swing Low**: `low[i] < low[i-1]` và `low[i] < low[i+1]`

### 2. Quét Thanh Khoản (Liquidity Sweep)

Điều kiện:
- `current.low < previousSwingLow`
- `current.close > previousSwingLow`

### 3. Phá Vỡ Cấu Trúc (BOS)

Điều kiện:
- `current.close > previousSwingHigh`

### 4. Khoảng Giá Trị Hợp Lý (FVG)

FVG tăng giá:
- `high[i-2] < low[i]`
- Vùng FVG: `[high[i-2], low[i]]`
- Điểm vào lệnh: Điểm giữa của FVG

### 5. Khối Lệnh (Order Block)

- Nến giảm giá cuối cùng trước một nến tăng giá
- Vùng Order Block: `[low, high]` của nến giảm giá

### 6. Xác Nhận Khối Lượng

- Tính MA20 của khối lượng
- Điều kiện: `currentVolume > volumeMA20`

### 7. Điều Kiện Vào Lệnh Long

Tất cả các điều kiện sau phải được thỏa mãn:

1. ✅ Phát hiện quét thanh khoản (phá vỡ đáy nhưng đóng trên)
2. ✅ Phát hiện BOS tăng giá
3. ✅ Tồn tại FVG tăng giá
4. ✅ Xác nhận khối lượng
5. ✅ Giá điều chỉnh vào vùng FVG hoặc Order Block

### 8. Điều Kiện Vào Lệnh Short

Tất cả các điều kiện sau phải được thỏa mãn:

1. ✅ Phát hiện quét thanh khoản (phá vỡ đỉnh nhưng đóng dưới)
2. ✅ Phát hiện BOS giảm giá
3. ✅ Tồn tại FVG giảm giá
4. ✅ Xác nhận khối lượng
5. ✅ Giá điều chỉnh vào vùng FVG hoặc Order Block

### 9. Cắt Lỗ và Chốt Lời

**Cho LONG:**
- **Cắt lỗ**: Dưới mức thấp của quét thanh khoản
- **Chốt lời**: 
  - RR = 1:2 (mặc định)
  - Hoặc mức cao thanh khoản tiếp theo (nếu cao hơn)

**Cho SHORT:**
- **Cắt lỗ**: Trên mức cao của quét thanh khoản
- **Chốt lời**: 
  - RR = 1:2 (mặc định)
  - Hoặc mức thấp thanh khoản tiếp theo (nếu thấp hơn)

## Ví Dụ Output

**Tín hiệu LONG:**
```
============================================================
TIN HIEU MUA (LONG) DUOC PHAT HIEN
============================================================
Loai tin hieu: LONG
Nến số: 245
Giá vào lệnh: 43250.50
Cắt lỗ: 42800.00
Chốt lời: 44150.00
Tỷ lệ R:R: 2.00

Vùng FVG: 43100.00 - 43400.00
Mức quét thanh khoản (low): 42800.00
============================================================
```

**Tín hiệu SHORT:**
```
============================================================
TIN HIEU BAN (SHORT) DUOC PHAT HIEN
============================================================
Loai tin hieu: SHORT
Nến số: 250
Giá vào lệnh: 43800.00
Cắt lỗ: 44200.00
Chốt lời: 43000.00
Tỷ lệ R:R: 2.00

Vùng FVG: 43600.00 - 44000.00
Mức quét thanh khoản (high): 44200.00
============================================================
```

## Lưu Ý

⚠️ **Cảnh báo rủi ro**: Đây là công cụ hỗ trợ phân tích kỹ thuật, không phải lời khuyên đầu tư. Luôn quản lý rủi ro và không đầu tư nhiều hơn số tiền bạn có thể mất.

## API Binance

Công cụ sử dụng Binance Public API, không cần API key. Tuy nhiên, có giới hạn rate limit:
- 1200 requests/phút
- 50 requests/giây

## Hỗ Trợ

Nếu gặp vấn đề, vui lòng kiểm tra:
1. Kết nối internet
2. Tên cặp tiền tệ có đúng format không (ví dụ: BTCUSDT, không phải BTC/USDT)
3. Binance API có hoạt động không

## License

MIT License - Tự do sử dụng và chỉnh sửa.
