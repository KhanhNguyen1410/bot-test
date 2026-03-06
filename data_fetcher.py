"""
Module lấy dữ liệu nến từ Binance API
"""

import requests
from typing import List, Optional
from candle import Candle
import config


class DataFetcher:
    """
    Class lấy dữ liệu nến từ Binance API
    """
    
    BASE_URL = config.BINANCE_API_URL
    
    def __init__(self):
        """Khởi tạo DataFetcher"""
        pass
    
    def fetch_candles(self, symbol: str, interval: str = "1h", 
                     limit: int = 500) -> List[Candle]:
        """
        Lấy dữ liệu nến từ Binance
        
        Args:
            symbol: Cặp tiền tệ (ví dụ: BTCUSDT, ETHUSDT)
            interval: Khung thời gian (1h, 4h, 1d, ...)
            limit: Số lượng nến cần lấy (tối đa 1000)
            
        Returns:
            Danh sách các Candle objects
        """
        try:
            params = {
                "symbol": symbol.upper(),
                "interval": interval,
                "limit": min(limit, 1000)  # Binance giới hạn tối đa 1000
            }
            
            response = requests.get(self.BASE_URL, params=params, timeout=config.API_TIMEOUT)
            response.raise_for_status()
            
            data = response.json()
            candles = []
            
            for item in data:
                candle = Candle(
                    open_time=int(item[0]),
                    open_price=float(item[1]),
                    high=float(item[2]),
                    low=float(item[3]),
                    close=float(item[4]),
                    volume=float(item[5])
                )
                candles.append(candle)
            
            return candles
            
        except requests.exceptions.RequestException as e:
            print(f"Lỗi khi lấy dữ liệu từ API: {e}")
            return []
        except Exception as e:
            print(f"Lỗi không xác định: {e}")
            return []
    
    def fetch_candles_from_file(self, file_path: str) -> List[Candle]:
        """
        Đọc dữ liệu nến từ file CSV (để test offline)
        
        Format CSV: open_time,open,high,low,close,volume
        
        Args:
            file_path: Đường dẫn đến file CSV
            
        Returns:
            Danh sách các Candle objects
        """
        candles = []
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                for line in lines[1:]:  # Bỏ qua header
                    parts = line.strip().split(',')
                    if len(parts) >= 6:
                        candle = Candle(
                            open_time=int(parts[0]),
                            open_price=float(parts[1]),
                            high=float(parts[2]),
                            low=float(parts[3]),
                            close=float(parts[4]),
                            volume=float(parts[5])
                        )
                        candles.append(candle)
        except Exception as e:
            print(f"Lỗi khi đọc file: {e}")
        
        return candles
