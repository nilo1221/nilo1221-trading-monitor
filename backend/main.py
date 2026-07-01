"""FastAPI backend for Trading Monitor"""
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
import httpx
import asyncio
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from pydantic import BaseModel
import uvicorn
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import trading components
from trading_engine import trading_client, Order
from risk_manager import risk_manager
from auto_trader import auto_trader
from clients import binance_client, recommendation_engine

app = FastAPI(title="Trading Monitor API", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*", "http://localhost:3000", "http://0.0.0.0:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Models
class PriceData(BaseModel):
    symbol: str
    price: float
    change_24h: float
    change_percent_24h: float
    volume_24h: float
    timestamp: str

class TradingSignal(BaseModel):
    symbol: str
    signal: str
    strength: int  # 1-5
    entry_price: float
    target_price: float
    stop_loss: float
    position_size: float

# Endpoints
@app.get("/")
async def root():
    return {"message": "Trading Monitor API", "version": "1.0.0"}

@app.get("/api/price/{symbol}")
async def get_price(symbol: str):
    """Get current price for a symbol"""
    symbol = symbol.upper()
    if not symbol.endswith("USDT"):
        symbol += "USDT"
    
    price_data = await binance_client.get_ticker_price(symbol)
    if not price_data:
        raise HTTPException(status_code=404, detail="Symbol not found")
    
    return price_data

@app.get("/api/prices")
async def get_all_prices():
    """Get all crypto prices"""
    prices = await binance_client.get_all_tickers()
    return {"prices": prices[:50]}  # Limit to top 50

@app.get("/api/recommendation/{symbol}")
async def get_recommendation(symbol: str):
    """Get trading recommendation for a symbol"""
    symbol = symbol.upper()
    if not symbol.endswith("USDT"):
        symbol += "USDT"
    
    price_data = await binance_client.get_ticker_price(symbol)
    if not price_data:
        raise HTTPException(status_code=404, detail="Symbol not found")
    
    recommendation = recommendation_engine.analyze_price(price_data)
    return recommendation

@app.get("/api/recommendations")
async def get_all_recommendations():
    """Get recommendations for all supported symbols"""
    recommendations = []
    
    for symbol in recommendation_engine.supported_symbols:
        price_data = await binance_client.get_ticker_price(symbol)
        if price_data:
            recommendation = recommendation_engine.analyze_price(price_data)
            recommendations.append(recommendation)
    
    return {"recommendations": recommendations}

@app.get("/api/signals")
async def get_trading_signals():
    """Get trading signals for all supported symbols"""
    signals = []
    
    for symbol in recommendation_engine.supported_symbols:
        price_data = await binance_client.get_ticker_price(symbol)
        if price_data:
            recommendation = recommendation_engine.analyze_price(price_data)
            if recommendation.action in ["BUY", "SELL"]:
                signals.append(TradingSignal(
                    symbol=symbol,
                    signal=recommendation.action,
                    strength=int(recommendation.confidence / 20),
                    entry_price=price_data["price"],
                    target_price=recommendation.target_price or price_data["price"],
                    stop_loss=recommendation.stop_loss or price_data["price"],
                    position_size=recommendation.position_size
                ))
    
    return {"signals": signals}

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

# Auto Trading Endpoints
@app.post("/api/auto-trading/start")
async def start_auto_trading(background_tasks: BackgroundTasks):
    """Start automatic trading"""
    if auto_trader.running:
        return {"status": "already_running", "message": "Auto trading is already running"}
    
    background_tasks.add_task(auto_trader.start)
    return {"status": "started", "message": "Auto trading started"}

@app.post("/api/auto-trading/stop")
async def stop_auto_trading():
    """Stop automatic trading"""
    await auto_trader.stop()
    return {"status": "stopped", "message": "Auto trading stopped"}

@app.get("/api/auto-trading/status")
async def get_auto_trading_status():
    """Get auto trading status"""
    return auto_trader.get_status()

@app.get("/api/auto-trading/history")
async def get_trade_history():
    """Get trade history"""
    return {"history": auto_trader.get_trade_history()}

@app.get("/api/account")
async def get_account_info():
    """Get account information"""
    account_info = await trading_client.get_account_info()
    return account_info

@app.get("/api/risk-metrics")
async def get_risk_metrics():
    """Get risk metrics"""
    return risk_manager.get_risk_metrics()

@app.get("/api/all-crypto")
async def get_all_crypto():
    """Get all available cryptocurrencies from Binance"""
    try:
        all_tickers = await binance_client.get_all_tickers()
        # Filter for USDT pairs and format data
        crypto_list = []
        for ticker in all_tickers:
            if ticker['symbol'].endswith('USDT'):
                crypto_list.append({
                    'symbol': ticker['symbol'],
                    'price': float(ticker['price']),
                    'change_percent_24h': float(ticker.get('priceChangePercent', 0))
                })
        return {"crypto": crypto_list[:100]}  # Limit to top 100 for performance
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/trade")
async def manual_trade(order: Order):
    """Execute a manual trade"""
    try:
        result = await trading_client.place_order(order)
        return {"status": "success", "result": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    await binance_client.close()
    await trading_client.close()
    await auto_trader.stop()

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
