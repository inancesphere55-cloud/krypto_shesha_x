import pandas as pd
import os

def load_execution_matrix(filepath="data/btc_usdt_1h_execution.csv"):
    """Loads the compiled execution matrix data."""
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"❌ Error: {filepath} missing. Run signals.py first!")
    return pd.read_csv(filepath)

def run_backtest(df, initial_capital=5000.0, fee_rate=0.0004):
    """
    Simulates trades based on action signals and tracks account performance.
    fee_rate: 0.04% is standard Binance VIP 0 taker fee for futures.
    """
    print(f"💰 Initializing Backtest Engine with ${initial_capital} USDT...")
    
    capital = initial_capital
    position_size = 0.0
    entry_price = 0.0
    in_position = False
    
    trade_count = 0
    winning_trades = 0
    
    for i in range(len(df)):
        action = df.loc[i, 'Action']
        price = df.loc[i, 'close']
        timestamp = df.loc[i, 'timestamp']
        
        if action == 'BUY' and not in_position:
            # Enter Long Position: Use all available capital minus entry fee
            fee = capital * fee_rate
            capital -= fee
            position_size = capital / price
            entry_price = price
            in_position = True
            trade_count += 1
            print(f"🟩 BUY Trade #{trade_count} | Entry Price: ${price:.2f} | Fee Paid: ${fee:.2f} | Balance: ${capital:.2f}")
            
        elif action == 'SELL' and in_position:
            # Exit Long Position: Liquidate asset for cash minus exit fee
            gross_return = position_size * price
            fee = gross_return * fee_rate
            capital = gross_return - fee
            
            # Performance stats
            pnl = capital - (position_size * entry_price)
            pnl_pct = ((price - entry_price) / entry_price) * 100
            
            if pnl > 0:
                winning_trades += 1
                
            in_position = False
            print(f"🟥 SELL Trade #{trade_count} | Exit Price: ${price:.2f} | P&L: ${pnl:.2f} ({pnl_pct:.2f}%) | Fee Paid: ${fee:.2f} | Balance: ${capital:.2f}")
            position_size = 0.0
            entry_price = 0.0

    # If still in a trade at the end of the data, liquidate at final price to close backtest
    if in_position:
        final_price = df.iloc[-1]['close']
        gross_return = position_size * final_price
        fee = gross_return * fee_rate
        capital = gross_return - fee
        pnl = capital - (position_size * entry_price)
        pnl_pct = ((final_price - entry_price) / entry_price) * 100
        if pnl > 0:
            winning_trades += 1
        print(f"⚠️ FORCE CLOSE | End of Data at ${final_price:.2f} | P&L: ${pnl:.2f} ({pnl_pct:.2f}%) | Balance: ${capital:.2f}")

    # Calculate metrics
    net_profit = capital - initial_capital
    profit_pct = (net_profit / initial_capital) * 100
    win_rate = (winning_trades / trade_count * 100) if trade_count > 0 else 0.0
    
    print("\n📈 FINAL BACKTEST PERFORMANCE REPORT:")
    print(f"----------------------------------------")
    print(f"💵 Starting Capital : ${initial_capital:.2f} USDT")
    print(f"💵 Ending Capital   : ${capital:.2f} USDT")
    print(f"📊 Net Performance  : ${net_profit:.2f} USDT ({profit_pct:.2f}%)")
    print(f"🔄 Total Executions : {trade_count} positions opened")
    print(f"🎯 Strategy Win Rate: {win_rate:.2f}% ({winning_trades}/{trade_count} wins)")
    print(f"----------------------------------------")

if __name__ == "__main__":
    print("🚀 Booting KRYPTO SHESHA Backtesting Core...")
    try:
        execution_data = load_execution_matrix()
        run_backtest(execution_data)
    except Exception as e:
        print(f"❌ Backtest Engine Failure: {e}")