# 🚀 Trading Monitor

Sistema di monitoraggio e trading automatico cripto con supporto per Binance Testnet.

## 📊 Funzionalità

- **Monitoraggio Prezzi Real-time**: Dati da Binance API per criptovalute principali
- **Raccomandazioni Trading**: Sistema automatico di segnali BUY/SELL/HOLD
- **Dashboard Interattiva**: Interfaccia web con grafici e visualizzazioni
- **Trading Automatico**: Esecuzione automatica ordini su Binance Testnet
- **Gestione Rischio**: Stop loss, take profit, limiti giornalieri
- **Position Sizing**: Raccomandazioni per posizioni da 0.1 a 1.0 stack
- **Analisi Tecnica**: Basata su variazioni 24h e volume

## 🏗️ Architettura

- **Backend**: FastAPI (Python)
- **Frontend**: HTML/JS con Chart.js
- **API**: Binance API per dati di mercato e trading
- **Trading Engine**: Esecuzione ordini su Binance Testnet
- **Risk Manager**: Gestione automatica del rischio
- **Auto Trader**: Scheduler per trading automatico

## 🔑 Configurazione Binance Testnet

### 1. Crea Account Testnet

1. Vai su https://testnet.binance.vision/
2. Registrati con GitHub o email
3. Accedi al tuo account

### 2. Genera API Keys

1. Accedi al dashboard testnet
2. Vai su "API Management"
3. Crea nuove API keys
4. Salva API Key e Secret Key

### 3. Configura .env

Copia il file `.env.example` in `.env`:

```bash
cd backend
cp .env.example .env
```

Modifica `.env` con le tue API keys:

```env
BINANCE_API_KEY=la_tua_api_key
BINANCE_SECRET_KEY=la_tua_secret_key
BINANCE_TESTNET=true
```

## 🚀 Installazione e Avvio

### Prerequisiti

- Python 3.8+
- pip

### Backend

1. Installa le dipendenze:
```bash
cd backend
pip install -r requirements.txt
```

2. Configura le API keys (vedi sopra)

3. Avvia il server:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Il backend sarà disponibile su `http://localhost:8000`

### Frontend

Apri semplicemente il file `frontend/index.html` nel browser:

```bash
cd frontend
# Apri index.html con il tuo browser preferito
```

Oppure usa un server locale:
```bash
cd frontend
python -m http.server 3000
```

Poi apri `http://localhost:3000` nel browser.

## 📡 API Endpoints

### Prezzi
- `GET /api/price/{symbol}` - Prezzo corrente per un simbolo (es: BTC, ETH)
- `GET /api/prices` - Tutti i prezzi cripto (top 50)

### Raccomandazioni
- `GET /api/recommendation/{symbol}` - Raccomandazione per un simbolo
- `GET /api/recommendations` - Tutte le raccomandazioni (simbili supportati)

### Segnali
- `GET /api/signals` - Segnali di trading attivi (BUY/SELL)

### Trading Automatico
- `POST /api/auto-trading/start` - Avvia trading automatico
- `POST /api/auto-trading/stop` - Ferma trading automatico
- `GET /api/auto-trading/status` - Stato trading automatico
- `GET /api/auto-trading/history` - Storico operazioni

### Account e Rischio
- `GET /api/account` - Informazioni account testnet
- `GET /api/risk-metrics` - Metriche gestione rischio

### Manual Trading
- `POST /api/trade` - Esegui ordine manuale

### Health
- `GET /api/health` - Health check

## 💡 Simboli Supportati

- BTCUSDT (Bitcoin)
- ETHUSDT (Ethereum)
- SOLUSDT (Solana)
- ADAUSDT (Cardano)
- XRPUSDT (Ripple)
- DOGEUSDT (Dogecoin)
- DOTUSDT (Polkadot)
- LINKUSDT (Chainlink)

## 🎯 Sistema di Raccomandazioni

Il sistema genera raccomandazioni basate su:

1. **Variazione 24h**: 
   - < -5%: BUY (Confidenza 75%)
   - < -3%: BUY (Confidenza 60%)
   - > +5%: SELL (Confidenza 70%)
   - > +3%: SELL (Confidenza 55%)

2. **Volume Conferma**: Volume alto aumenta la confidenza

3. **Position Sizing**:
   - Alta volatilità (>8%): 0.1x
   - Media volatilità (>5%): 0.2x
   - Bassa volatilità: 0.3-0.6x

## �️ Gestione Rischio

### Limiti di Sicurezza

- **Max Position Size**: 50% del portafoglio per trade
- **Max Daily Trades**: 10 operazioni al giorno
- **Max Drawdown**: 5% drawdown massimo
- **Emergency Stop**: 10% drawdown ferma tutto
- **Confidence Threshold**: 70% confidenza minima per trade
- **Stop Loss**: 5% automatico
- **Take Profit**: 10% automatico

### Configurazione

Modifica `.env` per personalizzare:

```env
MAX_POSITION_SIZE=0.5
MAX_DAILY_TRADES=10
MAX_DRAWDOWN_PERCENT=5
CONFIDENCE_THRESHOLD=70
DEFAULT_STOP_LOSS_PERCENT=5
DEFAULT_TAKE_PROFIT_PERCENT=10
EMERGENCY_STOP_DRAWDOWN=10
CHECK_INTERVAL_MINUTES=5
```

## �📊 Dashboard

La dashboard mostra:

- **Auto Trading Status**: Stato ON/OFF del trading automatico
- **Risk Metrics**: Balance, drawdown, trades giornalieri
- **Storico Operazioni**: Ultime 10 operazioni eseguite
- **Prezzi Cripto**: Top 10 criptovalute con variazioni 24h
- **Raccomandazioni**: Segnali con confidenza, target price, stop loss
- **Segnali Trading**: Solo segnali BUY/SELL attivi
- **Grafico**: Andamento variazioni 24h

## ⚠️ Note Importanti

- **Testnet Only**: Questa versione usa Binance Testnet - nessun soldo reale
- **Paper Trading**: Funziona anche senza API keys (mode simulazione)
- **Non Financial Advice**: Le raccomandazioni non sono consigli finanziari
- **Start Small**: Usa sempre piccole somme per test
- **Stop Loss**: Usa sempre stop loss per proteggere il capitale

## 🚀 Trading Automatico

### Come Funziona

1. Scheduler controlla il mercato ogni 5 minuti
2. Analizza raccomandazioni per tutti i simboli
3. Valuta rischi con Risk Manager
4. Se sicuro, esegue ordine automaticamente
5. Monitora posizioni con stop loss/take profit

### Avvio/Stop

Dalla dashboard:
1. Clicca "🤖 Avvia Auto Trading"
2. Il sistema inizierà a monitorare e tradare
3. Clicca "🛑 Ferma Auto Trading" per fermare

## 🔒 Sicurezza

- API keys salvate in `.env` (non commitare)
- Testnet = nessun rischio finanziario
- Limiti giornalieri e drawdown protection
- Emergency stop automatico
- Log di tutte le operazioni

## 📝 Licenza

MIT License - Uso a proprio rischio
