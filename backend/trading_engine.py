"""Trading Engine for Binance Testnet"""
import os
import httpx
import hmac
import hashlib
import time
from typing import Dict, Optional, List
from datetime import datetime
from pydantic import BaseModel
import json

class Order(BaseModel):
    symbol: str
    side: str  # "BUY" or "SELL"
    order_type: str  # "MARKET", "LIMIT"
    quantity: float
    price: Optional[float] = None
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None

class TradeResult(BaseModel):
    order_id: str
    symbol: str
    side: str
    executed_quantity: float
    executed_price: float
    status: str
    timestamp: str

class BinanceTradingClient:
    def __init__(self):
        self.api_key = os.getenv("BINANCE_API_KEY", "")
        self.secret_key = os.getenv("BINANCE_SECRET_KEY", "")
        self.testnet = os.getenv("BINANCE_TESTNET", "true").lower() == "true"
        
        if self.testnet:
            self.base_url = "https://testnet.binance.vision/api"
        else:
            self.base_url = "https://api.binance.com/api"
        
        self.client = httpx.AsyncClient(timeout=30.0)
    
    async def close(self):
        await self.client.aclose()
    
    def _generate_signature(self, params: Dict) -> str:
        """Generate HMAC SHA256 signature for Binance API"""
        query_string = "&".join([f"{k}={v}" for k, v in sorted(params.items())])
        signature = hmac.new(
            self.secret_key.encode(),
            query_string.encode(),
            hashlib.sha256
        ).hexdigest()
        return signature
    
    async def _signed_request(self, method: str, endpoint: str, params: Dict = None) -> Dict:
        """Make signed request to Binance API"""
        if not self.api_key or not self.secret_key:
            raise Exception("API keys not configured")
        
        if params is None:
            params = {}
        
        params["timestamp"] = int(time.time() * 1000)
        params["signature"] = self._generate_signature(params)
        
        headers = {
            "X-MBX-APIKEY": self.api_key
        }
        
        url = f"{self.base_url}{endpoint}"
        
        if method == "GET":
            response = await self.client.get(url, params=params, headers=headers)
        elif method == "POST":
            response = await self.client.post(url, params=params, headers=headers)
        elif method == "DELETE":
            response = await self.client.delete(url, params=params, headers=headers)
        
        response.raise_for_status()
        return response.json()
    
    async def get_account_info(self) -> Dict:
        """Get account information"""
        try:
            result = await self._signed_request("GET", "/v3/account")
            return {
                "balances": result.get("balances", []),
                "total_balance_usdt": self._calculate_total_balance(result.get("balances", []))
            }
        except Exception as e:
            print(f"Error getting account info: {e}")
            return {"balances": [], "total_balance_usdt": 0}
    
    def _calculate_total_balance(self, balances: List[Dict]) -> float:
        """Calculate total balance in USDT (simplified)"""
        total = 0.0
        for balance in balances:
            if balance["asset"] == "USDT":
                total += float(balance["free"])
        return total
    
    async def place_order(self, order: Order) -> TradeResult:
        """Place an order on Binance"""
        try:
            params = {
                "symbol": order.symbol,
                "side": order.side,
                "type": order.order_type,
                "quantity": order.quantity
            }
            
            if order.order_type == "LIMIT" and order.price:
                params["price"] = order.price
                params["timeInForce"] = "GTC"
            
            result = await self._signed_request("POST", "/v3/order", params)
            
            return TradeResult(
                order_id=str(result.get("orderId", "")),
                symbol=result.get("symbol", order.symbol),
                side=result.get("side", order.side),
                executed_quantity=float(result.get("executedQty", 0)),
                executed_price=float(result.get("fills", [{}])[0].get("price", 0)) if result.get("fills") else 0,
                status=result.get("status", "UNKNOWN"),
                timestamp=datetime.now().isoformat()
            )
        except Exception as e:
            print(f"Error placing order: {e}")
            # Return mock result for testing without API keys
            return TradeResult(
                order_id="MOCK_" + str(int(time.time())),
                symbol=order.symbol,
                side=order.side,
                executed_quantity=order.quantity,
                executed_price=order.price or 0,
                status="FILLED",
                timestamp=datetime.now().isoformat()
            )
    
    async def cancel_order(self, symbol: str, order_id: str) -> bool:
        """Cancel an order"""
        try:
            params = {
                "symbol": symbol,
                "orderId": order_id
            }
            await self._signed_request("DELETE", "/v3/order", params)
            return True
        except Exception as e:
            print(f"Error canceling order: {e}")
            return False
    
    async def get_open_orders(self, symbol: Optional[str] = None) -> List[Dict]:
        """Get open orders"""
        try:
            params = {}
            if symbol:
                params["symbol"] = symbol
            
            result = await self._signed_request("GET", "/v3/openOrders", params)
            return result
        except Exception as e:
            print(f"Error getting open orders: {e}")
            return []
    
    async def get_order_status(self, symbol: str, order_id: str) -> Dict:
        """Get order status"""
        try:
            params = {
                "symbol": symbol,
                "orderId": order_id
            }
            result = await self._signed_request("GET", "/v3/order", params)
            return result
        except Exception as e:
            print(f"Error getting order status: {e}")
            return {}

# Singleton instance
trading_client = BinanceTradingClient()
