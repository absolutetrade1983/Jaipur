# 🛢️ MCX Crude Oil — Institutional AI Trading Analyst

An institutional-grade **Streamlit dashboard** for analyzing **Crude Oil (MCX)** futures using **NVIDIA NIM AI models**, combining:
- **Technical Analysis**: EMA 9/21/50/200, RSI (14), MACD, VWAP, Fibonacci retracements, Support/Resistance
- **Smart Money Concepts (SMC)**: Market Structure, BOS/CHOCH, Buy-Side / Sell-Side Liquidity, Fair Value Gaps (FVG), Order Blocks
- **Macro & Fundamentals**: User-input EIA/API, OPEC+, DXY, Geopolitics, Global Supply/Demand
- **Risk Management**: MCX Regular (100 bbl) & Mini (10 bbl) position size calculator
- **No Fabricated Data**: Clearly separates proxy data (`CL=F × USD/INR`) from exact uploaded MCX CSV data

## Quick Start

1. **Clone the repository**
   ```bash
   git clone https://github.com/<your-username>/mcx-crude-oil-ai-analyst.git
   cd mcx-crude-oil-ai-analyst
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set your NVIDIA API Key**
   - Get a key from [build.nvidia.com](https://build.nvidia.com/)
   - Copy `.env.example` to `.env` and add your `NVIDIA_API_KEY` (or paste it directly into the Streamlit sidebar).

4. **Run the dashboard**
   ```bash
   streamlit run app.py
   ```

## Supported NVIDIA NIM Models
- `meta/llama-3.3-70b-instruct` (default)
- `nvidia/llama-3.1-nemotron-70b-instruct`
- `deepseek-ai/deepseek-r1`
- `meta/llama-3.1-8b-instruct`
- Any custom model ID available on `integrate.api.nvidia.com/v1`

## Repository Structure
```text
mcx-crude-oil-ai-analyst/
├── app.py                  # Main Streamlit dashboard
├── requirements.txt        # Python dependencies
├── .env.example            # Environment variables template
├── .gitignore
├── README.md
└── src/
    ├── __init__.py
    ├── data_loader.py      # WTI proxy (yfinance) & CSV loader
    ├── indicators.py       # EMA, RSI, MACD, VWAP, Fib, S/R
    ├── smc.py              # Algorithmic SMC detector
    ├── nvidia_client.py    # NVIDIA NIM OpenAI-compatible client
    └── prompts.py          # Institutional MCX Analyst system prompt
```

## Disclaimer
This tool is for **educational and analytical purposes only**. Trading commodity futures involves substantial risk of loss. Always verify live MCX prices with your broker before placing orders.
