import pandas as pd
import numpy as np
import os

def load_local_data(filepath="data/btc_usdt_1h_sample.csv"):
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"❌ Error: Could not find {filepath}. Run ingestion.py first!")
    return pd.read_csv(filepath)

def apply_moving_averages(df):
    df['SMA_3'] = df['close'].rolling(window=3).mean()
    df['SMA_5'] = df['close'].rolling(window=5).mean()
    return df

def apply_bollinger_bands(df, window=20, std_dev=2):
    df['BB_Middle'] = df['close'].rolling(window=window).mean()
    bb_std = df['close'].rolling(window=window).std()
    df['BB_Upper'] = df['BB_Middle'] + (bb_std * std_dev)
    df['BB_Lower'] = df['BB_Middle'] - (bb_std * std_dev)
    return df

def apply_rsi(df, window=14):
    delta = df['close'].diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.ewm(com=window - 1, adjust=False).mean()
    avg_loss = loss.ewm(com=window - 1, adjust=False).mean()
    rs = avg_gain / avg_loss
    df['RSI'] = 100 - (100 / (1 + rs))
    return df

def apply_atr(df, window=14):
    """
    TSK-012: Calculates the Average True Range (ATR) to measure market volatility.
    This will power our dynamic trailing stop-loss.
    """
    high_low = df['high'] - df['low']
    high_close = np.abs(df['high'] - df['close'].shift())
    low_close = np.abs(df['low'] - df['close'].shift())
    
    ranges = pd.concat([high_low, high_close, low_close], axis=1)
    true_range = np.max(ranges, axis=1)
    
    # Calculate the smoothed ATR
    df['ATR'] = true_range.rolling(window=window).mean()
    return df

def export_processed_data(df, output_path="data/btc_usdt_1h_processed.csv"):
    df.to_csv(output_path, index=False)
    print(f"💾 SUCCESS: Processed dataset saved to {output_path}")

if __name__ == "__main__":
    print("🚀 Booting KRYPTO SHESHA Advanced Math Engine...")
    try:
        market_data = load_local_data()
        
        print("🧮 Calculating SMA, Bollinger Bands, RSI, and ATR...")
        df = apply_moving_averages(market_data)
        df = apply_bollinger_bands(df)
        df = apply_rsi(df)
        df = apply_atr(df) # <-- New ATR function executed here
        
        clean_df = df.dropna()
        print("\n📊 DATASET WITH VOLATILITY METRICS (ATR):")
        if not clean_df.empty:
            print(clean_df[['timestamp', 'close', 'RSI', 'ATR']].tail(5))
            
        export_processed_data(df)
    except Exception as e:
        print(f"❌ Execution Error: {e}")