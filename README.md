# ◆ Deep Recon v3 — AI-Powered Profile Intelligence

Multi-source research platform that builds comprehensive intelligence dossiers from LinkedIn profiles and generates deeply personalized outreach messages.

## Architecture

```
LinkedIn URL
     │
     ├─→ [Phase 1] Apollo People Match API (structured data)
     │
     ├─→ [Phase 2] Waterfall Enrichment (3 parallel web searches)
     │       ├── Identity pass (name, role, team, education)
     │       ├── Firmographic pass (funding, tech stack, competitors)
     │       └── Social/content pass (Twitter, GitHub, talks, articles)
     │
     ├─→ [Phase 3] Deep Research (3 parallel tracks)
     │       ├── Company strategy & team context
     │       ├── Notable work & publications
     │       └── Recent activity & current focus
     │
     ├─→ [Phase 4] Gap Analysis (AI reviews all data, fills blind spots)
     │
     ├─→ [Phase 5] Dossier Synthesis (structured JSON + confidence score)
     │
     └─→ [Phase 6] Message Craft (parallel tone variants)
              ├── ⚡ Direct & Bold
              ├── ☀️ Warm & Genuine
              ├── 💬 Casual & Brief
              └── 🏛️ Executive
```

## Quick Start (Local)

```bash
# 1. Clone or download the project
cd deep-recon-streamlit

# 2. Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate   # macOS/Linux
# venv\Scripts\activate    # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. (Optional) Add API keys to secrets file for auto-fill
cp .streamlit/secrets.toml.example .streamlit/secrets.toml
# Edit .streamlit/secrets.toml with your keys

# 5. Run the app
streamlit run app.py
```

The app opens at `http://localhost:8501`. Add your Anthropic API key in the sidebar to start.

## Deploy to Streamlit Community Cloud (Free)

This is the easiest way to get a shareable URL.

### Step 1: Push to GitHub

```bash
# Initialize git repo
cd deep-recon-streamlit
git init
git add .
git commit -m "Deep Recon v3"

# Create a new repo on github.com, then:
git remote add origin https://github.com/YOUR_USERNAME/deep-recon.git
git branch -M main
git push -u origin main
```

### Step 2: Deploy on Streamlit Cloud

1. Go to [share.streamlit.io](https://share.streamlit.io)
2. Sign in with GitHub
3. Click **"New app"**
4. Select your repo: `YOUR_USERNAME/deep-recon`
5. Branch: `main`
6. Main file path: `app.py`
7. Click **"Deploy"**

### Step 3: Add Secrets (Optional)

In Streamlit Cloud dashboard → Your app → **Settings** → **Secrets**:

```toml
ANTHROPIC_API_KEY = "sk-ant-..."
APOLLO_API_KEY = "your-apollo-key"
```

This pre-fills the sidebar fields. Users can still override with their own keys.

Your app will be live at: `https://your-app-name.streamlit.app`

## Deploy with Docker

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8501

HEALTHCHECK CMD curl --fail http://localhost:8501/_stcore/health
ENTRYPOINT ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

```bash
docker build -t deep-recon .
docker run -p 8501:8501 deep-recon
```

## Deploy to Other Platforms

### Railway / Render / Fly.io

All three support Python apps. Create a `Procfile`:

```
web: streamlit run app.py --server.port=$PORT --server.address=0.0.0.0 --server.headless=true
```

### AWS / GCP / Azure

Use the Docker deployment above with any container service (ECS, Cloud Run, Azure Container Apps).

## API Keys

| Key | Required | Free Tier | Purpose |
|-----|----------|-----------|---------|
| Anthropic | ✅ Yes | Pay-as-you-go | Powers all AI research + message generation |
| Apollo.io | Optional | ~50 credits/mo | Adds structured enrichment (title, seniority, employment history, company data) |

### Anthropic API Key
1. Go to [console.anthropic.com](https://console.anthropic.com)
2. Create an account / sign in
3. Go to **API Keys** → **Create Key**
4. Copy the `sk-ant-...` key

### Apollo.io API Key
1. Go to [app.apollo.io](https://app.apollo.io)
2. Sign up for free account
3. Go to **Settings** → **Integrations** → **API Keys**
4. Create a new key
5. Free tier gives ~50 enrichment credits/month

### Why No Clay API?
Clay does not offer a public enrichment API — it's Enterprise-only and webhook-based. This app replicates Clay's waterfall enrichment pattern using AI-powered web search, covering the same data points (identity, firmographics, social presence) without needing a Clay subscription.

## Credit Usage Per Profile

| Source | Calls | Estimated Cost |
|--------|-------|----------------|
| Anthropic (Claude Sonnet) | ~10 API calls | ~$0.15-0.30 |
| Apollo (if enabled) | 1 call | 1 credit |
| **Total** | | **~$0.15-0.30 + 1 Apollo credit** |

Batch mode multiplies by the number of profiles. Free Apollo tier supports ~50 profiles/month.

## Project Structure

```
deep-recon-streamlit/
├── app.py                          # Main application
├── requirements.txt                # Python dependencies
├── .streamlit/
│   ├── config.toml                 # Theme + server config
│   └── secrets.toml.example        # Secrets template
└── README.md                       # This file
```

## License

MIT — use however you want.
