"""
Script chính để chạy công cụ tín hiệu giao dịch SMC
Có thể chạy trên iOS thông qua Pythonista, Pyto hoặc các ứng dụng Python khác
"""

import sys
import io
import os
from typing import List
from candle import Candle
from signal_engine import SignalEngine, Signal
from data_fetcher import DataFetcher
import config

# Xử lý encoding cho Windows console
if sys.platform == 'win32':
    try:
        # Thử set UTF-8 encoding cho stdout
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
    except:
        pass


def print_signal(signal: Signal, candle_index: int):
    """
    In thông tin tín hiệu giao dịch
    
    Args:
        signal: Signal object
        candle_index: Chỉ số nến
    """
    signal_type_name = "MUA (LONG)" if signal.signal_type == "LONG" else "BAN (SHORT)"
    print("\n" + "="*60)
    print(f"TIN HIEU {signal_type_name} DUOC PHAT HIEN")
    print("="*60)
    print(f"Loai tin hieu: {signal.signal_type}")
    print(f"Nen so: {candle_index}")
    print(f"Gia vao lenh: {signal.entry_price:.2f}")
    print(f"Cat lo: {signal.stop_loss:.2f}")
    print(f"Chot loi: {signal.take_profit:.2f}")
    print(f"Ty le R:R: {signal.risk_reward_ratio:.2f}")
    
    if signal.fvg_low is not None and signal.fvg_high is not None:
        print(f"\nVung FVG: {signal.fvg_low:.2f} - {signal.fvg_high:.2f}")
    
    if signal.order_block_low is not None and signal.order_block_high is not None:
        print(f"Vung Order Block: {signal.order_block_low:.2f} - {signal.order_block_high:.2f}")
    
    if signal.liquidity_sweep_level is not None:
        level_name = "Muc quet thanh khoan (low)" if signal.signal_type == "LONG" else "Muc quet thanh khoan (high)"
        print(f"{level_name}: {signal.liquidity_sweep_level:.2f}")
    
    print("="*60)


def main():
    """
    Hàm main để chạy công cụ tín hiệu
    """
    print("="*60)
    print("CONG CU TIN HIEU GIAO DICH SMC")
    print("Smart Money Concept Trading Signal Tool")
    print("="*60)
    
    # Nhập cặp tiền tệ
    print("\nNhap cap tien te can phan tich (vi du: BTCUSDT, ETHUSDT):")
    symbol = input("Cap tien te: ").strip().upper()
    
    if not symbol:
        symbol = config.DEFAULT_SYMBOL
        print(f"Su dung cap mac dinh: {symbol}")
    
    # Khởi tạo các components
    fetcher = DataFetcher()
    engine = SignalEngine(
        volume_period=config.VOLUME_PERIOD, 
        risk_reward_ratio=config.RISK_REWARD_RATIO
    )
    
    print(f"\nĐang lấy dữ liệu cho {symbol}...")
    print(f"Khung thời gian: {config.DEFAULT_INTERVAL}")
    print(f"Số lượng nến: {config.DEFAULT_LIMIT}")
    
    # Lấy dữ liệu nến
    candles = fetcher.fetch_candles(
        symbol, 
        interval=config.DEFAULT_INTERVAL, 
        limit=config.DEFAULT_LIMIT
    )
    
    if not candles:
        print("\n[ERROR] Khong the lay du lieu. Vui long kiem tra:")
        print("   - Ket noi internet")
        print("   - Ten cap tien te co dung khong")
        print("   - API Binance co hoat dong khong")
        return
    
    print(f"[OK] Da lay {len(candles)} nen")
    print(f"  Nến đầu tiên: {candles[0].open_time}")
    print(f"  Nến cuối cùng: {candles[-1].open_time}")
    print(f"  Giá hiện tại: {candles[-1].close:.2f}")
    
    # Phân tích và tìm tín hiệu
    print("\nĐang phân tích tín hiệu...")
    signals = engine.analyze_candles(candles)
    
    if not signals:
        print("\n[INFO] Khong tim thay tin hieu nao phu hop voi cac dieu kien SMC")
        print("\nCac dieu kien can thoa man cho LONG:")
        print("  1. Quet thanh khoan (Liquidity Sweep - pha vo day)")
        print("  2. Pha vo cau truc tang gia (BOS)")
        print("  3. Khoang gia tri hop ly tang gia (FVG)")
        print("  4. Xac nhan khoi luong (Volume > MA20)")
        print("  5. Gia dieu chinh vao vung FVG hoac Order Block")
        print("\nCac dieu kien can thoa man cho SHORT:")
        print("  1. Quet thanh khoan (Liquidity Sweep - pha vo dinh)")
        print("  2. Pha vo cau truc giam gia (BOS)")
        print("  3. Khoang gia tri hop ly giam gia (FVG)")
        print("  4. Xac nhan khoi luong (Volume > MA20)")
        print("  5. Gia dieu chinh vao vung FVG hoac Order Block")
    else:
        long_signals = [s for s in signals if s.signal_type == "LONG"]
        short_signals = [s for s in signals if s.signal_type == "SHORT"]
        
        print(f"\n[OK] Tim thay {len(signals)} tin hieu:")
        print(f"  - LONG: {len(long_signals)} tin hieu")
        print(f"  - SHORT: {len(short_signals)} tin hieu")
        
        for i, signal in enumerate(signals, 1):
            print_signal(signal, signal.candle_index)
        
        # Hiển thị tín hiệu mới nhất
        if signals:
            latest_signal = signals[-1]
            latest_candle = candles[latest_signal.candle_index]
            print(f"\n[LATEST] Tin hieu moi nhat ({latest_signal.signal_type}):")
            print(f"   Thoi gian nen: {latest_candle.open_time}")
            print(f"   Gia dong cua: {latest_candle.close:.2f}")
            print(f"   Khoi luong: {latest_candle.volume:.2f}")


def run_with_symbol(symbol: str):
    """
    Chạy với cặp tiền tệ được chỉ định (hữu ích cho iOS automation)
    
    Args:
        symbol: Cặp tiền tệ (ví dụ: BTCUSDT)
    """
    fetcher = DataFetcher()
    engine = SignalEngine(
        volume_period=config.VOLUME_PERIOD, 
        risk_reward_ratio=config.RISK_REWARD_RATIO
    )
    
    candles = fetcher.fetch_candles(
        symbol, 
        interval=config.DEFAULT_INTERVAL, 
        limit=config.DEFAULT_LIMIT
    )
    
    if not candles:
        return []
    
    signals = engine.analyze_candles(candles)
    return signals


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nĐã dừng chương trình.")
        sys.exit(0)
    except Exception as e:
        print(f"\n[ERROR] Loi: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
