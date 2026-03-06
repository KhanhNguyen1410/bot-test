"""
Các hàm phát hiện cho Smart Money Concept (SMC)
"""

from typing import List, Optional, Tuple
from candle import Candle


def detect_swing_high(candles: List[Candle], index: int) -> bool:
    """
    Phát hiện đỉnh dao động (Swing High)
    
    Đỉnh dao động xảy ra khi:
    high[i] > high[i-1] và high[i] > high[i+1]
    
    Args:
        candles: Danh sách các nến
        index: Chỉ số của nến cần kiểm tra
        
    Returns:
        True nếu là đỉnh dao động, False nếu không
    """
    if index <= 0 or index >= len(candles) - 1:
        return False
    
    current = candles[index]
    previous = candles[index - 1]
    next_candle = candles[index + 1]
    
    return current.high > previous.high and current.high > next_candle.high


def detect_swing_low(candles: List[Candle], index: int) -> bool:
    """
    Phát hiện đáy dao động (Swing Low)
    
    Đáy dao động xảy ra khi:
    low[i] < low[i-1] và low[i] < low[i+1]
    
    Args:
        candles: Danh sách các nến
        index: Chỉ số của nến cần kiểm tra
        
    Returns:
        True nếu là đáy dao động, False nếu không
    """
    if index <= 0 or index >= len(candles) - 1:
        return False
    
    current = candles[index]
    previous = candles[index - 1]
    next_candle = candles[index + 1]
    
    return current.low < previous.low and current.low < next_candle.low


def detect_liquidity_sweep(candles: List[Candle], index: int, 
                          previous_swing_low: float) -> bool:
    """
    Phát hiện quét thanh khoản tăng giá (Liquidity Sweep cho LONG)
    
    Quét thanh khoản xảy ra khi giá phá vỡ đáy dao động trước đó 
    nhưng đóng cửa trở lại trên mức đó.
    
    Điều kiện:
    current.low < previousSwingLow VÀ current.close > previousSwingLow
    
    Args:
        candles: Danh sách các nến
        index: Chỉ số của nến hiện tại
        previous_swing_low: Mức đáy dao động trước đó
        
    Returns:
        True nếu phát hiện quét thanh khoản, False nếu không
    """
    if index >= len(candles):
        return False
    
    current = candles[index]
    return current.low < previous_swing_low and current.close > previous_swing_low


def detect_liquidity_sweep_short(candles: List[Candle], index: int, 
                                previous_swing_high: float) -> bool:
    """
    Phát hiện quét thanh khoản giảm giá (Liquidity Sweep cho SHORT)
    
    Quét thanh khoản xảy ra khi giá phá vỡ đỉnh dao động trước đó 
    nhưng đóng cửa trở lại dưới mức đó.
    
    Điều kiện:
    current.high > previousSwingHigh VÀ current.close < previousSwingHigh
    
    Args:
        candles: Danh sách các nến
        index: Chỉ số của nến hiện tại
        previous_swing_high: Mức đỉnh dao động trước đó
        
    Returns:
        True nếu phát hiện quét thanh khoản, False nếu không
    """
    if index >= len(candles):
        return False
    
    current = candles[index]
    return current.high > previous_swing_high and current.close < previous_swing_high


def detect_bos(candles: List[Candle], index: int, 
               previous_swing_high: float) -> bool:
    """
    Phát hiện phá vỡ cấu trúc tăng giá (Break of Structure - BOS cho LONG)
    
    Phá vỡ cấu trúc tăng giá xảy ra khi giá đóng cửa trên đỉnh dao động trước đó.
    
    Điều kiện:
    Giá đóng cửa > Đỉnh Swing trước đó
    
    Args:
        candles: Danh sách các nến
        index: Chỉ số của nến hiện tại
        previous_swing_high: Mức đỉnh dao động trước đó
        
    Returns:
        True nếu phát hiện BOS tăng giá, False nếu không
    """
    if index >= len(candles):
        return False
    
    current = candles[index]
    return current.close > previous_swing_high


def detect_bos_short(candles: List[Candle], index: int, 
                    previous_swing_low: float) -> bool:
    """
    Phát hiện phá vỡ cấu trúc giảm giá (Break of Structure - BOS cho SHORT)
    
    Phá vỡ cấu trúc giảm giá xảy ra khi giá đóng cửa dưới đáy dao động trước đó.
    
    Điều kiện:
    Giá đóng cửa < Đáy Swing trước đó
    
    Args:
        candles: Danh sách các nến
        index: Chỉ số của nến hiện tại
        previous_swing_low: Mức đáy dao động trước đó
        
    Returns:
        True nếu phát hiện BOS giảm giá, False nếu không
    """
    if index >= len(candles):
        return False
    
    current = candles[index]
    return current.close < previous_swing_low


def detect_fvg(candles: List[Candle], index: int) -> Optional[Tuple[float, float]]:
    """
    Phát hiện Khoảng Giá Trị Hợp Lý tăng giá (Fair Value Gap - FVG cho LONG)
    
    FVG tăng giá tồn tại khi: high[i-2] < low[i]
    
    Trả về vùng FVG:
    fvgLow = high[i-2]
    fvgHigh = low[i]
    
    Args:
        candles: Danh sách các nến
        index: Chỉ số của nến hiện tại (phải >= 2)
        
    Returns:
        Tuple (fvg_low, fvg_high) nếu phát hiện FVG, None nếu không
    """
    if index < 2 or index >= len(candles):
        return None
    
    current = candles[index]
    two_candles_ago = candles[index - 2]
    
    # FVG tăng giá: high[i-2] < low[i]
    if two_candles_ago.high < current.low:
        fvg_low = two_candles_ago.high
        fvg_high = current.low
        return (fvg_low, fvg_high)
    
    return None


