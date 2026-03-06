"""
File cấu hình cho công cụ tín hiệu SMC
Người dùng có thể tùy chỉnh các tham số tại đây
"""

# Cấu hình mặc định
DEFAULT_SYMBOL = "BTCUSDT"
DEFAULT_INTERVAL = "1h"
DEFAULT_LIMIT = 500

# Cấu hình SignalEngine
VOLUME_PERIOD = 20  # Chu kỳ tính toán MA của khối lượng
RISK_REWARD_RATIO = 2.0  # Tỷ lệ Risk/Reward (1:2)

# Cấu hình API
BINANCE_API_URL = "https://api.binance.com/api/v3/klines"
API_TIMEOUT = 10  # Timeout cho API requests (giây)

# Cấu hình hiển thị
SHOW_DETAILED_INFO = True  # Hiển thị thông tin chi tiết về FVG, Order Block, etc.
