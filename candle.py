"""
Mô hình nến (Candle) cho phân tích kỹ thuật
"""


class Candle:
    """
    Class đại diện cho một nến trong biểu đồ giá
    """
    
    def __init__(self, open_time: int, open_price: float, high: float, 
                 low: float, close: float, volume: float):
        """
        Khởi tạo một nến
        
        Args:
            open_time: Thời gian mở nến (timestamp)
            open_price: Giá mở cửa
            high: Giá cao nhất
            low: Giá thấp nhất
            close: Giá đóng cửa
            volume: Khối lượng giao dịch
        """
        self.open_time = open_time
        self.open = open_price
        self.high = high
        self.low = low
        self.close = close
        self.volume = volume
    
    def is_bullish(self) -> bool:
        """Kiểm tra nến có phải nến tăng giá không"""
        return self.close > self.open
    
    def is_bearish(self) -> bool:
        """Kiểm tra nến có phải nến giảm giá không"""
        return self.close < self.open
    
    def __repr__(self) -> str:
        return (f"Candle(open={self.open}, high={self.high}, "
                f"low={self.low}, close={self.close}, volume={self.volume})")
