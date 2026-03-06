"""
Lớp SignalEngine - Engine phát hiện tín hiệu giao dịch sử dụng Smart Money Concept
"""

from typing import List, Optional, Dict, Tuple
from candle import Candle
from detectors import (
    detect_swing_high, detect_swing_low, detect_liquidity_sweep,
    detect_liquidity_sweep_short, detect_bos, detect_bos_short,
    detect_fvg, detect_fvg_short, detect_order_block, detect_order_block_short,
    volume_ma, find_previous_swing_high, find_previous_swing_low,
    find_next_swing_low
)


class Signal:
    """
    Class đại diện cho một tín hiệu giao dịch
    """
    
    def __init__(self, signal_type: str, entry_price: float, stop_loss: float, take_profit: float,
                 fvg_low: Optional[float] = None, fvg_high: Optional[float] = None,
                 order_block_low: Optional[float] = None, order_block_high: Optional[float] = None,
                 liquidity_sweep_level: Optional[float] = None, candle_index: int = 0):
        """
        Khởi tạo tín hiệu
        
        Args:
            signal_type: Loại tín hiệu ("LONG" hoặc "SHORT")
            entry_price: Giá vào lệnh
            stop_loss: Giá cắt lỗ
            take_profit: Giá chốt lời
            fvg_low: Giá thấp của FVG
            fvg_high: Giá cao của FVG
            order_block_low: Giá thấp của Order Block
            order_block_high: Giá cao của Order Block
            liquidity_sweep_level: Mức quét thanh khoản (low cho LONG, high cho SHORT)
            candle_index: Chỉ số nến phát hiện tín hiệu
        """
        self.signal_type = signal_type  # "LONG" hoặc "SHORT"
        self.entry_price = entry_price
        self.stop_loss = stop_loss
        self.take_profit = take_profit
        self.fvg_low = fvg_low
        self.fvg_high = fvg_high
        self.order_block_low = order_block_low
        self.order_block_high = order_block_high
        self.liquidity_sweep_level = liquidity_sweep_level
        self.candle_index = candle_index
        self.risk_reward_ratio = abs(take_profit - entry_price) / abs(entry_price - stop_loss) if entry_price != stop_loss else 0
    
    def __repr__(self) -> str:
        return (f"Signal(type={self.signal_type}, entry={self.entry_price:.2f}, "
                f"stop_loss={self.stop_loss:.2f}, "
                f"take_profit={self.take_profit:.2f}, "
                f"RR={self.risk_reward_ratio:.2f})")