def detect_fvg_short(candles: List[Candle], index: int) -> Optional[Tuple[float, float]]:
    """
    Phát hiện Khoảng Giá Trị Hợp Lý giảm giá (Fair Value Gap - FVG cho SHORT)
    
    FVG giảm giá tồn tại khi: low[i-2] > high[i]
    
    Trả về vùng FVG:
    fvgLow = high[i]
    fvgHigh = low[i-2]
    
    Args:
        candles: Danh sách các nến
        index: Chỉ số của nến hiện tại (phải >= 2)
        
    Returns:
        Tuple (fvg_low, fvg_high) nếu phát hiện FVG, None nếu không
    """
    if index < 2 or index >= len(candles):
        return None
    
    current = candles[index]
    two_candles_ago = candles[index - 2]
    
    # FVG giảm giá: low[i-2] > high[i]
    if two_candles_ago.low > current.high:
        fvg_low = current.high
        fvg_high = two_candles_ago.low
        return (fvg_low, fvg_high)
    
    return None


def detect_order_block(candles: List[Candle], index: int) -> Optional[Tuple[float, float]]:
    """
    Phát hiện Khối Lệnh tăng giá (Order Block cho LONG)
    
    Một khối lệnh tăng giá được định nghĩa là:
    Nến giảm giá cuối cùng trước một khối lệnh tăng giá (bullish block).
    
    Args:
        candles: Danh sách các nến
        index: Chỉ số của nến hiện tại
        
    Returns:
        Tuple (low, high) của order block nếu phát hiện, None nếu không
    """
    if index <= 0 or index >= len(candles):
        return None
    
    current = candles[index]
    previous = candles[index - 1]
    
    # Tìm nến giảm giá cuối cùng trước khi có nến tăng giá
    if current.is_bullish() and previous.is_bearish():
        # Đây là khối lệnh tăng giá
        return (previous.low, previous.high)
    
    return None


def detect_order_block_short(candles: List[Candle], index: int) -> Optional[Tuple[float, float]]:
    """
    Phát hiện Khối Lệnh giảm giá (Order Block cho SHORT)
    
    Một khối lệnh giảm giá được định nghĩa là:
    Nến tăng giá cuối cùng trước một khối lệnh giảm giá (bearish block).
    
    Args:
        candles: Danh sách các nến
        index: Chỉ số của nến hiện tại
        
    Returns:
        Tuple (low, high) của order block nếu phát hiện, None nếu không
    """
    if index <= 0 or index >= len(candles):
        return None
    
    current = candles[index]
    previous = candles[index - 1]
    
    # Tìm nến tăng giá cuối cùng trước khi có nến giảm giá
    if current.is_bearish() and previous.is_bullish():
        # Đây là khối lệnh giảm giá
        return (previous.low, previous.high)
    
    return None


def volume_ma(candles: List[Candle], index: int, period: int = 20) -> Optional[float]:
    """
    Tính toán trung bình động của khối lượng (Volume Moving Average)
    
    Args:
        candles: Danh sách các nến
        index: Chỉ số của nến hiện tại
        period: Chu kỳ tính toán (mặc định 20)
        
    Returns:
        Giá trị MA của khối lượng hoặc None nếu không đủ dữ liệu
    """
    if index < period - 1 or index >= len(candles):
        return None
    
    # Tính tổng khối lượng trong khoảng period
    volume_sum = sum(candles[i].volume for i in range(index - period + 1, index + 1))
    return volume_sum / period


def find_previous_swing_high(candles: List[Candle], current_index: int) -> Optional[float]:
    """
    Tìm đỉnh dao động trước đó
    
    Args:
        candles: Danh sách các nến
        current_index: Chỉ số nến hiện tại
        
    Returns:
        Giá trị đỉnh dao động trước đó hoặc None nếu không tìm thấy
    """
    for i in range(current_index - 1, -1, -1):
        if detect_swing_high(candles, i):
            return candles[i].high
    return None


def find_previous_swing_low(candles: List[Candle], current_index: int) -> Optional[float]:
    """
    Tìm đáy dao động trước đó
    
    Args:
        candles: Danh sách các nến
        current_index: Chỉ số nến hiện tại
        
    Returns:
        Giá trị đáy dao động trước đó hoặc None nếu không tìm thấy
    """
    for i in range(current_index - 1, -1, -1):
        if detect_swing_low(candles, i):
            return candles[i].low
    return None


def find_next_swing_low(candles: List[Candle], start_index: int) -> Optional[float]:
    """
    Tìm đáy dao động tiếp theo sau start_index
    
    Args:
        candles: Danh sách các nến
        start_index: Chỉ số bắt đầu tìm kiếm
        
    Returns:
        Giá trị đáy dao động tiếp theo hoặc None nếu không tìm thấy
    """
    for i in range(start_index + 1, len(candles) - 1):
        if detect_swing_low(candles, i):
            return candles[i].low
    return None
