"""Auto Trader - Automated trading scheduler"""
import asyncio
import os
from datetime import datetime
from typing import Dict, List
import structlog

from trading_engine import trading_client, Order, TradeResult
from risk_manager import risk_manager
from clients import binance_client, recommendation_engine

logger = structlog.get_logger()

class AutoTrader:
    def __init__(self):
        self.enabled = False
        self.check_interval = int(os.getenv("CHECK_INTERVAL_MINUTES", "5"))
        self.running = False
        self.trade_history: List[Dict] = []
    
    async def start(self):
        """Start auto trading"""
        if self.running:
            logger.warning("auto_trader_already_running")
            return
        
        self.enabled = True
        self.running = True
        logger.info("auto_trader_started", interval_minutes=self.check_interval)
        
        while self.running and self.enabled:
            try:
                await self.run_trading_cycle()
                await asyncio.sleep(self.check_interval * 60)
            except Exception as e:
                logger.error("auto_trader_error", error=str(e))
                await asyncio.sleep(60)  # Wait 1 minute before retry
    
    async def stop(self):
        """Stop auto trading"""
        self.enabled = False
        self.running = False
        logger.info("auto_trader_stopped")
    
    async def run_trading_cycle(self):
        """Run one trading cycle"""
        logger.info("trading_cycle_started")
        
        try:
            # Get account info
            account_info = await trading_client.get_account_info()
            portfolio_value = account_info.get("total_balance_usdt", 10000.0)
            
            # Update risk manager balance
            risk_manager.update_balance(portfolio_value)
            
            # Get recommendations for all supported symbols
            recommendations = []
            for symbol in recommendation_engine.supported_symbols:
                price_data = await binance_client.get_ticker_price(symbol)
                if price_data:
                    recommendation = recommendation_engine.analyze_price(price_data)
                    recommendations.append({
                        "symbol": symbol,
                        "recommendation": recommendation,
                        "price": price_data["price"]
                    })
            
            # Process recommendations
            for rec in recommendations:
                await self.process_recommendation(rec, portfolio_value)
            
            logger.info("trading_cycle_completed", recommendations_processed=len(recommendations))
            
        except Exception as e:
            logger.error("trading_cycle_error", error=str(e))
    
    async def process_recommendation(self, rec: Dict, portfolio_value: float):
        """Process a single recommendation"""
        symbol = rec["symbol"]
        recommendation = rec["recommendation"]
        current_price = rec["price"]
        
        # Only process BUY/SELL signals
        if recommendation.action not in ["BUY", "SELL"]:
            return
        
        # Evaluate risk
        risk_evaluation = risk_manager.evaluate_trade(
            symbol=symbol,
            action=recommendation.action,
            confidence=recommendation.confidence,
            current_price=current_price,
            portfolio_value=portfolio_value
        )
        
        if not risk_evaluation.can_trade:
            logger.info("trade_rejected", symbol=symbol, reason=risk_evaluation.reason)
            return
        
        # Calculate quantity (round to 6 decimal places for crypto)
        quantity = round(risk_evaluation.suggested_quantity, 6)
        
        # Create order
        order = Order(
            symbol=symbol,
            side=recommendation.action,
            order_type="MARKET",
            quantity=quantity,
            stop_loss=risk_evaluation.stop_loss,
            take_profit=risk_evaluation.take_profit
        )
        
        # Execute order
        try:
            trade_result = await trading_client.place_order(order)
            
            # Record trade
            risk_manager.record_trade(
                symbol=symbol,
                action=recommendation.action,
                quantity=quantity,
                price=current_price
            )
            
            # Add to history
            self.trade_history.append({
                "timestamp": datetime.now().isoformat(),
                "symbol": symbol,
                "action": recommendation.action,
                "quantity": quantity,
                "price": current_price,
                "confidence": recommendation.confidence,
                "order_id": trade_result.order_id,
                "status": trade_result.status
            })
            
            logger.info("trade_executed", 
                       symbol=symbol, 
                       action=recommendation.action,
                       quantity=quantity,
                       order_id=trade_result.order_id)
            
        except Exception as e:
            logger.error("trade_execution_error", symbol=symbol, error=str(e))
    
    def get_trade_history(self) -> List[Dict]:
        """Get trade history"""
        return self.trade_history
    
    def get_status(self) -> Dict:
        """Get auto trader status"""
        return {
            "enabled": self.enabled,
            "running": self.running,
            "check_interval_minutes": self.check_interval,
            "total_trades": len(self.trade_history),
            "risk_metrics": risk_manager.get_risk_metrics()
        }

# Singleton instance
auto_trader = AutoTrader()
