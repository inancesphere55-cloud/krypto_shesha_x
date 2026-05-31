import pandas as pd
import numpy as np
import os
from indicators import apply_moving_averages, apply_bollinger_bands, apply_rsi, apply_atr
from filters import apply_macro_trend_filter
from strategy import generate_signals
from signals import compile_execution_states

def process_entire_portfolio(symbols=['BTC/USDT', 'ETH/USDT', 'SOL/USDT']):
    """
    Automates the entire execution pipeline across all portfolio assets.
    Ensures data compliance before passing structures to sub-modules.
    """
    print("\n⚡ RUNNING PORTFOLIO ARCHITECTURE GENERATION LAYER...")
    
    for symbol in symbols:
        slug = symbol.replace('/', '_').lower()
        print(f"\n⚙️ Processing Matrix: [ {symbol.upper()} ]")
        
        # 1. Load raw historical streams
        raw_path = f"data/{slug}_1h_sample.csv"
        if not os.path.exists(raw_path):
            print(f"⚠️ Data missing for {symbol}. Skipping asset.")
            continue
        df = pd.read_csv(raw_path)
        
        # 2. Compute Indicators
        df = apply_moving_averages(df)
        df = apply_bollinger_bands(df)
        df = apply_rsi(df)
        df = apply_atr(df)
        
        # Save temporary processed file
        proc_path = f"data/{slug}_1h_processed.csv"
        df.to_csv(proc_path, index=False)
        
        # 3. Inject Strategy Logic with 0.9% Safeguard
        df = generate_signals(df, atr_multiplier=3.2, breakeven_trigger=0.009)
        
        # --- FIXED INGESTION GUARD FOR FILTER.PY RESAMPLING ---
        # Explicitly force datetime formatting on the column
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # 4. Process Through 4-Hour Macro Trend Gatekeeper
        df = apply_macro_trend_filter(df)
        
        # Ensure timestamp column and proper sorting are preserved post-filter
        if 'timestamp' not in df.columns:
            df.reset_index(inplace=True)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Save signal logs safely
        sig_path = f"data/{slug}_1h_signals.csv"
        df.to_csv(sig_path, index=False)
        
        # 5. Compile Clean Execution Matrices (Deduplicate)
        df = compile_execution_states(df)
        
        # Save final backtest data structure
        exec_path = f"data/{slug}_1h_execution.csv"
        df.to_csv(exec_path, index=False)
        print(f"✅ Full pipeline successfully compiled for {symbol} -> {exec_path}")

def run_portfolio_backtest(symbols=['BTC/USDT', 'ETH/USDT', 'SOL/USDT'], global_capital=15000.0, fee_rate=0.0004):
    """
    Simulates a unified multi-asset portfolio backtest using chronological events.
    """
    print(f"\n📈 INITIALIZING UNIFIED PORTFOLIO METRICS DASHBOARD...")
    print(f"💰 Global Account Pool Allocation: ${global_capital:.2f} USDT")
    
    asset_data = {}
    for symbol in symbols:
        slug = symbol.replace('/', '_').lower()
        path = f"data/{slug}_1h_execution.csv"
        if os.path.exists(path):
            df = pd.read_csv(path)
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            asset_data[symbol] = df
            
    if not asset_data:
        print("❌ Error: No clean execution arrays found. Pipeline process failed.")
        return

    # Consolidate all asset triggers into a chronological timeline
    master_timeline = []
    for symbol, df in asset_data.items():
        for idx, row in df.iterrows():
            if row['Action'] != 'HOLD':
                master_timeline.append({
                    'timestamp': row['timestamp'],
                    'symbol': symbol,
                    'action': row['Action'],
                    'price': row['close']
                })
                
    master_timeline = sorted(master_timeline, key=lambda x: x['timestamp'])
    
    capital = global_capital
    active_positions = {} 
    trade_count = 0
    winning_trades = 0
    
    print(f"🔄 Scanning consolidated timeline ({len(master_timeline)} execution blocks mapped)...")
    
    for event in master_timeline:
        sym = event['symbol']
        act = event['action']
        price = event['price']
        t_stamp = event['timestamp']
        
        # Max 30% sizing per position based on rolling capital pool
        allocation_cap = capital * 0.30 
        
        if act == 'BUY' and sym not in active_positions:
            if capital >= allocation_cap:
                fee = allocation_cap * fee_rate
                capital -= fee
                pos_size = (allocation_cap - fee) / price
                active_positions[sym] = {
                    'size': pos_size,
                    'entry_price': price,
                    'allocated_funds': allocation_cap
                }
                trade_count += 1
                print(f"🟩 [{t_stamp}] PORTFOLIO BUY | {sym} at ${price:.2f} | Balance Available: ${capital:.2f}")
                
        elif act == 'SELL' and sym in active_positions:
            pos = active_positions[sym]
            gross_return = pos['size'] * price
            fee = gross_return * fee_rate
            final_return = gross_return - fee
            
            pnl = final_return - pos['allocated_funds']
            pnl_pct = ((price - pos['entry_price']) / pos['entry_price']) * 100
            
            capital += final_return
            if pnl > 0:
                winning_trades += 1
                
            del active_positions[sym]
            print(f"🟥 [{t_stamp}] PORTFOLIO SELL | {sym} at ${price:.2f} | P&L: ${pnl:.2f} ({pnl_pct:.2f}%) | Total Account Pool: ${capital:.2f}")

    net_profit = capital - global_capital
    profit_pct = (net_profit / global_capital) * 100
    win_rate = (winning_trades / trade_count * 100) if trade_count > 0 else 0.0
    
    print("\n👑 KRYPTO SHESHA MULTI-ASSET PORTFOLIO FINAL REPORT:")
    print("-----------------------------------------------------------------")
    print(f"💵 Total Starting Capital Pool : ${global_capital:.2f} USDT")
    print(f"💵 Consolidated Ending Value   : ${capital:.2f} USDT")
    print(f"📊 Global Portfolio Net P&L    : ${net_profit:.2f} USDT ({profit_pct:.2f}%)")
    print(f"🔄 Multi-Asset Allocations     : {trade_count} trades processed")
    print(f"🎯 Aggregated Strategy Win Rate: {win_rate:.2f}% ({winning_trades}/{trade_count} wins)")
    print("-----------------------------------------------------------------")

if __name__ == "__main__":
    process_entire_portfolio()
    run_portfolio_backtest()