import pandas as pd
import os

def load_processed_data(filepath="data/btc_usdt_1h_signals.csv"):
    """Loads the dataset and explicitly verifies that it contains strategy signals."""
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"❌ Error: {filepath} missing. Run strategy.py first!")
    
    df = pd.read_csv(filepath)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    print(f"📋 Diagnostics: Loaded {filepath} successfully.")
    print(f"📊 Columns found in file: {list(df.columns)}")
    
    # Force add the column if it's somehow missing from a corrupted file run
    if 'Signal' not in df.columns:
        print("⚠️ Warning: 'Signal' column was missing! Injecting default 'HOLD' array.")
        df['Signal'] = 'HOLD'
        
    return df

def apply_macro_trend_filter(df):
    """
    Resamples data to construct a 4-hour macro trend regime.
    Protects columns to prevent pandas join drops.
    """
    print("📈 Extracting 4-Hour Macro Trend Regimes from candlestick matrices...")
    
    # 1. Isolate close price for resampling
    macro_df = df[['timestamp', 'close']].copy().set_index('timestamp')
    df_4h = macro_df['close'].resample('4h').last().dropna().to_frame(name='Macro_Close')
    
    # 2. Compute a 10-period SMA on the 4-hour bars
    df_4h['Macro_SMA'] = df_4h['Macro_Close'].rolling(window=10).mean()
    
    # 3. Determine the macro trend regime
    df_4h['Macro_Regime'] = 'BEARISH'
    df_4h.loc[df_4h['Macro_Close'] > df_4h['Macro_SMA'], 'Macro_Regime'] = 'BULLISH'
    
    # 4. Map the 4-hour trend directly back to the 1-hour dataframe rows
    df = df.set_index('timestamp')
    df = df.join(df_4h[['Macro_Regime']], how='left')
    df['Macro_Regime'] = df['Macro_Regime'].ffill().fillna('BEARISH')
    df = df.reset_index()
    
    # 5. Apply the Institutional Gatekeeper Rule
    print("🛡️ Applying institutional gatekeeper rules to strategy array...")
    df['Filtered_Signal'] = 'HOLD'
    
    for i in range(len(df)):
        current_signal = df.loc[i, 'Signal']
        current_regime = df.loc[i, 'Macro_Regime']
        
        # Only allow a BUY if the macro frame is bullish
        if current_signal == 'BUY' and current_regime == 'BULLISH':
            df.loc[i, 'Filtered_Signal'] = 'BUY'
        elif current_signal == 'SELL':
            df.loc[i, 'Filtered_Signal'] = 'SELL'
            
    df['Signal'] = df['Filtered_Signal']
    return df

def save_filtered_matrix(df, output_path="data/btc_usdt_1h_signals.csv"):
    df.to_csv(output_path, index=False)
    print(f"💾 SUCCESS: Macro-filtered signals committed to -> {output_path}")

if __name__ == "__main__":
    print("🚀 Booting KRYPTO SHESHA Multi-Timeframe Filter Matrix...")
    try:
        processed_data = load_processed_data()
        filtered_data = apply_macro_trend_filter(processed_data)
        save_filtered_matrix(filtered_data)
        print("\n📊 REGIME DISTRIBUTION SUMMARY:")
        print(filtered_data['Macro_Regime'].value_counts())
    except Exception as e:
        print(f"❌ Filter Execution Failure: {e}")