class SignalEngine:
    """
    Engine phát hiện tín hiệu giao dịch Long và Short sử dụng Smart Money Concept
    """
    
    def __init__(self, volume_period: int = 20, risk_reward_ratio: float = 2.0):
        """
        Khởi tạo SignalEngine
        
        Args:
            volume_period: Chu kỳ tính toán MA của khối lượng (mặc định 20)
            risk_reward_ratio: Tỷ lệ Risk/Reward cho chốt lời (mặc định 2.0)
        """
        self.volume_period = volume_period
        self.risk_reward_ratio = risk_reward_ratio
    
    def generate_long_signal(self, candles: List[Candle], current_index: int) -> Optional[Signal]:
        """
        Tạo tín hiệu MUA (LONG) nếu tất cả điều kiện được thỏa mãn
        
        Điều kiện vào lệnh Long:
        1. Phát hiện quét thanh khoản
        2. Phát hiện BOS tăng giá
        3. Tồn tại FVG tăng giá
        4. Xác nhận khối lượng (volume > MA20)
        5. Giá điều chỉnh vào vùng FVG hoặc vùng Khối lệnh
        
        Args:
            candles: Danh sách các nến
            current_index: Chỉ số nến hiện tại cần phân tích
            
        Returns:
            Signal object nếu phát hiện tín hiệu, None nếu không
        """
        if current_index < 2 or current_index >= len(candles):
            return None
        
        current_candle = candles[current_index]
        
        # 1. Tìm đáy dao động trước đó để kiểm tra quét thanh khoản
        previous_swing_low = find_previous_swing_low(candles, current_index)
        if previous_swing_low is None:
            return None
        
        # 2. Kiểm tra quét thanh khoản
        liquidity_sweep_detected = detect_liquidity_sweep(
            candles, current_index, previous_swing_low
        )
        if not liquidity_sweep_detected:
            return None
        
        # 3. Tìm đỉnh dao động trước đó để kiểm tra BOS
        previous_swing_high = find_previous_swing_high(candles, current_index)
        if previous_swing_high is None:
            return None
        
        # 4. Kiểm tra BOS tăng giá
        bos_detected = detect_bos(candles, current_index, previous_swing_high)
        if not bos_detected:
            return None
        
        # 5. Phát hiện FVG tăng giá
        fvg = detect_fvg(candles, current_index)
        if fvg is None:
            return None
        
        fvg_low, fvg_high = fvg
        
        # 6. Xác nhận khối lượng
        volume_ma_value = volume_ma(candles, current_index, self.volume_period)
        if volume_ma_value is None or current_candle.volume <= volume_ma_value:
            return None
        
        # 7. Phát hiện Order Block
        order_block = detect_order_block(candles, current_index)
        
        # 8. Kiểm tra giá có điều chỉnh vào vùng FVG hoặc Order Block không
        entry_price = None
        order_block_low = None
        order_block_high = None
        
        # Kiểm tra giá có trong vùng FVG không
        if fvg_low <= current_candle.close <= fvg_high:
            # Điểm vào lệnh là điểm giữa của FVG
            entry_price = (fvg_low + fvg_high) / 2
        elif order_block is not None:
            # Kiểm tra giá có trong vùng Order Block không
            ob_low, ob_high = order_block
            if ob_low <= current_candle.close <= ob_high:
                entry_price = (ob_low + ob_high) / 2
                order_block_low = ob_low
                order_block_high = ob_high
        
        if entry_price is None:
            return None
        
        # 9. Tính toán cắt lỗ và chốt lời
        stop_loss = previous_swing_low  # Dưới mức thấp của quét thanh khoản
        
        # Chốt lời: RR = 1:2 hoặc mức cao thanh khoản tiếp theo
        risk = abs(entry_price - stop_loss)
        take_profit = entry_price + (risk * self.risk_reward_ratio)
        
        # Tìm mức cao thanh khoản tiếp theo (đỉnh dao động tiếp theo)
        next_swing_high = self._find_next_swing_high(candles, current_index)
        if next_swing_high is not None and next_swing_high > take_profit:
            take_profit = next_swing_high
        
        # Tạo tín hiệu
        signal = Signal(
            signal_type="LONG",
            entry_price=entry_price,
            stop_loss=stop_loss,
            take_profit=take_profit,
            fvg_low=fvg_low,
            fvg_high=fvg_high,
            order_block_low=order_block_low,
            order_block_high=order_block_high,
            liquidity_sweep_level=previous_swing_low,
            candle_index=current_index
        )
        
        return signal
    
    def _find_next_swing_high(self, candles: List[Candle], start_index: int) -> Optional[float]:
        """
        Tìm đỉnh dao động tiếp theo sau start_index
        
        Args:
            candles: Danh sách các nến
            start_index: Chỉ số bắt đầu tìm kiếm
            
        Returns:
            Giá trị đỉnh dao động tiếp theo hoặc None nếu không tìm thấy
        """
        for i in range(start_index + 1, len(candles) - 1):
            if detect_swing_high(candles, i):
                return candles[i].high
        return None
    
    def generate_short_signal(self, candles: List[Candle], current_index: int) -> Optional[Signal]:
        """
        Tạo tín hiệu BÁN (SHORT) nếu tất cả điều kiện được thỏa mãn
        
        Điều kiện vào lệnh Short:
        1. Phát hiện quét thanh khoản (phá vỡ đỉnh nhưng đóng dưới)
        2. Phát hiện BOS giảm giá
        3. Tồn tại FVG giảm giá
        4. Xác nhận khối lượng (volume > MA20)
        5. Giá điều chỉnh vào vùng FVG hoặc vùng Khối lệnh
        
        Args:
            candles: Danh sách các nến
            current_index: Chỉ số nến hiện tại cần phân tích
            
        Returns:
            Signal object nếu phát hiện tín hiệu, None nếu không
        """
        if current_index < 2 or current_index >= len(candles):
            return None
        
        current_candle = candles[current_index]
        
        # 1. Tìm đỉnh dao động trước đó để kiểm tra quét thanh khoản
        previous_swing_high = find_previous_swing_high(candles, current_index)
        if previous_swing_high is None:
            return None
        
        # 2. Kiểm tra quét thanh khoản cho SHORT
        liquidity_sweep_detected = detect_liquidity_sweep_short(
            candles, current_index, previous_swing_high
        )
        if not liquidity_sweep_detected:
            return None
        
        # 3. Tìm đáy dao động trước đó để kiểm tra BOS
        previous_swing_low = find_previous_swing_low(candles, current_index)
        if previous_swing_low is None:
            return None
        
        # 4. Kiểm tra BOS giảm giá
        bos_detected = detect_bos_short(candles, current_index, previous_swing_low)
        if not bos_detected:
            return None
        
        # 5. Phát hiện FVG giảm giá
        fvg = detect_fvg_short(candles, current_index)
        if fvg is None:
            return None
        
        fvg_low, fvg_high = fvg
        
        # 6. Xác nhận khối lượng
        volume_ma_value = volume_ma(candles, current_index, self.volume_period)
        if volume_ma_value is None or current_candle.volume <= volume_ma_value:
            return None
        
        # 7. Phát hiện Order Block giảm giá
        order_block = detect_order_block_short(candles, current_index)
        
        # 8. Kiểm tra giá có điều chỉnh vào vùng FVG hoặc Order Block không
        entry_price = None
        order_block_low = None
        order_block_high = None
        
        # Kiểm tra giá có trong vùng FVG không
        if fvg_low <= current_candle.close <= fvg_high:
            # Điểm vào lệnh là điểm giữa của FVG
            entry_price = (fvg_low + fvg_high) / 2
        elif order_block is not None:
            # Kiểm tra giá có trong vùng Order Block không
            ob_low, ob_high = order_block
            if ob_low <= current_candle.close <= ob_high:
                entry_price = (ob_low + ob_high) / 2
                order_block_low = ob_low
                order_block_high = ob_high
        
        if entry_price is None:
            return None
        
        # 9. Tính toán cắt lỗ và chốt lời cho SHORT
        stop_loss = previous_swing_high  # Trên mức cao của quét thanh khoản
        
        # Chốt lời: RR = 1:2 hoặc mức thấp thanh khoản tiếp theo
        risk = abs(entry_price - stop_loss)
        take_profit = entry_price - (risk * self.risk_reward_ratio)  # Trừ cho SHORT
        
        # Tìm mức thấp thanh khoản tiếp theo (đáy dao động tiếp theo)
        next_swing_low = find_next_swing_low(candles, current_index)
        if next_swing_low is not None and next_swing_low < take_profit:
            take_profit = next_swing_low
        
        # Tạo tín hiệu
        signal = Signal(
            signal_type="SHORT",
            entry_price=entry_price,
            stop_loss=stop_loss,
            take_profit=take_profit,
            fvg_low=fvg_low,
            fvg_high=fvg_high,
            order_block_low=order_block_low,
            order_block_high=order_block_high,
            liquidity_sweep_level=previous_swing_high,
            candle_index=current_index
        )
        
        return signal
    
    def analyze_candles(self, candles: List[Candle]) -> List[Signal]:
        """
        Phân tích toàn bộ danh sách nến và trả về tất cả tín hiệu Long và Short
        
        Args:
            candles: Danh sách các nến cần phân tích
            
        Returns:
            Danh sách các tín hiệu Long và Short được phát hiện
        """
        signals = []
        
        # Bắt đầu từ index 2 để có đủ dữ liệu cho FVG
        for i in range(2, len(candles)):
            # Kiểm tra tín hiệu LONG
            long_signal = self.generate_long_signal(candles, i)
            if long_signal is not None:
                signals.append(long_signal)
            
            # Kiểm tra tín hiệu SHORT
            short_signal = self.generate_short_signal(candles, i)
            if short_signal is not None:
                signals.append(short_signal)
        
        return signals
