"""Risk Manager for trading operations"""
import os
from typing import Dict, Optional
from datetime import datetime, timedelta
from pydantic import BaseModel

class RiskConfig(BaseModel):
    max_position_size: float = 0.5  # Max 50% of portfolio per trade
    max_daily_trades: int = 10  # Max 10 trades per day
    max_drawdown_percent: float = 5.0  # Max 5% drawdown
    confidence_threshold: float = 70.0  # Min 70% confidence
    default_stop_loss_percent: float = 5.0  # 5% stop loss
    default_take_profit_percent: float = 10.0  # 10% take profit
    emergency_stop_drawdown: float = 10.0  # Emergency stop at 10% drawdown

class TradeRisk(BaseModel):
    can_trade: bool
    reason: str
    suggested_quantity: float
    stop_loss: float
    take_profit: float
    risk_score: float  # 0-100

class RiskManager:
    def __init__(self):
        self.config = RiskConfig(
            max_position_size=float(os.getenv("MAX_POSITION_SIZE", "0.5")),
            max_daily_trades=int(os.getenv("MAX_DAILY_TRADES", "10")),
            max_drawdown_percent=float(os.getenv("MAX_DRAWDOWN_PERCENT", "5.0")),
            confidence_threshold=float(os.getenv("CONFIDENCE_THRESHOLD", "70.0")),
            default_stop_loss_percent=float(os.getenv("DEFAULT_STOP_LOSS_PERCENT", "5.0")),
            default_take_profit_percent=float(os.getenv("DEFAULT_TAKE_PROFIT_PERCENT", "10.0")),
            emergency_stop_drawdown=float(os.getenv("EMERGENCY_STOP_DRAWDOWN", "10.0"))
        )
        
        self.daily_trades = []
        self.total_balance = 10000.0  # Starting balance (USDT)
        self.peak_balance = 10000.0
        self.current_drawdown = 0.0
        self.use_paper_trading = True  # Default to paper trading
    
    def evaluate_trade(self, symbol: str, action: str, confidence: float, 
                     current_price: float, portfolio_value: float) -> TradeRisk:
        """Evaluate if a trade is safe to execute"""
        
        # Check confidence threshold
        if confidence < self.config.confidence_threshold:
            return TradeRisk(
                can_trade=False,
                reason=f"Confidence {confidence}% below threshold {self.config.confidence_threshold}%",
                suggested_quantity=0,
                stop_loss=0,
                take_profit=0,
                risk_score=confidence
            )
        
        # Check daily trade limit
        if len(self._get_trades_today()) >= self.config.max_daily_trades:
            return TradeRisk(
                can_trade=False,
                reason=f"Daily trade limit reached ({self.config.max_daily_trades})",
                suggested_quantity=0,
                stop_loss=0,
                take_profit=0,
                risk_score=0
            )
        
        # Check drawdown
        if self.current_drawdown >= self.config.emergency_stop_drawdown:
            return TradeRisk(
                can_trade=False,
                reason=f"Emergency stop: Drawdown {self.current_drawdown}% exceeds limit {self.config.emergency_stop_drawdown}%",
                suggested_quantity=0,
                stop_loss=0,
                take_profit=0,
                risk_score=0
            )
        
        # Calculate position size
        max_position_value = portfolio_value * self.config.max_position_size
        suggested_quantity = max_position_value / current_price
        
        # Calculate stop loss and take profit
        if action == "BUY":
            stop_loss = current_price * (1 - self.config.default_stop_loss_percent / 100)
            take_profit = current_price * (1 + self.config.default_take_profit_percent / 100)
        else:  # SELL
            stop_loss = current_price * (1 + self.config.default_stop_loss_percent / 100)
            take_profit = current_price * (1 - self.config.default_take_profit_percent / 100)
        
        # Calculate risk score
        risk_score = self._calculate_risk_score(confidence, self.current_drawdown)
        
        return TradeRisk(
            can_trade=True,
            reason="Trade approved",
            suggested_quantity=suggested_quantity,
            stop_loss=stop_loss,
            take_profit=take_profit,
            risk_score=risk_score
        )
    
    def _calculate_risk_score(self, confidence: float, drawdown: float) -> float:
        """Calculate overall risk score (0-100, higher is safer)"""
        base_score = confidence
        
        # Reduce score based on drawdown
        drawdown_penalty = drawdown * 2  # 1% drawdown = 2 points penalty
        risk_score = max(0, base_score - drawdown_penalty)
        
        return min(100, risk_score)
    
    def _get_trades_today(self) -> list:
        """Get trades executed today"""
        today = datetime.now().date()
        return [trade for trade in self.daily_trades if trade["date"] == today]
    
    def record_trade(self, symbol: str, action: str, quantity: float, price: float):
        """Record a trade for tracking"""
        self.daily_trades.append({
            "date": datetime.now().date(),
            "symbol": symbol,
            "action": action,
            "quantity": quantity,
            "price": price,
            "timestamp": datetime.now()
        })
    
    def update_balance(self, new_balance: float):
        """Update portfolio balance and calculate drawdown"""
        self.total_balance = new_balance
        
        if new_balance > self.peak_balance:
            self.peak_balance = new_balance
        
        self.current_drawdown = ((self.peak_balance - new_balance) / self.peak_balance) * 100
    
    def get_risk_metrics(self) -> Dict:
        """Get current risk metrics"""
        # In paper trading mode, use default balance
        if self.use_paper_trading and self.total_balance == 0:
            self.total_balance = 10000.0
            self.peak_balance = 10000.0
            self.current_drawdown = 0.0
        
        return {
            "total_balance": self.total_balance,
            "peak_balance": self.peak_balance,
            "current_drawdown": self.current_drawdown,
            "daily_trades_count": len(self._get_trades_today()),
            "max_daily_trades": self.config.max_daily_trades,
            "risk_status": "SAFE" if self.current_drawdown < self.config.emergency_stop_drawdown else "EMERGENCY"
        }

# Singleton instance
risk_manager = RiskManager()
