# 🏦 ApexDigital - FinTech & Digital Banking RAG Chatbot

A high-precision, grounded Retrieval-Augmented Generation (RAG) assistant for FinTech / Digital Banking operations and compliance, designed for easy deployment to **Streamlit Community Cloud**.

---

## 🚀 Technology Stack

- **Frontend**: Streamlit
- **Embeddings**: OpenAI `text-embedding-3-small` (1536-dimensional dense vector embeddings)
- **Vector Database**: FAISS (`faiss-cpu`)
- **LLM**: DeepSeek-V3 (`deepseek-chat`) via OpenAI-compatible Chat model API
- **Knowledge Base**: Official `Apex_Digital_Banking_Platform_Guide.pdf` (7 Pages, 59 Chunks) covering Operational, Regulatory & Technical Specifications
- **Embedding Options**: OpenAI `text-embedding-3-small` (Cloud) + HuggingFace `all-MiniLM-L6-v2` (100% Free / Local fallback)

---

## 📁 Project Structure

```
DigitalBanking_RAG/
├── app.py                      # Main Streamlit web application
├── digital_banking_docs.py     # 3-page hardcoded digital banking specification
├── test_rag.py                 # Standalone pipeline test script
├── requirements.txt            # Pinned dependencies for Streamlit Cloud
├── .gitignore                  # Prevents committing .env, API keys, and virtualenvs
├── README.md                   # Project documentation & deployment guide
└── .streamlit/
    ├── config.toml             # Custom theme & server options
    └── secrets.toml.example    # Template for Streamlit Cloud secrets
```

---

## 📑 Knowledge Base Topics Covered

1. **Page 1: Digital Account Onboarding, e-KYC & Identity Verification**
   - 3-tier account architecture (Tier 1 Basic, Tier 2 Standard Verified, Tier 3 Enterprise)
   - Straight-Through Processing (STP) SLA (`92% in < 45 seconds`)
   - Manual compliance review triggers (biometrics `< 88.5%`, risk score `> 68/100`, GPS distance `> 150 km`)
2. **Page 2: Real-Time Payment Rails, Transaction Clearing & Fraud Detection**
   - Supported rails: FedNow ($500k limit), SEPA Instant (10s SLA), RTP ($1M limit), internal P2P ($0 fee)
   - Fee schedule (0.15% fee, min $0.50, max $5.00) & interchange split (70/30)
   - NeoShield AI real-time fraud scoring (`< 18ms` latency, velocity rules, FIDO2/WebAuthn step-up auth)
3. **Page 3: Open Banking APIs, Core Ledger & Customer Dispute Resolution (Reg E / PSD2)**
   - FAPI 1.0 Advanced REST APIs (AIS/PIS), mTLS, 120 req/min rate limit
   - Kafka event-sourced double-entry ledger with 18 decimal places of precision
   - CFPB Regulation E liability limits ($50 vs $500 vs unlimited) and provisional credit within 10 business days

---

## 💻 Running Locally

1. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate   # Windows
   # source .venv/bin/activate  # macOS / Linux
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure your API keys in `.env`:
   ```ini
   OPENAI_API_KEY="sk-proj-..."
   DEEPSEEK_API_KEY="sk-..."
   ```

4. Run the standalone verification test:
   ```bash
   python test_rag.py
   ```

5. Launch the Streamlit application:
   ```bash
   streamlit run app.py
   ```
   Open `http://localhost:8501` in your browser.

---

## ☁️ Deploying to Streamlit Community Cloud

1. Initialize a git repository inside `DigitalBanking_RAG` (or push this folder to GitHub):
   ```bash
   cd DigitalBanking_RAG
   git init
   git branch -M main
   git add .
   git commit -m "Initial commit for Digital Banking RAG Chatbot"
   git remote add origin https://github.com/<YOUR_USERNAME>/<YOUR_REPO_NAME>.git
   git push -u origin main
   ```

2. Go to [share.streamlit.io](https://share.streamlit.io/) and click **New App**.
3. Select your repository, set the branch to `main`, and main file path to `app.py`.
4. Under **Advanced Settings > Secrets**, paste:
   ```toml
   OPENAI_API_KEY = "sk-proj-your-key-here"
   DEEPSEEK_API_KEY = "sk-your-deepseek-key-here"
   ```
5. Click **Deploy**!
