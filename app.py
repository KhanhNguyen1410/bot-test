"""
Web App Flask để chạy công cụ tín hiệu SMC trên iOS
Truy cập qua trình duyệt Safari hoặc Chrome trên iPhone
"""

import sys
import io
import os
from flask import Flask, render_template, request, jsonify
from signal_engine import SignalEngine
from data_fetcher import DataFetcher
import config

# Xử lý encoding
if sys.platform == 'win32':
    try:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
    except:
        pass

app = Flask(__name__)

# Khởi tạo engine
engine = SignalEngine(
    volume_period=config.VOLUME_PERIOD,
    risk_reward_ratio=config.RISK_REWARD_RATIO
)
fetcher = DataFetcher()


@app.route('/')
def index():
    """Trang chủ"""
    return render_template('index.html')


@app.route('/api/analyze', methods=['POST'])
def analyze():
    """API endpoint để phân tích tín hiệu"""
    try:
        data = request.json
        symbol = data.get('symbol', config.DEFAULT_SYMBOL).upper()
        interval = data.get('interval', config.DEFAULT_INTERVAL)
        limit = data.get('limit', config.DEFAULT_LIMIT)
        
        # Lấy dữ liệu nến
        candles = fetcher.fetch_candles(symbol, interval=interval, limit=limit)
        
        if not candles:
            return jsonify({
                'success': False,
                'error': 'Khong the lay du lieu. Vui long kiem tra ten cap tien te hoac ket noi internet.'
            }), 400
        
        # Phân tích tín hiệu
        signals = engine.analyze_candles(candles)
        
        # Chuyển đổi signals sang dict
        signals_data = []
        for signal in signals:
            signals_data.append({
                'type': signal.signal_type,
                'entry_price': round(signal.entry_price, 2),
                'stop_loss': round(signal.stop_loss, 2),
                'take_profit': round(signal.take_profit, 2),
                'risk_reward_ratio': round(signal.risk_reward_ratio, 2),
                'fvg_low': round(signal.fvg_low, 2) if signal.fvg_low else None,
                'fvg_high': round(signal.fvg_high, 2) if signal.fvg_high else None,
                'order_block_low': round(signal.order_block_low, 2) if signal.order_block_low else None,
                'order_block_high': round(signal.order_block_high, 2) if signal.order_block_high else None,
                'liquidity_sweep_level': round(signal.liquidity_sweep_level, 2) if signal.liquidity_sweep_level else None,
                'candle_index': signal.candle_index
            })
        
        # Thống kê
        long_count = sum(1 for s in signals if s.signal_type == 'LONG')
        short_count = sum(1 for s in signals if s.signal_type == 'SHORT')
        
        return jsonify({
            'success': True,
            'symbol': symbol,
            'current_price': round(candles[-1].close, 2),
            'candles_count': len(candles),
            'signals': signals_data,
            'statistics': {
                'total': len(signals),
                'long': long_count,
                'short': short_count
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Loi: {str(e)}'
        }), 500


@app.route('/api/symbols', methods=['GET'])
def get_popular_symbols():
    """Trả về danh sách các cặp tiền tệ phổ biến"""
    popular_symbols = [
        'BTCUSDT', 'ETHUSDT', 'BNBUSDT', 'SOLUSDT', 'ADAUSDT',
        'XRPUSDT', 'DOGEUSDT', 'DOTUSDT', 'MATICUSDT', 'AVAXUSDT',
        'LINKUSDT', 'UNIUSDT', 'LTCUSDT', 'ATOMUSDT', 'ETCUSDT'
    ]
    return jsonify({'symbols': popular_symbols})


if __name__ == '__main__':
    # Lấy port từ environment variable (Replit cung cấp) hoặc dùng 5000 làm mặc định
    port = int(os.environ.get('PORT', 5000))
    # Chạy trên tất cả interfaces để có thể truy cập từ điện thoại
    app.run(host='0.0.0.0', port=port, debug=False)
