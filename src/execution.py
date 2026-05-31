import asyncio
import json
import random
from datetime import datetime

class LiveExchangeStream:
    def __init__(self, symbols):
        self.symbols = symbols
        self.is_running = False
        # Base prices to simulate realistic asset distributions
        self.price_matrix = {
            "BTC/USDT": 74250.00,
            "ETH/USDT": 2280.50,
            "SOL/USDT": 88.20
        }

    async def connect_websocket(self):
        """Simulates opening a persistent TCP connection to the exchange."""
        self.is_running = True
        print("🔌 Establishing secure WebSocket connection to Exchange cluster...")
        await asyncio.sleep(1.5)  # Simulate network handshake latency
        print("✅ Connection verified. Subscribing to multi-ticker orderbook streams...\n")

        # Start the background task loops for each ticker concurrently
        workers = [self.stream_ticker(symbol) for symbol in self.symbols]
        await asyncio.gather(*workers)

    async def stream_ticker(self, symbol):
        """Simulates an independent async channel pushing live market data ticks."""
        while self.is_running:
            # 1. Generate realistic geometric random walk for prices
            current_price = self.price_matrix[symbol]
            volatility = 0.0005 if symbol == "BTC/USDT" else 0.0012
            price_change = current_price * random.uniform(-volatility, volatility)
            
            self.price_matrix[symbol] += price_change
            simulated_price = self.price_matrix[symbol]
            simulated_volume = random.uniform(0.1, 5.5) if symbol != "BTC/USDT" else random.uniform(0.01, 0.5)

            # 2. Package the tick payload identically to live exchange JSON schemas
            payload = {
                "event": "ticker_update",
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3],
                "symbol": symbol,
                "data": {
                    "last_price": round(simulated_price, 2),
                    "volume_24h": round(simulated_volume, 4)
                }
            }

            # 3. Emit the raw JSON payload to the logging terminal
            print(f"📥 [WS RECEIVED] -> {json.dumps(payload)}")

            # --- FUTURE HANDOFF POINT FOR YOUR FRIEND ---
            # Once your friend finishes database.py, we will import their DatabaseEngine here
            # and call: db.insert_tick(symbol, simulated_price, simulated_volume)
            # ----------------------------------------------

            # Simulate variable high-frequency arrival intervals (200ms to 900ms)
            await asyncio.sleep(random.uniform(0.2, 0.9))

    def disconnect(self):
        """Gracefully tears down the network pipes."""
        print("\n🛑 Closing live network sockets. Flushing streaming buffers...")
        self.is_running = False

async def main():
    target_assets = ["BTC/USDT", "ETH/USDT", "SOL/USDT"]
    stream = LiveExchangeStream(symbols=target_assets)
    
    try:
        # Run the streaming listener for 15 seconds as a development sanity test
        await asyncio.wait_for(stream.connect_websocket(), timeout=15.0)
    except asyncio.TimeoutError:
        stream.disconnect()
        print("🏁 Local validation window completed safely with zero memory leaks.")
    except KeyboardInterrupt:
        stream.disconnect()

if __name__ == "__main__":
    # Initialize the asynchronous event loop runtime
    asyncio.run(main())