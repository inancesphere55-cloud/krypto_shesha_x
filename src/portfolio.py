import os
import pandas as pd
from datetime import datetime

def run_portfolio_engine():
    print("\n⚡ RUNNING PORTFOLIO ARCHITECTURE GENERATION LAYER...\n")

    # --- CONFIGURATION & HYPERPARAMETERS ---
    starting_capital = 15000.0
    capital = starting_capital
    fee_rate = 0.0004  # 0.04% taker fee
    allocation_fraction = 0.30  # Allocate 30% of AVAILABLE capital per position
    
    symbols = ["BTC/USDT", "ETH/USDT", "SOL/USDT"]
    
    # Map symbols to their generated execution files
    file_mapping = {
        "BTC/USDT": "data/btc_usdt_1h_execution.csv",
        "ETH/USDT": "data/eth_usdt_1h_execution.csv",
        "SOL/USDT": "data/sol_usdt_1h_execution.csv"
    }

    # --- LOAD AND ALIGN DATA CHRONOLOGICALLY ---
    all_signals = []

    for symbol in symbols:
        file_path = file_mapping[symbol]
        if not os.path.exists(file_path):
            print(f"⚠️ Warning: Missing execution data for {symbol} at {file_path}. Skipping.")
            continue
            
        print(f"⚙️ Injecting Guarded Engine for Matrix: [ {symbol} ]")
        df = pd.read_csv(file_path)
        
        # Ensure timestamp is parsed properly
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Filter for rows that actually contain actionable BUY or SELL signals
        actions_df = df[df['Action'].isin(['BUY', 'SELL'])].copy()
        actions_df['symbol'] = symbol
        
        all_signals.append(actions_df)

    if not all_signals:
        print("❌ Error: No execution signals found in data/ directory. Run your backtester scripts first.")
        return

    # Combine all signals from all assets and sort them strictly by timestamp
    timeline = pd.concat(all_signals).sort_values(by='timestamp').reset_index(drop=True)

    print(f"\n📈 INITIALIZING UNIFIED PORTFOLIO METRICS DASHBOARD...")
    print(f"💰 Global Account Pool Allocation: ${capital:.2f} USDT")
    print(f"🔄 Scanning consolidated timeline ({len(timeline)} execution blocks mapped)...\n")

    # --- TRANSACTION SIMULATION STATE DECK ---
    active_positions = {}
    trade_count = 0
    winning_trades = 0
    total_pnl_accumulated = 0.0

    # --- CHRONOLOGICAL TIMELINE SIMULATION LOOP ---
    for _, row in timeline.iterrows():
        t_stamp = row['timestamp'].strftime("%Y-%m-%d %H:%M:%S")
        sym = row['symbol']
        act = row['Action']
        price = float(row['close'])

        # --- PROCESS BUY SIGNAL ---
        if act == 'BUY' and sym not in active_positions:
            # Calculate allocation based on dynamic current available capital
            allocation_cap = capital * allocation_fraction
            
            if capital >= allocation_cap and allocation_cap > 10.0: # Minimum trade floor size $10
                fee = allocation_cap * fee_rate
                
                # FIX: Deduct full allocated cash block from available vault balance immediately
                capital -= allocation_cap
                
                # Exact position units acquired after accounting for entry slippage/fees
                pos_size = (allocation_cap - fee) / price
                
                active_positions[sym] = {
                    'size': pos_size,
                    'entry_price': price,
                    'allocated_funds': allocation_cap
                }
                trade_count += 1
                print(f"🟩 [{t_stamp}] PORTFOLIO BUY  | {sym:<9} at ${price:<10.2f} | Balance Remaining: ${capital:.2f}")

        # --- PROCESS SELL SIGNAL ---
        elif act == 'SELL' and sym in active_positions:
            pos = active_positions[sym]
            
            # Liquidate absolute units at current market value
            gross_return = pos['size'] * price
            fee = gross_return * fee_rate
            final_return = gross_return - fee
            
            # Net performance metrics math
            pnl = final_return - pos['allocated_funds']
            pnl_pct = ((price - pos['entry_price']) / pos['entry_price']) * 100
            
            # FIX: Add the complete liquidated value back into the liquid cash pool
            capital += final_return
            total_pnl_accumulated += pnl
            
            if pnl > 0:
                winning_trades += 1
                
            print(f"🟥 [{t_stamp}] PORTFOLIO SELL | {sym:<9} at ${price:<10.2f} | P&L: ${pnl:<7.2f} ({pnl_pct:.2f}%) | Total Account Pool: ${capital:.2f}")
            
            # Remove from tracking deck
            del active_positions[sym]

    # --- HANDLE UNREALIZED OPEN CONTEXTS FOR FINAL ARCHIVE VALUATIONS ---
    unrealized_value = 0.0
    for sym, pos in active_positions.items():
        # Evaluate current inventory holding at their last indexed closing price
        last_recorded_price = timeline[timeline['symbol'] == sym]['close'].iloc[-1]
        unrealized_value += pos['size'] * last_recorded_price

    final_portfolio_value = capital + unrealized_value
    global_net_pnl = final_portfolio_value - starting_capital
    global_pnl_pct = (global_net_pnl / starting_capital) * 100
    win_rate = (winning_trades / trade_count * 100) if trade_count > 0 else 0.0

    # --- METRICS COMPILATION AUDIT PRINT ---
    print("\n👑 KRYPTO SHESHA MULTI-ASSET PORTFOLIO FINAL REPORT:")
    print("-" * 65)
    print(f"💵 Total Starting Capital Pool : ${starting_capital:.2f} USDT")
    print(f"💵 Cash Remaining in Vault     : ${capital:.2f} USDT")
    print(f"📦 Open Inventory Value        : ${unrealized_value:.2f} USDT")
    print(f"📊 Consolidated Ending Value   : ${final_portfolio_value:.2f} USDT")
    print(f"📈 Global Portfolio Net P&L    : ${global_net_pnl:.2f} USDT ({global_pnl_pct:.2f}%)")
    print(f"🔄 Multi-Asset Allocations     : {trade_count} trades processed")
    print(f"🎯 Aggregated Strategy Win Rate: {win_rate:.2f}% ({winning_trades}/{trade_count} wins)")
    print("-" * 65)

if __name__ == "__main__":
    run_portfolio_engine()