# Technical Design Document (TDD)
**Product**: Keyword-based Visual Stock Market Newsletter (MVP)
**Version**: 1.0
**Date**: 2025-10-30
**Related**: keyword-market-newsletter-PRD.md

---

## Table of Contents
1. [Technology Stack Overview](#1-technology-stack-overview)
2. [Data Sources & Collection Strategy](#2-data-sources--collection-strategy)
3. [Database Design (Firebase)](#3-database-design-firebase)
4. [Ticker/ETF Dictionary System](#4-tickeretf-dictionary-system)
5. [System Architecture](#5-system-architecture)
6. [API Specifications](#6-api-specifications)
7. [LLM Integration](#7-llm-integration)
8. [Email Delivery System](#8-email-delivery-system)
9. [Scheduler & Job Management](#9-scheduler--job-management)
10. [Cost Estimation](#10-cost-estimation)
11. [Error Handling & Monitoring](#11-error-handling--monitoring)
12. [Security & Compliance](#12-security--compliance)
13. [Development Phases](#13-development-phases)

---

## 1. Technology Stack Overview

### Backend: **Python 3.11+**
**Why Python?**
- ✅ You're comfortable with it (reduces development time by 40-60%)
- ✅ Best ecosystem for data processing (pandas, numpy)
- ✅ Excellent LLM libraries (langchain, openai SDK)
- ✅ Strong web scraping tools (BeautifulSoup, Scrapy)
- ✅ Easy chart generation (matplotlib, plotly)

**Framework**: **FastAPI**
- Modern, fast (comparable to Node.js)
- Auto-generated API docs (Swagger UI)
- Built-in async support for concurrent tasks
- Lightweight for MVP

**Alternative considered**: Django
- ❌ Too heavy for this project (includes admin panel we don't need yet)
- ❌ More opinionated, slower to prototype

### Database: **Firebase Firestore**
**Why Firebase?**
- ✅ Free tier: 50K reads/day, 20K writes/day (sufficient for MVP)
- ✅ No server management
- ✅ Built-in authentication (for future user portal)
- ✅ Real-time updates (useful for admin dashboard)

**Structure**: Document-based NoSQL
- Good for flexible schemas (articles vary by source)
- Easy to add fields without migrations

**Trade-off**: Not ideal for complex queries
- ⚠️ Limited JOIN operations → We'll denormalize data
- ⚠️ Cost can grow with reads → We'll implement caching

### Other Components

| Component | Choice | Cost (Monthly) | Why |
|-----------|--------|----------------|-----|
| **Queue/Scheduler** | Cloud Tasks (GCP) | Free → ₩5,000 | Serverless, pay-per-use, integrates with Firebase |
| **Email Service** | Resend | Free (100 emails/day) → ₩15,000 (10K emails) | Modern API, good deliverability, generous free tier |
| **Hosting** | Google Cloud Run | Free → ₩20,000 | Auto-scaling, only pay when running, Firebase integration |
| **Image Storage** | Firebase Storage | Free (5GB) → ₩5,000 | Automatic CDN, same ecosystem |
| **Monitoring** | Google Cloud Logging | Free (50GB logs) | Built-in with Cloud Run |
| **Visualization** | Matplotlib + Plotly | Free | Python-native, server-side rendering |

**Total Estimated Cost**: ₩0-45,000/month for <100 subscribers (well under ₩150,000 budget)

---

## 2. Data Sources & Collection Strategy

### 2.1 News Article Sources

#### A. **Primary: Web Search via LLM (SerpAPI + GPT)**
**How it works**: Use SerpAPI to get Google News results, then LLM to summarize

```python
# Example workflow
search_results = serpapi.search("양자컴퓨터", time_range="week")
# Returns: [{title, link, snippet, source, date}, ...]
```

**Cost**:
- SerpAPI: $50/month (5,000 searches) = ₩67,000
- Alternative: **ScraperAPI** ($49/month, includes 100K API credits) = ₩65,000

**Why this approach?**
- ✅ No need for individual news site credentials
- ✅ Works for both Korean and English content
- ✅ Automatically handles rate limiting/CAPTCHAs
- ✅ LLM can extract structured data from varied formats

#### B. **Secondary: RSS Feeds (Free)**
For reliable sources with good feeds:

**Korean Sources** (Free RSS):
- 한국경제: `https://www.hankyung.com/feed/economy`
- 매일경제: `https://www.mk.co.kr/rss/30300001/`
- 연합뉴스: `https://www.yonhapnewsagency.co.kr/rss/`

**Global Sources** (Free RSS):
- Bloomberg Markets: `https://www.bloomberg.com/feed/podcast/bloomberg-markets.xml`
- Financial Times: Manual scraping (robots.txt compliant)
- Reuters Business: `https://www.reutersagency.com/feed/`

**Library**: `feedparser` (Python)

#### C. **Financial News API (Fallback)**
**Alpha Vantage News API** (Free tier: 25 requests/day)
- Not enough for production, but good for testing
- Upgrade: $50/month for 500 requests/day

**Recommendation for MVP**: Use SerpAPI as primary, RSS as supplement, no paid financial API initially.

### 2.2 Stock/ETF Price Data

#### **Yahoo Finance (Free, Unlimited)**
```python
import yfinance as yf

# Get ETF data
ticker = yf.Ticker("SOXL")
info = ticker.info  # Name, sector, market cap
hist = ticker.history(period="3mo")  # Price history
```

**Korean Stocks**: Use `.KS` suffix (e.g., `005930.KS` = Samsung)

**Limitations**:
- ⚠️ 15-minute delay (okay for newsletter, not real-time)
- ⚠️ No official support (could break, but stable for years)

**Alternative**: **FinanceDataReader** (Korean stocks, free)
```python
import FinanceDataReader as fdr
df = fdr.DataReader('005930', '2024-01-01')  # Samsung
```

### 2.3 ETF Metadata

#### **ETF.com API** (Free tier: 100 requests/day)
- Sector, expense ratio, holdings, AUM
- Good for thematic ETFs (AI, quantum, etc.)

**Korean ETFs**: **KRX API** (Korea Exchange)
- Free, but requires Korean business registration
- **Workaround for MVP**: Manually curate 20-30 popular Korean ETFs in a JSON file

### 2.4 Collection Pipeline

```mermaid
graph LR
    A[Scheduler triggers] --> B{Keyword}
    B --> C[SerpAPI search]
    B --> D[RSS fetch]
    C --> E[LLM: Extract entities]
    D --> E
    E --> F[Firestore: articles collection]
    F --> G[Dedupe by URL hash]
    G --> H[Topic Scorer]
```

**Frequency**:
- Every 6 hours for high-priority keywords
- Daily for standard keywords
- Cost optimization: Batch keywords in single API call

---

## 3. Database Design (Firebase)

### 3.1 Firestore Collections

#### **Collection: `users`**
```javascript
{
  id: "user_abc123",  // Auto-generated
  email: "user@example.com",
  status: "active",  // active | paused | unsubscribed
  keywords: [
    {
      text: "양자컴퓨터",
      priority: 1,  // 1=high, 2=medium, 3=low
      lang: "ko",
      added_at: Timestamp
    }
  ],
  frequency: "twice_weekly",  // daily | twice_weekly
  created_at: Timestamp,
  last_sent_at: Timestamp
}
```

#### **Collection: `articles`**
```javascript
{
  id: "art_xyz789",
  url: "https://...",
  url_hash: "sha256_hash",  // For deduplication
  title: "양자컴퓨팅 혁신...",
  publisher: "한국경제",
  published_at: Timestamp,
  lang: "ko",
  content_excerpt: "...",  // First 500 chars
  keywords_matched: ["양자컴퓨터"],  // Which keywords triggered this
  source_type: "serpapi",  // serpapi | rss | manual
  source_credibility: 0.85,  // 0-1 score
  entities: {
    companies: ["IBM", "Google"],
    tickers: ["IBM", "GOOGL"],
    themes: ["quantum", "ai"]
  },
  collected_at: Timestamp
}
```

#### **Collection: `topic_snapshots`**
```javascript
{
  id: "topic_202510301200",
  keyword: "양자컴퓨터",
  date_range: {
    start: Timestamp,
    end: Timestamp
  },
  metrics: {
    volume: 47,  // Article count
    delta_percent: 23.5,  // vs previous period
    freshness_score: 0.92,  // Time decay factor
    total_score: 78.3  // Composite score
  },
  top_terms: ["큐비트", "QEC", "IBM", "오류정정"],  // Co-occurring keywords
  top_articles: ["art_xyz789", ...],  // Top 10 article IDs
  created_at: Timestamp
}
```

#### **Collection: `newsletter_issues`**
```javascript
{
  id: "issue_20251030",
  keyword: "양자컴퓨터",
  status: "draft",  // draft | approved | sent
  subject: "[양자컴퓨터] 이번 주 핵심 포인트",
  preheader: "IBM 433큐비트 칩 발표, 관련 ETF 2종 정리",
  content: {
    summary_6lines: "1. IBM이 433큐비트...",
    risk_note: "단, 상용화까지 5-10년 소요 예상",
    links: [
      {title: "...", url: "...", publisher: "..."},
      ...
    ],
    assets: [
      {
        ticker: "QTUM",
        name: "Defiance Quantum ETF",
        type: "etf",
        sector: "Technology",
        metrics: {
          "1M": "+5.2%",
          "3M": "+12.8%",
          "1Y": "+34.1%",
          market_cap: "$280M",
          expense_ratio: "0.40%"
        }
      }
    ],
    related_keywords: ["양자암호", "큐비트", "IBM"]
  },
  visualizations: {
    trend_chart_url: "https://storage.../trend_202510.png",
    network_chart_url: "https://storage.../network_202510.png"
  },
  scheduled_send_at: Timestamp,
  sent_at: Timestamp,
  recipients_count: 45,
  metrics: {
    sent: 45,
    delivered: 44,
    opened: 16,  // 36% OR
    clicked: 7   // 16% CTR
  }
}
```

#### **Collection: `ticker_dictionary`**
*See Section 4 for detailed explanation*

```javascript
{
  id: "ticker_QTUM",
  ticker: "QTUM",
  name: "Defiance Quantum ETF",
  type: "etf",  // etf | stock
  exchange: "NYSE",
  country: "US",
  themes: ["quantum", "emerging_tech"],
  sector: "Technology",
  keywords: ["양자컴퓨터", "quantum computing", "QEC"],
  data_source: "yahoo_finance",
  last_updated: Timestamp
}
```

### 3.2 Indexes (for performance)

```javascript
// Firestore composite indexes
articles: [url_hash, collected_at]  // Fast deduplication
articles: [keywords_matched, published_at]  // Query by keyword
topic_snapshots: [keyword, created_at]  // Latest topics
newsletter_issues: [status, scheduled_send_at]  // Pending sends
```

### 3.3 Data Retention Policy

- **articles**: Keep 90 days, archive older to Cloud Storage (CSV)
- **topic_snapshots**: Keep 1 year for trend analysis
- **newsletter_issues**: Keep all (for user archive feature)
- **users**: Keep while active, anonymize 30 days after unsubscribe

---

## 4. Ticker/ETF Dictionary System

### 4.1 What is it? (Beginner Explanation)

**The Problem**: When an article mentions "IBM announced quantum chip", we need to:
1. Recognize "IBM" is a company
2. Know its ticker symbol is "IBM"
3. Find related ETFs that hold IBM or focus on quantum tech

**The Solution**: A "dictionary" (database table) that maps:
- Company names → Ticker symbols
- Themes/keywords → Relevant ETFs
- Tickers → Metadata (sector, country, type)

**Real Example**:
```
Article text: "Google의 Sycamore 프로세서가..."
             ↓
Dictionary lookup: "Google" → Ticker "GOOGL"
             ↓
Theme detection: "Sycamore" + "프로세서" = quantum computing
             ↓
Theme lookup: "quantum computing" → ETFs ["QTUM", "QMCO"]
             ↓
Newsletter shows: GOOGL stock + QTUM ETF with charts
```

### 4.2 Initial Dictionary Construction

#### **Phase 1: Seed Data (Manual, Week 1)**
Create a JSON file with 100 most common assets:

```json
// seed_tickers.json
[
  {
    "ticker": "NVDA",
    "name": "NVIDIA Corporation",
    "name_kr": "엔비디아",
    "type": "stock",
    "themes": ["ai", "semiconductor", "gpu"],
    "sector": "Technology",
    "country": "US"
  },
  {
    "ticker": "TIGER차이나전기차SOLACTIVE",
    "name": "TIGER China EV Index",
    "name_kr": "TIGER 차이나전기차",
    "type": "etf",
    "themes": ["ev", "china", "battery"],
    "sector": "Consumer Discretionary",
    "country": "KR"
  }
]
```

**Sources for seed data**:
1. **Top 50 US stocks** by market cap (from Yahoo Finance)
2. **Top 30 Korean stocks** (삼성전자, SK하이닉스, etc.)
3. **20 thematic ETFs** (AI: BOTZ, ROBO; Quantum: QTUM; Clean Energy: ICLN)

**Tool**: Python script to fetch from Yahoo Finance + manual verification

#### **Phase 2: Automated Expansion (Week 2+)**

**Weekly Update Script**:
```python
def update_ticker_dict():
    # 1. Fetch all tickers mentioned in last week's articles
    new_entities = firestore.collection('articles') \
        .where('collected_at', '>', week_ago) \
        .get()

    # 2. Extract company names (NER via LLM)
    companies = extract_entities(new_entities)

    # 3. Lookup tickers via Yahoo Finance search
    for company in companies:
        ticker_data = yf.Ticker(company).info
        if ticker_data:
            add_to_dictionary(ticker_data)

    # 4. Manual review queue (if confidence < 0.8)
    flag_for_review(low_confidence_items)
```

**Run frequency**: Every Sunday night (automated via Cloud Scheduler)

### 4.3 Theme → ETF Mapping Logic

**How we match articles to ETFs**:

1. **Keyword extraction** from article (via LLM)
   - "양자컴퓨터" → themes: ["quantum", "computing"]

2. **Theme scoring**:
   ```python
   article_themes = ["quantum", "computing", "ibm"]

   for etf in ticker_dict.filter(type="etf"):
       overlap_score = len(set(article_themes) & set(etf.themes))
       if overlap_score >= 2:
           suggest_etf(etf)
   ```

3. **Diversity filter**: Max 1 ETF per sub-theme
   - If both "QTUM" (quantum) and "QMCO" (quantum) match, pick higher AUM

4. **Geographic balance**: Try to show 1 US + 1 Korean asset

**Example output**:
```
Article: "IBM quantum breakthrough"
→ Stock: IBM (direct mention)
→ ETF: QTUM (theme: quantum)
→ ETF (KR): KODEX미국나스닥100 (indirect, but includes tech)
```

### 4.4 Manual Curation Interface (Future)

For MVP, **manual curation via JSON file edits**:
- `ticker_overrides.json`: Force certain keyword → ticker mappings
- `ticker_blacklist.json`: Exclude false positives (e.g., "Amazon rainforest" ≠ AMZN)

Post-MVP: Simple admin UI to add/edit/review suggestions.

### 4.5 Data Quality Checks

**Automated validation** (runs before each newsletter send):
1. ✅ All tickers exist in Yahoo Finance (API check)
2. ✅ ETF expense ratio < 2% (exclude exotic funds)
3. ✅ Market cap > $100M (exclude penny stocks)
4. ✅ At least 2 assets per newsletter (fallback to broader market ETF if needed)

**Fallback assets** (if no match found):
- Korean newsletter: KODEX200 (KOSPI index)
- US newsletter: SPY (S&P 500)

---

## 5. System Architecture

### 5.1 High-Level Architecture

```mermaid
graph TD
    subgraph "Data Collection (Every 6h)"
        A[Cloud Scheduler] --> B[Cloud Run: Collector]
        B --> C[SerpAPI]
        B --> D[RSS Parser]
        C --> E[Firestore: articles]
        D --> E
    end

    subgraph "Topic Analysis (Daily 8AM)"
        F[Cloud Scheduler] --> G[Cloud Run: Scorer]
        E --> G
        G --> H[Firestore: topic_snapshots]
    end

    subgraph "Content Generation (Daily 9AM)"
        I[Cloud Scheduler] --> J[Cloud Run: Generator]
        H --> J
        J --> K[OpenAI API]
        J --> L[Yahoo Finance API]
        K --> M[Generate Summary]
        L --> N[Fetch Asset Data]
        M --> O[Firestore: newsletter_issues]
        N --> O
    end

    subgraph "Visualization (Daily 10AM)"
        O --> P[Cloud Run: Visualizer]
        P --> Q[Matplotlib/Plotly]
        Q --> R[Firebase Storage]
        R --> S[Update issue with image URLs]
    end

    subgraph "Approval & Send (Manual/Auto)"
        T[Admin Dashboard] --> U{Approve?}
        U -->|Yes| V[Cloud Run: Sender]
        U -->|Auto| V
        V --> W[Resend API]
        W --> X[Subscribers]
    end

    E --> T
    O --> T
```

### 5.2 Component Descriptions

#### **Collector Service** (`collector.py`)
- **Trigger**: Cloud Scheduler (every 6 hours)
- **Input**: List of active keywords from Firestore
- **Process**:
  1. Query SerpAPI for each keyword
  2. Fetch RSS feeds
  3. Deduplicate by URL hash
  4. Extract entities via LLM (light prompt)
  5. Store in `articles` collection
- **Output**: ~50-200 articles per run
- **Runtime**: ~3-5 minutes
- **Cost**: SerpAPI calls + LLM calls (₩5,000-10,000/day)

#### **Scorer Service** (`scorer.py`)
- **Trigger**: Cloud Scheduler (daily 8AM KST)
- **Input**: Last 7 days of articles
- **Process**:
  1. Group by keyword
  2. Calculate volume, delta, freshness
  3. Extract top co-occurring terms (PMI algorithm)
  4. Compute composite score
  5. Rank topics
- **Output**: `topic_snapshots` for top 3 topics per keyword
- **Runtime**: ~2 minutes
- **Cost**: Compute only, no external API

#### **Generator Service** (`generator.py`)
- **Trigger**: Cloud Scheduler (daily 9AM KST)
- **Input**: Top topic snapshot for each keyword
- **Process**:
  1. Select top 3 links (diversity check)
  2. Call LLM with structured prompt for 6-line summary
  3. Extract tickers from article text + top_terms
  4. Lookup ticker_dictionary for ETF matches
  5. Fetch latest prices from Yahoo Finance
  6. Create draft newsletter_issue
- **Output**: Draft in Firestore
- **Runtime**: ~5-8 minutes (LLM bottleneck)
- **Cost**: OpenAI API ~$0.50-1.00 per newsletter

#### **Visualizer Service** (`visualizer.py`)
- **Trigger**: Cloud Scheduler (daily 10AM KST)
- **Input**: Approved/draft issues from Firestore
- **Process**:
  1. Generate trend chart (matplotlib line chart)
  2. Generate keyword network (networkx + plotly)
  3. Generate asset cards (PIL/Pillow with custom template)
  4. Upload to Firebase Storage
  5. Update issue with image URLs
- **Output**: PNG images, updated Firestore doc
- **Runtime**: ~3 minutes
- **Cost**: Storage (~₩500/month for 1000 images)

#### **Sender Service** (`sender.py`)
- **Trigger**: Manual (admin clicks "Send") or Auto (cron at 6PM KST)
- **Input**: Approved newsletter_issue
- **Process**:
  1. Load email template (Jinja2)
  2. Fetch subscriber list filtered by keyword preference
  3. Batch send via Resend API (with rate limiting)
  4. Update issue status to "sent"
  5. Log delivery status
- **Output**: Emails sent, metrics recorded
- **Runtime**: ~5 minutes for 100 subscribers
- **Cost**: Resend charges (₩15,000/month for 10K emails)

### 5.3 Deployment Configuration

**Cloud Run Service Settings**:
```yaml
# collector-service
memory: 1GB
cpu: 1
timeout: 600s  # 10 minutes
concurrency: 1  # Avoid duplicate collection
min_instances: 0  # Scale to zero
max_instances: 2

# scorer-service
memory: 512MB
timeout: 300s

# generator-service
memory: 1GB  # LLM responses can be large
timeout: 900s  # 15 minutes for safety
env:
  - OPENAI_API_KEY: ${SECRET}

# sender-service
memory: 512MB
timeout: 600s
env:
  - RESEND_API_KEY: ${SECRET}
```

**Environment Variables** (stored in Secret Manager):
- `OPENAI_API_KEY`
- `SERPAPI_KEY`
- `RESEND_API_KEY`
- `FIREBASE_CREDENTIALS` (service account JSON)

---

## 6. API Specifications

### 6.1 Internal APIs (between services)

All services interact via Firestore (no REST APIs needed for MVP).

**Future**: If we need real-time webhooks, add FastAPI endpoints:
- `POST /api/trigger/collect` (manual collection trigger)
- `POST /api/trigger/send/{issue_id}` (manual send)

### 6.2 Admin Dashboard API

**Tech**: FastAPI + React (or Streamlit for ultra-fast MVP)

**Endpoints**:

```python
# GET /api/issues?status=draft
# Returns list of pending newsletter issues

# GET /api/issues/{issue_id}
# Returns full issue with preview

# PUT /api/issues/{issue_id}/approve
# Marks issue as approved for sending

# PUT /api/issues/{issue_id}/edit
# Body: {summary_6lines: "...", links: [...]}
# Allows manual editing before send

# POST /api/issues/{issue_id}/send
# Triggers sender service immediately
```

**Authentication**: Firebase Auth (email/password for editors)

---

## 7. LLM Integration

### 7.1 Provider Choice

**Selected: OpenAI GPT-4o-mini**
- **Cost**: $0.15 per 1M input tokens, $0.60 per 1M output tokens
- **Speed**: ~5-10 seconds per summary
- **Quality**: Excellent for Korean + English mixed content

**Estimated usage per newsletter**:
- Input: ~8,000 tokens (3 articles × ~2,500 tokens each + prompt)
- Output: ~500 tokens (summary + structured data)
- Cost: **$0.0015 per newsletter** (₩2 per issue)

**Monthly cost** (2 issues/week × 4 weeks × 5 keywords):
- 40 newsletters × ₩2 = **₩80 LLM cost**

**Alternative**: Claude 3 Haiku (cheaper, good quality, but slower adoption)

### 7.2 Prompt Engineering

#### **Summary Generation Prompt**

```python
SUMMARY_PROMPT = """
You are a financial news analyst creating a 6-line summary for retail investors.

CONTEXT:
Keyword: {keyword}
Top articles:
{article_texts}

TASK:
Write exactly 6 sentences following this structure:
1. What's new and important (include specific numbers/dates)
2. Why it matters (industry/market implications)
3. Key players (companies/policies/technologies)
4. Counterarguments or risks
5. Future catalysts or events to watch
6. Today's takeaway for investors

STYLE:
- Korean language, formal but accessible (하십시오 tone)
- Include specific data points (%, dates, amounts)
- No hype or exaggeration
- Assume reader is beginner-friendly

OUTPUT FORMAT (JSON):
{{
  "summary_lines": ["1. ...", "2. ...", ... "6. ..."],
  "risk_note": "One sentence about key risk",
  "top_3_links": [
    {{"title": "...", "url": "...", "publisher": "..."}},
    ...
  ]
}}
"""
```

#### **Entity Extraction Prompt**

```python
ENTITY_PROMPT = """
Extract entities from this article:

ARTICLE:
{article_text}

OUTPUT (JSON):
{{
  "companies": ["Company Name 1", ...],
  "tickers": ["AAPL", "005930.KS", ...],  // Stock symbols
  "themes": ["ai", "quantum", "semiconductor", ...],  // Single-word tags
  "products": ["ChatGPT", "iPhone 15", ...]
}}

RULES:
- Tickers must be official symbols (e.g., 005930.KS for Samsung)
- Themes should match predefined list: {theme_list}
- Include both English and Korean company names
"""
```

### 7.3 Cost Control Measures

1. **Token limits**: Max 4,000 input tokens (truncate long articles)
2. **Caching**: Cache summaries for 24 hours (avoid re-generation)
3. **Fallback**: If API fails, use extractive summary (TF-IDF top sentences)
4. **Batching**: Generate summaries for all keywords in single API call (with JSON array output)

---

## 8. Email Delivery System

### 8.1 Email Service: Resend

**Why Resend over alternatives?**

| Feature | Resend | SendGrid | AWS SES |
|---------|--------|----------|---------|
| Free tier | 100 emails/day (3,000/month) | 100 emails/day | No free tier |
| Paid pricing | $20/month (10,000 emails) | $20/month (50,000 emails) | $0.10 per 1,000 emails |
| API simplicity | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐ |
| Deliverability | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| Korean setup | Easy | Easy | Complex (requires domain verification) |

**Verdict**: Resend for MVP (simple), migrate to SES if cost becomes issue at scale.

### 8.2 Email Template

**Tech**: HTML template with inline CSS (for email client compatibility)

**Structure**:
```html
<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <style>
    /* Inline styles for Gmail/Outlook compatibility */
    .container { max-width: 600px; margin: 0 auto; font-family: 'Noto Sans KR', sans-serif; }
    .header { background: #1a1a2e; color: white; padding: 20px; }
    .summary { padding: 20px; line-height: 1.8; }
    .chart { text-align: center; margin: 20px 0; }
    .asset-card { border: 1px solid #ddd; padding: 15px; margin: 10px 0; border-radius: 8px; }
    .footer { font-size: 12px; color: #666; padding: 20px; border-top: 1px solid #ddd; }
  </style>
</head>
<body>
  <div class="container">
    <div class="header">
      <h1>[{{ keyword }}] 이번 주 핵심 포인트</h1>
      <p>{{ date }}</p>
    </div>

    <div class="summary">
      <h2>📊 6줄 요약</h2>
      {{ summary_html }}
      <p><strong>⚠️ 리스크:</strong> {{ risk_note }}</p>
    </div>

    <div class="chart">
      <img src="{{ trend_chart_url }}" alt="언급량 추이" width="550"/>
    </div>

    <div class="links">
      <h3>🔗 신뢰 링크 3개</h3>
      <ol>
        {% for link in links %}
        <li><a href="{{ link.url }}?utm_source=newsletter">{{ link.title }}</a> — {{ link.publisher }}</li>
        {% endfor %}
      </ol>
    </div>

    <div class="assets">
      <h3>💼 관련 종목/ETF</h3>
      {% for asset in assets %}
      <div class="asset-card">
        <h4>{{ asset.name }} ({{ asset.ticker }})</h4>
        <p>섹터: {{ asset.sector }} | 유형: {{ asset.type }}</p>
        <p>수익률: 1M {{ asset.metrics.1M }} | 3M {{ asset.metrics.3M }} | 1Y {{ asset.metrics.1Y }}</p>
      </div>
      {% endfor %}
    </div>

    <div class="footer">
      <p>※ 본 메일은 정보 제공 목적이며 투자 권유가 아닙니다.</p>
      <p>데이터 출처: Yahoo Finance, {{ news_sources }}</p>
      <p><a href="{{ unsubscribe_link }}">수신 거부</a></p>
    </div>
  </div>
</body>
</html>
```

**Template engine**: Jinja2 (Python standard)

### 8.3 Sending Logic

```python
from resend import Resend

resend = Resend(api_key=os.getenv('RESEND_API_KEY'))

def send_newsletter(issue_id):
    issue = firestore.collection('newsletter_issues').document(issue_id).get()
    subscribers = firestore.collection('users') \
        .where('status', '==', 'active') \
        .where('keywords', 'array_contains', {'text': issue.keyword}) \
        .get()

    for subscriber in subscribers:
        html = render_template('newsletter.html', issue=issue)

        resend.emails.send({
            'from': 'newsletter@keynopsis.com',
            'to': subscriber.email,
            'subject': issue.subject,
            'html': html,
            'headers': {
                'X-Entity-Ref-ID': issue_id,  # For tracking
            }
        })

        # Rate limiting: 10 emails/second
        time.sleep(0.1)
```

### 8.4 Tracking & Analytics

**UTM Parameters** for all links:
```
?utm_source=keynopsis_newsletter
&utm_medium=email
&utm_campaign={{ issue_id }}
&utm_content={{ link_index }}
```

**Webhook integration** (Resend provides):
- `email.delivered`
- `email.opened` (via tracking pixel)
- `email.clicked` (via link tracking)

Store metrics in `newsletter_issues.metrics` field.

---

## 9. Scheduler & Job Management

### 9.1 Google Cloud Scheduler

**Why not Celery/Redis?**
- ❌ Celery requires always-on worker (costs ~₩30,000/month for small VM)
- ✅ Cloud Scheduler is serverless, pay-per-invocation (essentially free)

**Job Definitions**:

```yaml
# Job 1: Collect articles
name: collect-articles
schedule: "0 */6 * * *"  # Every 6 hours
timezone: Asia/Seoul
target:
  uri: https://collector-xxxx.run.app/collect
  http_method: POST

# Job 2: Score topics
name: score-topics
schedule: "0 8 * * *"  # 8 AM daily
target:
  uri: https://scorer-xxxx.run.app/score

# Job 3: Generate newsletters
name: generate-newsletters
schedule: "0 9 * * TUE,THU"  # Tuesday & Thursday 9 AM
target:
  uri: https://generator-xxxx.run.app/generate

# Job 4: Auto-send (if approved)
name: auto-send
schedule: "0 18 * * TUE,THU"  # 6 PM (after manual review window)
target:
  uri: https://sender-xxxx.run.app/send_approved
```

**Retry policy**: 3 retries with exponential backoff (in case of transient failures)

### 9.2 Manual Triggers

Admin dashboard includes "Run Now" buttons:
- Trigger collection (for breaking news)
- Regenerate summary (if quality is poor)
- Send immediately (bypass schedule)

Implementation: Same HTTP endpoints with authentication check.

---

## 10. Cost Estimation

### 10.1 Detailed Breakdown (Monthly)

**Assumptions**:
- 50 subscribers
- 2 newsletters/week = 8/month
- 5 active keywords

| Service | Unit Cost | Usage | Monthly Cost (₩) |
|---------|-----------|-------|------------------|
| **Data Collection** | | | |
| SerpAPI | $50/month | 5 keywords × 4 searches/day × 30 days = 600 searches | ₩67,000 |
| RSS feeds | Free | Unlimited | ₩0 |
| **APIs** | | | |
| OpenAI GPT-4o-mini | $0.50 per 1M tokens | ~2M tokens/month | ₩1,340 |
| Yahoo Finance | Free | Unlimited | ₩0 |
| **Infrastructure** | | | |
| Cloud Run | $0.00002400 per CPU-second | ~3,000 seconds/month | ₩40 |
| Firestore | $0.18 per 100K reads | ~50K reads | ₩1,500 |
| Firebase Storage | $0.026 per GB | 2 GB | ₩70 |
| Cloud Scheduler | $0.10 per job | 4 jobs | ₩540 |
| **Email** | | | |
| Resend | Free tier | 400 emails/month | ₩0 |
| **Total** | | | **₩70,490** |

**At 500 subscribers** (scaling up):
- Resend: ₩27,000 (upgrade to paid tier)
- Firestore reads: ₩5,000
- SerpAPI: Same (₩67,000)
- **Total: ₩102,000** ← Still under ₩150,000 budget

### 10.2 Cost Optimization Strategies

1. **SerpAPI**: Most expensive component
   - **Alternative**: Use Bing Search API ($5/month for 1,000 queries) + more RSS feeds
   - **Saving**: ₩62,000/month

2. **LLM costs**:
   - Use GPT-4o-mini instead of GPT-4 (10x cheaper)
   - Implement prompt caching (reduce input tokens by 50%)

3. **Firestore reads**:
   - Cache frequently accessed data in Cloud Run memory
   - Use Firestore bundle API for bulk reads

**Optimized total**: ~₩40,000/month for MVP phase

---

## 11. Error Handling & Monitoring

### 11.1 Error Scenarios & Responses

| Error Type | Example | Response |
|------------|---------|----------|
| **Data source down** | SerpAPI timeout | Fall back to RSS feeds only |
| **LLM API failure** | OpenAI rate limit | Use cached summary from previous day |
| **No articles found** | Keyword too niche | Send "No major updates this week" email |
| **Email bounce** | Invalid email | Mark user as bounced, retry once |
| **Ticker lookup fails** | Company not in Yahoo Finance | Skip that asset, show only found ones |

### 11.2 Monitoring Setup

**Cloud Logging** (automatic with Cloud Run):
- Log all errors to `error` level
- Include context: `{service, issue_id, keyword, error_msg}`

**Alerting** (via Cloud Monitoring):
```yaml
# Alert: High error rate
condition: error_rate > 5% over 10 minutes
notification: email to admin@keynopsis.com

# Alert: No emails sent today
condition: newsletter_issues.sent_count == 0 at 8 PM
notification: Slack webhook

# Alert: API cost spike
condition: daily_cost > ₩10,000
notification: email + SMS
```

**Health check endpoint**:
```python
@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "firestore": check_firestore_connection(),
        "serpapi": check_serpapi_quota(),
        "openai": check_openai_quota(),
        "last_collection": get_last_collection_time()
    }
```

### 11.3 Logging Standards

```python
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

# Structured logging
logger.info("Newsletter generated", extra={
    "issue_id": issue_id,
    "keyword": keyword,
    "article_count": len(articles),
    "generation_time_seconds": elapsed,
    "timestamp": datetime.utcnow().isoformat()
})
```

**Log retention**: 30 days (Cloud Logging default)

---

## 12. Security & Compliance

### 12.1 API Key Management

**Never hardcode keys** → Use Google Secret Manager

```python
from google.cloud import secretmanager

def get_secret(secret_id):
    client = secretmanager.SecretManagerServiceClient()
    name = f"projects/{PROJECT_ID}/secrets/{secret_id}/versions/latest"
    response = client.access_secret_version(request={"name": name})
    return response.payload.data.decode("UTF-8")

OPENAI_KEY = get_secret("openai-api-key")
```

**Secret rotation**: Quarterly (manual for MVP)

### 12.2 User Data Protection (GDPR/PIPA)

**Personal data collected**:
- Email address (necessary for service)
- Keyword preferences (behavioral data)
- Click events (analytics)

**Required features**:
1. **Consent**: Double opt-in (confirmation email)
2. **Access**: User can download their data (JSON export)
3. **Deletion**: "Delete my account" button → anonymize within 30 days
4. **Portability**: Export emails as PDF archive

**Implementation**:
```python
@app.post("/api/user/export")
def export_user_data(email: str):
    user = firestore.collection('users').document(email).get()
    issues_sent = firestore.collection('newsletter_issues') \
        .where('recipients', 'array_contains', email).get()

    return {
        "user_data": user.to_dict(),
        "newsletters_received": [i.to_dict() for i in issues_sent],
        "exported_at": datetime.utcnow().isoformat()
    }
```

### 12.3 Content Compliance

**Disclaimer text** (in every email footer):
```
※ 본 뉴스레터는 공개된 정보를 기반으로 한 참고 자료이며,
특정 종목의 매수·매도를 권유하는 것이 아닙니다.
투자 결정은 본인의 판단과 책임하에 이루어져야 합니다.

데이터 출처: [명시된 뉴스 소스], Yahoo Finance
서비스 제공: [회사명]
문의: support@keynopsis.com
```

**Copyright compliance**:
- Use only article titles + snippets (fair use)
- Link to original sources (not copying full text)
- Respect `robots.txt` for web scraping

---

## 13. Development Phases

### Phase 1: Foundation (Week 1-2)
**Goal**: Basic data pipeline working

**Tasks**:
- [ ] Set up Firebase project, Firestore schema
- [ ] Implement collector service (SerpAPI + RSS)
- [ ] Create ticker_dictionary seed file (100 entries)
- [ ] Test article deduplication logic
- [ ] Deploy collector to Cloud Run
- [ ] Set up Cloud Scheduler for collection job

**Success criteria**: 200+ articles collected daily, stored in Firestore

---

### Phase 2: Intelligence (Week 3-4)
**Goal**: Topic scoring + LLM summarization

**Tasks**:
- [ ] Implement scorer service (volume/delta/freshness calculation)
- [ ] Write LLM prompts (summary + entity extraction)
- [ ] Integrate OpenAI API with error handling
- [ ] Build ticker matching logic (NER + dictionary lookup)
- [ ] Test summary quality (manual review of 10 outputs)
- [ ] Deploy scorer + generator services

**Success criteria**: Generate 3 coherent summaries with correct tickers

---

### Phase 3: Visualization (Week 5)
**Goal**: Charts and email template

**Tasks**:
- [ ] Create trend chart generator (matplotlib)
- [ ] Create keyword network chart (networkx)
- [ ] Design HTML email template
- [ ] Integrate Firebase Storage for images
- [ ] Deploy visualizer service
- [ ] Test email rendering (Gmail, Outlook, Naver Mail)

**Success criteria**: Professional-looking email with working images

---

### Phase 4: Delivery (Week 6)
**Goal**: Send emails to real users

**Tasks**:
- [ ] Set up Resend account + domain verification
- [ ] Implement sender service with rate limiting
- [ ] Add unsubscribe link logic
- [ ] Create simple admin dashboard (Streamlit)
- [ ] Deploy sender service
- [ ] Beta test with 5-10 internal users

**Success criteria**: 10 people receive daily newsletters for 1 week

---

### Phase 5: Polish (Week 7-8)
**Goal**: Production-ready

**Tasks**:
- [ ] Add error monitoring + alerting
- [ ] Implement retry logic for failed sends
- [ ] Create user preference management page
- [ ] Write documentation (README, API docs)
- [ ] Load testing (simulate 100 subscribers)
- [ ] Set up analytics dashboard (track OR/CTR)
- [ ] Security audit (check for exposed keys)

**Success criteria**: System runs autonomously for 2 weeks without manual intervention

---

## Appendix A: File Structure

```
project-keynopsis/
├── services/
│   ├── collector/
│   │   ├── main.py
│   │   ├── serpapi_client.py
│   │   ├── rss_parser.py
│   │   └── requirements.txt
│   ├── scorer/
│   │   ├── main.py
│   │   ├── topic_scorer.py
│   │   └── requirements.txt
│   ├── generator/
│   │   ├── main.py
│   │   ├── llm_client.py
│   │   ├── ticker_matcher.py
│   │   └── requirements.txt
│   ├── visualizer/
│   │   ├── main.py
│   │   ├── chart_generator.py
│   │   └── requirements.txt
│   └── sender/
│       ├── main.py
│       ├── email_client.py
│       ├── templates/newsletter.html
│       └── requirements.txt
├── admin_dashboard/
│   ├── app.py  # Streamlit or FastAPI
│   └── requirements.txt
├── data/
│   ├── seed_tickers.json
│   ├── ticker_overrides.json
│   └── theme_taxonomy.json
├── tests/
│   ├── test_collector.py
│   ├── test_scorer.py
│   └── test_generator.py
├── infrastructure/
│   ├── firebase_setup.py
│   ├── cloud_run_deploy.sh
│   └── scheduler_jobs.yaml
├── keyword-market-newsletter-PRD.md
├── technical-design-document.md
└── README.md
```

---

## Appendix B: Key Python Libraries

```txt
# Core
fastapi==0.104.1
uvicorn==0.24.0
python-dotenv==1.0.0

# Firebase
firebase-admin==6.2.0

# Data collection
beautifulsoup4==4.12.2
feedparser==6.0.10
requests==2.31.0
serpapi==1.0.0

# Data processing
pandas==2.1.3
numpy==1.26.2
networkx==3.2.1

# LLM
openai==1.3.5
langchain==0.0.340

# Finance
yfinance==0.2.32
FinanceDataReader==0.9.50

# Visualization
matplotlib==3.8.2
plotly==5.18.0
Pillow==10.1.0

# Email
resend==0.8.0
jinja2==3.1.2

# Monitoring
google-cloud-logging==3.8.0
google-cloud-secret-manager==2.16.4

# Testing
pytest==7.4.3
pytest-asyncio==0.21.1
```

---

## Appendix C: Starter Keyword List

**Recommended keywords for MVP testing** (5 keywords):

1. **양자컴퓨터** (Quantum Computing)
   - Themes: quantum, qec, qubit
   - ETFs: QTUM, QMCO

2. **AI 반도체** (AI Chips)
   - Themes: ai, semiconductor, gpu, nvidia
   - ETFs: SOXX, SMH, SOXL
   - Stocks: NVDA, AMD, TSM

3. **2차전지** (Battery/EV)
   - Themes: battery, ev, lithium
   - ETFs: LIT, BATT, TIGER차이나전기차
   - Stocks: 373220.KS (LG에너지솔루션)

4. **우주항공** (Space/Aerospace)
   - Themes: space, satellite, rocket
   - ETFs: UFO, ARKX
   - Stocks: BA, LMT

5. **바이오테크** (Biotech)
   - Themes: biotech, pharma, crispr
   - ETFs: IBB, XBI, ARKG
   - Stocks: 207940.KS (삼성바이오로직스)

---

## Appendix D: Testing Checklist

Before launch, verify:

- [ ] **Data Collection**
  - [ ] SerpAPI returns 10+ results for each keyword
  - [ ] RSS feeds are parsed correctly
  - [ ] Duplicates are removed (test with identical URL)
  - [ ] Korean + English articles both stored

- [ ] **Topic Scoring**
  - [ ] Score increases with more articles
  - [ ] Delta calculation works (compare week-over-week)
  - [ ] Top terms make sense (manually check)

- [ ] **LLM Generation**
  - [ ] Summary is exactly 6 lines
  - [ ] Includes numbers/dates from articles
  - [ ] Risk note is present and relevant
  - [ ] Links are from different domains

- [ ] **Ticker Matching**
  - [ ] Correctly identifies companies (test with "삼성전자" → 005930.KS)
  - [ ] Suggests relevant ETFs (test with "AI" → BOTZ)
  - [ ] Fetches current prices from Yahoo Finance
  - [ ] Shows 2-4 assets per newsletter

- [ ] **Visualization**
  - [ ] Trend chart renders correctly
  - [ ] Images load in Gmail/Outlook
  - [ ] Asset cards are readable on mobile

- [ ] **Email Delivery**
  - [ ] Test email arrives within 1 minute
  - [ ] Unsubscribe link works
  - [ ] UTM parameters are present in all links
  - [ ] Disclaimer text is visible

- [ ] **Error Handling**
  - [ ] Gracefully handles SerpAPI downtime (falls back to RSS)
  - [ ] Shows error message if no articles found
  - [ ] Retries failed email sends
  - [ ] Alerts admin if generation fails

---

## Next Steps

1. **Review this TDD** with your team
2. **Set up Firebase project** (15 minutes)
3. **Create GitHub repo** and commit PRD + TDD
4. **Start Phase 1** (collector service)
5. **Schedule weekly check-ins** to track progress

**Questions or need clarification on any section?** Let me know which part you'd like me to expand on!

---

*End of Technical Design Document*
