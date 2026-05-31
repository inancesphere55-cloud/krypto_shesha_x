import ccxt
import pandas as pd
import os

def fetch_multi_asset_data(symbols=['BTC/USDT', 'ETH/USDT', 'SOL/USDT'], limit=1000):
    """
    Connects to Binance Demo Exchange and extracts historical candle streams
    for a list of designated assets.
    """
    print("🚀 Connecting KRYPTO SHESHA Multi-Asset Pipeline to Binance...")
    
    # Initialize connection using the CCXT Binance testnet environment
    bot = ccxt.binance({
        'enableRateLimit': True,
        'options': {'defaultType': 'future'}
    })
    bot.set_sandbox_mode(True)
    
    os.makedirs("data", exist_ok=True)
    
    for symbol in symbols:
        file_slug = symbol.replace('/', '_').lower()
        print(f"📥 Fetching 1h candle stream for {symbol}...")
        
        try:
            ohlcv = bot.fetch_ohlcv(symbol, timeframe="1h", limit=limit)
            
            df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            
            output_path = f"data/{file_slug}_1h_sample.csv"
            df.to_csv(output_path, index=False)
            print(f"💾 Saved {len(df)} rows to -> {output_path}")
            
        except Exception as e:
            print(f"❌ Failed to fetch data for {symbol}: {e}")

if __name__ == "__main__":
    fetch_multi_asset_data()