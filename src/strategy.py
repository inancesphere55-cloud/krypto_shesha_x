import pandas as pd
import os

def load_processed_data(filepath="data/btc_usdt_1h_processed.csv"):
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"❌ Error: {filepath} missing. Run indicators.py first!")
    return pd.read_csv(filepath)

def generate_signals(df, atr_multiplier=3.2, breakeven_trigger=0.01):
    """
    Applies entry confluence, volume verification, ATR trailing stops,
    and a Breakeven Safeguard once price hits the trigger threshold (e.g., 1%).
    """
    print(f"🧠 Injecting Guarded Engine (ATR: {atr_multiplier}x | Breakeven: {breakeven_trigger*100}%)...")
    
    df['Volume_MA10'] = df['volume'].rolling(window=10).mean()
    df['Signal'] = 'HOLD'
    df['Trailing_Stop'] = 0.0 
    
    in_position = False
    entry_price = 0.0
    highest_price = 0.0
    trailing_stop = 0.0
    breakeven_active = False
    
    for i in range(1, len(df)):
        if pd.isna(df.loc[i, 'SMA_3']) or pd.isna(df.loc[i, 'ATR']):
            continue
            
        current_close = df.loc[i, 'close']
        current_sma3 = df.loc[i, 'SMA_3']
        current_sma5 = df.loc[i, 'SMA_5']
        prev_sma3 = df.loc[i-1, 'SMA_3']
        prev_sma5 = df.loc[i-1, 'SMA_5']
        current_rsi = df.loc[i, 'RSI']
        bb_middle = df.loc[i, 'BB_Middle']
        current_atr = df.loc[i, 'ATR']
        current_volume = df.loc[i, 'volume']
        volume_ma = df.loc[i, 'Volume_MA10']
        
        # --- ENTRY CONFLUENCE PHASE ---
        if not in_position:
            ma_crossover = prev_sma3 <= prev_sma5 and current_sma3 > current_sma5
            value_zone = current_close <= (bb_middle * 1.002)
            momentum_velocity = 45 < current_rsi < 65
            volume_confirmed = current_volume > volume_ma
            
            if ma_crossover and value_zone and momentum_velocity and volume_confirmed:
                df.loc[i, 'Signal'] = 'BUY'
                in_position = True
                entry_price = current_close
                highest_price = current_close
                trailing_stop = highest_price - (current_atr * atr_multiplier)
                breakeven_active = False
                
        # --- PROTECTION RUNTIME PHASE ---
        else:
            if current_close > highest_price:
                highest_price = current_close
            
            # Check if profit threshold has crossed the breakeven barrier
            if not breakeven_active and ((highest_price - entry_price) / entry_price) >= breakeven_trigger:
                breakeven_active = True
                print(f"🛡️ Safeguard Activated for trade entry at ${entry_price:.2f}")
            
            # Compute base trailing stop
            new_stop = highest_price - (current_atr * atr_multiplier)
            
            # If breakeven is active, stop cannot drop below entry price + estimated slip/fee (0.15%)
            if breakeven_active:
                floor_price = entry_price * 1.0015
                if new_stop < floor_price:
                    new_stop = floor_price
            
            if new_stop > trailing_stop:
                trailing_stop = new_stop
                
            df.loc[i, 'Trailing_Stop'] = trailing_stop
            
            # Liquidation check
            if current_close < trailing_stop:
                df.loc[i, 'Signal'] = 'SELL'
                in_position = False
                entry_price = 0.0
                highest_price = 0.0
                trailing_stop = 0.0
                breakeven_active = False
                
    return df

def save_signals(df, output_path="data/btc_usdt_1h_signals.csv"):
    df.to_csv(output_path, index=False)
    print(f"💾 SUCCESS: Safeguard execution matrix mapped to {output_path}")

if __name__ == "__main__":
    print("🚀 Booting KRYPTO SHESHA Optimized Strategy Engine...")
    try:
        data = load_processed_data()
        # Initializing with a 1.2% profit trigger threshold to secure positions early
        analyzed_data = generate_signals(data, atr_multiplier=3.2, breakeven_trigger=0.009)
        
        actions_df = analyzed_data[analyzed_data['Signal'] != 'HOLD']
        print(f"🎯 Captured {len(actions_df)} high-probability execution events.")
        save_signals(analyzed_data)
    except Exception as e:
        print(f"❌ Strategy Failure: {e}")