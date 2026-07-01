# 🚀 Sistema Deploy Automatico

## 📋 Configurazione Iniziale

### 1. Configurare GitHub

1. **Crea repository su GitHub**:
   - Vai su https://github.com/new
   - Nome: `trading-monitor`
   - Scegli Public/Private
   - Crea senza README/.gitignore

2. **Configura credenziali locali**:
   ```bash
   git config user.name "Il Tuo Nome"
   git config user.email "tua@email.com"
   ```

3. **Imposta username GitHub per lo script**:
   ```bash
   export GITHUB_USERNAME=tuo-username-github
   ```

### 2. Configurare Vercel

1. **Installa Vercel CLI**:
   ```bash
   npm i -g vercel
   ```

2. **Login su Vercel**:
   ```bash
   vercel login
   ```

3. **Collega progetto**:
   ```bash
   vercel link
   ```

4. **Ottieni credenziali Vercel**:
   - Vercel Token: Settings → Tokens → Create
   - Org ID: Settings → General
   - Project ID: Settings → General

5. **Aggiungi Secrets su GitHub**:
   - Vai al tuo repository su GitHub
   - Settings → Secrets and variables → Actions
   - Aggiungi:
     - `VERCEL_TOKEN`: il tuo token Vercel
     - `VERCEL_ORG_ID`: il tuo org ID
     - `VERCEL_PROJECT_ID`: il tuo project ID

## 🔄 Deploy Automatico

### Metodo 1: Script Bash (Locale)

Esegui lo script per deploy automatico:
```bash
./auto-deploy.sh
```

Questo script:
- Aggiunge tutte le modifiche
- Crea commit con timestamp
- Pusha su GitHub
- Attiva GitHub Actions per deploy su Vercel

### Metodo 2: GitHub Actions (Automatico)

Ogni push su branch `main`:
1. GitHub Actions si attiva automaticamente
2. Deploy su Vercel in produzione
3. Notifica dello stato del deploy

## 📁 Struttura File

```
TradingMonitor/
├── .github/
│   └── workflows/
│       └── deploy.yml      # GitHub Actions workflow
├── auto-deploy.sh          # Script deploy automatico
├── vercel.json             # Configurazione Vercel
├── .gitignore              # File da ignorare
├── frontend/
│   └── index.html          # Frontend application
└── backend/
    └── main.py             # Backend FastAPI
```

## 🎯 Workflow Completo

1. **Modifica codice** → 2. `./auto-deploy.sh` → 3. Push GitHub → 4. GitHub Actions → 5. Deploy Vercel

## ⚡ Quick Start

```bash
# 1. Configura username
export GITHUB_USERNAME=tuo-username

# 2. Aggiungi remote (solo prima volta)
git remote add origin https://github.com/tuo-username/trading-monitor.git

# 3. Esegui deploy automatico
./auto-deploy.sh
```

## 🔧 Troubleshooting

**Errore: Remote origin already exists**
```bash
git remote set-url origin https://github.com/tuo-username/trading-monitor.git
```

**Errore: Permission denied**
```bash
chmod +x auto-deploy.sh
```

**GitHub Actions fallisce**
- Verifica secrets su GitHub
- Controlla che Vercel token sia valido
- Assicurati che vercel.json sia corretto
