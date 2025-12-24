# 🤖 MarketAgent

**Autonomous AI Trading Agent Platform**

Build, deploy, and monetize autonomous trading agents through visual workflows, AI-assisted creation ("vibe coding"), and a creator marketplace of battle-tested strategies.

![MarketAgent Platform](https://via.placeholder.com/800x400/0a0a0f/00f5ff?text=MarketAgent)

## ✨ Features

### 🎨 Visual Workflow Builder
Create complex trading strategies with an intuitive drag-and-drop interface. No coding required.

### 🧠 AI-Assisted Creation (Vibe Coding)
Describe your strategy in plain English—our AI builds the workflow for you.

### 🏪 Creator Marketplace
Access battle-tested strategies from experienced traders. Deploy proven agents in minutes.

### 🔄 24/7 Autonomous Operation
Your agents never sleep. Monitor markets, analyze data, and execute trades around the clock.

### 📊 Multi-Asset Support
- **Crypto**: Coinbase, Binance, Hyperliquid
- **Stocks**: Alpaca (paper & live)
- **Prediction Markets**: Polymarket
- **Sports Betting**: Coming soon

### 📈 Advanced Analytics
Real-time performance tracking, P&L charts, and detailed trade history.

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         Frontend (React)                         │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐  │
│  │  Dashboard  │  │  Workflow   │  │     Marketplace         │  │
│  │             │  │   Builder   │  │                         │  │
│  └─────────────┘  └─────────────┘  └─────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                        API Gateway (FastAPI)                     │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────────────┐ │
│  │   Auth   │  │  Agents  │  │ Strategy │  │   Marketplace    │ │
│  └──────────┘  └──────────┘  └──────────┘  └──────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                              │
          ┌───────────────────┼───────────────────┐
          ▼                   ▼                   ▼
┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐
│   Orchestrator  │  │  Data Ingestion │  │    Execution    │
│                 │  │                 │  │     Engine      │
│  - Scheduling   │  │  - Market Data  │  │                 │
│  - AI Analysis  │  │  - Sentiment    │  │  - Coinbase     │
│  - Workflow     │  │  - On-Chain     │  │  - Alpaca       │
│                 │  │  - News         │  │  - Hyperliquid  │
└─────────────────┘  └─────────────────┘  └─────────────────┘
          │                   │                   │
          └───────────────────┼───────────────────┘
                              ▼
          ┌─────────────────────────────────────────┐
          │           Infrastructure                 │
          │  ┌─────────┐  ┌───────┐  ┌───────────┐  │
          │  │PostgreSQL│ │ Redis │  │ RabbitMQ  │  │
          │  └─────────┘  └───────┘  └───────────┘  │
          └─────────────────────────────────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose
- Node.js 20+ (for local development)
- Python 3.11+ (for local development)

### 1. Clone the repository

```bash
git clone https://github.com/yourusername/marketagent.git
cd marketagent
```

### 2. Configure environment

```bash
# Copy the example environment file
cp env.example .env

# Edit .env with your API keys
# At minimum, you need:
# - OPENAI_API_KEY for AI features
# - Exchange API keys for live trading (optional)
```

### 3. Start the platform

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f
```

### 4. Access the platform

- **Frontend**: http://localhost:3000
- **API Docs**: http://localhost:8000/docs
- **Grafana**: http://localhost:3001 (admin/admin)
- **RabbitMQ**: http://localhost:15672

## 🎯 Usage

### Creating Your First Agent

1. **Sign up** at http://localhost:3000/register
2. Navigate to **Agents** → **Create Agent**
3. Use the **Visual Builder** to drag and drop nodes
4. Or try **Vibe Coding** - describe your strategy in plain English

### Quick Start Templates

- **BTC DCA Bot**: Simple daily dollar-cost averaging
- **Sentiment Trader**: Trade based on social sentiment
- **Whale Watcher**: Follow large wallet movements
- **RSI Strategy**: Mean reversion using technical indicators

### Connecting Exchanges

1. Go to **Settings** → **API Keys**
2. Add your exchange API credentials
3. Start with paper trading to test your strategies

## 📁 Project Structure

```
marketagent/
├── backend/
│   ├── app/
│   │   ├── api/           # API routes
│   │   ├── core/          # Core config, security
│   │   ├── models/        # Database models
│   │   └── main.py        # FastAPI app
│   ├── services/
│   │   ├── orchestrator/  # Agent scheduling & execution
│   │   ├── ingestion/     # Data feeds
│   │   └── execution/     # Trade execution
│   └── database/          # DB migrations
├── frontend/
│   ├── src/
│   │   ├── components/    # React components
│   │   ├── pages/         # Page components
│   │   ├── store/         # Zustand stores
│   │   └── lib/           # API client
│   └── public/
├── monitoring/            # Prometheus/Grafana config
├── docker-compose.yml
└── README.md
```

## 🔧 Development

### Backend Development

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend Development

```bash
cd frontend
npm install
npm run dev
```

### Running Tests

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test
```

## 🛡️ Security

- All API keys are encrypted at rest
- JWT-based authentication
- Rate limiting on all endpoints
- Comprehensive audit logging
- 2FA support (coming soon)

## 📊 Monitoring

Access Grafana at http://localhost:3001 to view:

- Agent performance metrics
- System health dashboards
- Trade execution stats
- Error tracking

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Built with [FastAPI](https://fastapi.tiangolo.com/)
- Frontend powered by [React](https://react.dev/) & [React Flow](https://reactflow.dev/)
- AI powered by [OpenAI](https://openai.com/)
- Backed by Galaxy Digital

---

**⚠️ Disclaimer**: This platform is for educational and research purposes. Trading involves significant risk of loss. Always do your own research and never invest more than you can afford to lose.

