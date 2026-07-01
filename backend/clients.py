"""Shared clients for trading operations"""
import httpx
from datetime import datetime
from typing import Dict, List, Optional
from pydantic import BaseModel

class Recommendation(BaseModel):
    symbol: str
    action: str  # "BUY", "SELL", "HOLD"
    confidence: float  # 0-100
    reason: str
    target_price: Optional[float] = None
    stop_loss: Optional[float] = None
    position_size: float  # 0.1 to 1.0

class BinanceClient:
    def __init__(self):
        self.base_url = "https://api.binance.com/api/v3"
        self.client = httpx.AsyncClient(timeout=10.0)
    
    async def close(self):
        await self.client.aclose()
    
    async def get_ticker_price(self, symbol: str) -> Dict:
        """Get current price for a symbol"""
        try:
            response = await self.client.get(f"{self.base_url}/ticker/24hr", params={"symbol": symbol})
            response.raise_for_status()
            data = response.json()
            return {
                "symbol": data["symbol"],
                "price": float(data["lastPrice"]),
                "change_24h": float(data["priceChange"]),
                "change_percent_24h": float(data["priceChangePercent"]),
                "volume_24h": float(data["volume"]),
                "high_24h": float(data["highPrice"]),
                "low_24h": float(data["lowPrice"]),
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            print(f"Error fetching {symbol}: {e}")
            return None
    
    async def get_all_tickers(self) -> List[Dict]:
        """Get all ticker prices"""
        try:
            response = await self.client.get(f"{self.base_url}/ticker/24hr")
            response.raise_for_status()
            data = response.json()
            return [
                {
                    "symbol": item["symbol"],
                    "price": float(item["lastPrice"]),
                    "change_percent_24h": float(item["priceChangePercent"]),
                    "volume_24h": float(item["volume"])
                }
                for item in data if item["symbol"].endswith("USDT")
            ]
        except Exception as e:
            print(f"Error fetching all tickers: {e}")
            return []

class RecommendationEngine:
    def __init__(self):
        self.supported_symbols = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "ADAUSDT", "XRPUSDT", "DOGEUSDT", "DOTUSDT", "LINKUSDT"]
    
    def analyze_price(self, price_data: Dict) -> Recommendation:
        """Analyze price data and generate recommendation"""
        symbol = price_data["symbol"]
        change_percent = price_data["change_percent_24h"]
        price = price_data["price"]
        volume = price_data["volume_24h"]
        
        action = "HOLD"
        confidence = 50.0
        reason = "Neutral market conditions"
        target_price = None
        stop_loss = None
        position_size = 0.5
        
        if change_percent < -5.0:
            action = "BUY"
            confidence = 75.0
            reason = f"Price dropped {change_percent:.2f}% in 24h - potential oversold"
            target_price = price * 1.10
            stop_loss = price * 0.95
            position_size = 0.3
        elif change_percent < -3.0:
            action = "BUY"
            confidence = 60.0
            reason = f"Price dropped {change_percent:.2f}% - buying opportunity"
            target_price = price * 1.08
            stop_loss = price * 0.97
            position_size = 0.5
        elif change_percent > 5.0:
            action = "SELL"
            confidence = 70.0
            reason = f"Price gained {change_percent:.2f}% - take profit opportunity"
            target_price = price * 0.95
            stop_loss = price * 1.05
            position_size = 0.4
        elif change_percent > 3.0:
            action = "SELL"
            confidence = 55.0
            reason = f"Price gained {change_percent:.2f}% - consider taking profits"
            target_price = price * 0.97
            stop_loss = price * 1.03
            position_size = 0.6
        
        if volume > 1000000 and action in ["BUY", "SELL"]:
            confidence += 10
            reason += " with high volume confirmation"
        
        if abs(change_percent) > 8.0:
            position_size = 0.1
        elif abs(change_percent) > 5.0:
            position_size = 0.2
        
        return Recommendation(
            symbol=symbol,
            action=action,
            confidence=min(confidence, 100),
            reason=reason,
            target_price=target_price,
            stop_loss=stop_loss,
            position_size=position_size
        )

# Singleton instances
binance_client = BinanceClient()
recommendation_engine = RecommendationEngine()
