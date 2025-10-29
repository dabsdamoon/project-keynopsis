# Master Plan - MVP Implementation
**Project**: Keyword-based Visual Stock Market Newsletter
**Version**: MVP 1.0
**Date**: 2025-10-30
**Target**: Cost-friendly web service with OpenAI LLM

---

## Executive Summary

Building a **web-based newsletter generator** that:
1. Collects news articles about user-defined keywords (e.g., "양자컴퓨터")
2. Scores and ranks topics by relevance
3. Generates 6-line summaries using OpenAI
4. Matches related stocks/ETFs
5. Creates visual charts
6. Sends formatted email newsletters
7. Provides web UI for management

**MVP Timeline**: 2 weeks
**Target Users**: Internal testing (5-10 users)
**Deployment**: Local first, cloud-ready architecture

---

## Cost-Optimized Technology Decisions

### 1. Data Collection Strategy
**Decision**: Free RSS feeds + Google Search scraping (no paid API)

| Option | Cost | Chosen | Reason |
|--------|------|--------|--------|
| SerpAPI | ₩67,000/month | ❌ | Too expensive for MVP |
| Bing Search API | ₩5,000/month | ❌ | Unnecessary for MVP |
| **RSS + Web Scraping** | **₩0** | **✅** | Free, sufficient for testing |

**Implementation**:
- Use `feedparser` for RSS feeds (Korean: 한국경제, 매일경제, 연합뉴스)
- Use `newspaper3k` for article extraction
- Use `googlesearch-python` for web search fallback
- Manual rate limiting (1 request/2 seconds)

**Trade-off**: Lower article volume (50-100/day vs 500+), but sufficient for MVP

---

### 2. Frontend Framework
**Decision**: Streamlit (rapid web UI)

| Option | Dev Time | Cost | Chosen | Reason |
|--------|----------|------|--------|--------|
| React + FastAPI | 2 weeks | ₩0 (self-host) | ❌ | Too slow for MVP |
| **Streamlit** | **2 days** | **₩0** | **✅** | Python-native, instant UI |
| Django Admin | 1 week | ₩0 | ❌ | Overkill for simple CRUD |

**Implementation**:
- Single Streamlit app with multiple pages
- Pages: Dashboard, Collection, Newsletter Preview, Send Email
- Built-in authentication (streamlit-authenticator)
- Responsive design (mobile-friendly)

---

### 3. Database
**Decision**: SQLite for local MVP, Firebase-ready architecture

| Option | Setup Time | Cost | Chosen | Reason |
|--------|------------|------|--------|--------|
| Firebase Firestore | 30 min | ₩0 (free tier) | ⏳ | Phase 2 (cloud deployment) |
| PostgreSQL | 1 hour | ₩30,000/month (Cloud SQL) | ❌ | Expensive, overkill |
| **SQLite** | **5 min** | **₩0** | **✅** | Zero setup, perfect for local MVP |

**Implementation**:
- Use SQLite for local development
- SQLAlchemy ORM (easy migration to PostgreSQL/Firebase later)
- Database file: `data/keynopsis.db`

**Migration path**: SQLite → PostgreSQL (if scaling) or Firebase (if staying serverless)

---

### 4. LLM Integration
**Decision**: OpenAI GPT-4o-mini (as requested)

| Model | Cost per Summary | Quality | Chosen |
|-------|------------------|---------|--------|
| **GPT-4o-mini** | **₩2** | **⭐⭐⭐⭐⭐** | **✅** |
| Claude Haiku | ₩1 | ⭐⭐⭐⭐ | ❌ |
| Gemini Flash | ₩0.5 | ⭐⭐⭐ | ❌ |

**Cost estimate**: 10 summaries/day × 30 days = ₩600/month

**Implementation**:
- Official `openai` Python library
- Structured prompts with JSON output
- Token limit: 4,000 input, 500 output
- Caching: 24-hour cache for same articles

---

### 5. Email Service
**Decision**: SMTP (Gmail) for MVP, Resend for production

| Service | Free Tier | Setup Time | Chosen |
|---------|-----------|------------|--------|
| **Gmail SMTP** | **500 emails/day** | **10 min** | **✅ (MVP)** |
| Resend | 100 emails/day | 30 min | ⏳ (Production) |
| SendGrid | 100 emails/day | 30 min | ❌ |

**Implementation**:
- Use `smtplib` + `email.mime` (Python built-in)
- Gmail app password (not regular password)
- HTML emails with inline CSS
- Rate limit: 1 email/2 seconds (avoid spam filters)

---

### 6. Stock/ETF Data
**Decision**: Yahoo Finance (free, unlimited)

**No alternatives considered** - Yahoo Finance is industry standard for free data.

**Implementation**:
- `yfinance` library
- `FinanceDataReader` for Korean stocks
- Cache prices for 1 hour (reduce API calls)

---

### 7. Visualization
**Decision**: Matplotlib + Plotly (Python-native)

**Implementation**:
- Trend charts: Matplotlib (simple line charts)
- Keyword networks: NetworkX + Plotly (interactive)
- Asset cards: PIL/Pillow (custom images)
- Output: PNG files saved to `data/images/`

---

### 8. Deployment (MVP Phase)
**Decision**: Local development, Docker-ready

| Environment | Cost | Chosen |
|-------------|------|--------|
| **Local (localhost:8501)** | **₩0** | **✅ (MVP)** |
| Cloud Run | ₩20,000/month | ⏳ (Phase 2) |
| Railway | ₩10,000/month | ⏳ (Phase 2) |

**Why local first?**
- Zero hosting costs during development
- Faster iteration (no deployment delays)
- Easy debugging
- Cloud-ready architecture (can deploy anytime)

---

## MVP Feature Scope

### ✅ Included in MVP

1. **Keyword Management**
   - Add/remove keywords via web UI
   - Set priority (high/medium/low)
   - Support Korean + English

2. **Article Collection**
   - Manual trigger: "Collect Now" button
   - Collect from 5-10 RSS feeds
   - Deduplicate by URL
   - Store in SQLite

3. **Topic Scoring**
   - Volume-based ranking (article count)
   - Freshness score (recent = higher score)
   - Simple formula: `Score = 0.7 * volume + 0.3 * freshness`

4. **Summary Generation**
   - OpenAI API call with structured prompt
   - 6-line summary + risk note
   - Select top 3 links (different sources)

5. **Ticker/ETF Matching**
   - Manual seed dictionary (100 entries, JSON file)
   - Keyword matching (simple substring search)
   - Yahoo Finance price lookup

6. **Visualization**
   - Trend chart (30-day article volume)
   - Asset card (ticker, price, % change)

7. **Email Newsletter**
   - HTML template with Jinja2
   - Preview in web UI before sending
   - Manual send (one-click button)

8. **Web Dashboard**
   - View collected articles
   - Preview newsletter
   - Send email
   - Basic authentication

### ❌ Excluded from MVP (Phase 2)

- ❌ Automated scheduling (cron jobs)
- ❌ Multi-user support (single admin only)
- ❌ Advanced NER (Named Entity Recognition)
- ❌ Social media integration
- ❌ Click tracking / analytics
- ❌ Unsubscribe management
- ❌ A/B testing
- ❌ Cloud deployment

---

## System Architecture (MVP)

```
┌─────────────────────────────────────────────────────────────┐
│                      Streamlit Web UI                        │
│  Pages: Dashboard | Collection | Newsletter | Send Email    │
└─────────────────┬───────────────────────────────────────────┘
                  │
      ┌───────────┼───────────┬───────────┬──────────┐
      ▼           ▼           ▼           ▼          ▼
 ┌─────────┐ ┌────────┐ ┌─────────┐ ┌────────┐ ┌────────┐
 │Collector│ │ Scorer │ │Generator│ │Visualiz│ │ Sender │
 │ Service │ │Service │ │ Service │ │ Service│ │Service │
 └────┬────┘ └───┬────┘ └────┬────┘ └───┬────┘ └───┬────┘
      │          │           │          │          │
      └──────────┴───────────┴──────────┴──────────┘
                         │
                    ┌────▼────┐
                    │ SQLite  │
                    │   DB    │
                    └─────────┘

External APIs:
- RSS Feeds (free)
- OpenAI API (GPT-4o-mini)
- Yahoo Finance (free)
- Gmail SMTP (free)
```

---

## Database Schema (SQLite)

### Table: `keywords`
```sql
CREATE TABLE keywords (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    text TEXT NOT NULL UNIQUE,
    lang TEXT DEFAULT 'ko',  -- 'ko' or 'en'
    priority INTEGER DEFAULT 2,  -- 1=high, 2=medium, 3=low
    active BOOLEAN DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Table: `articles`
```sql
CREATE TABLE articles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    url TEXT NOT NULL UNIQUE,
    url_hash TEXT NOT NULL,
    title TEXT NOT NULL,
    publisher TEXT,
    published_at TIMESTAMP,
    content_excerpt TEXT,
    lang TEXT DEFAULT 'ko',
    source_type TEXT DEFAULT 'rss',  -- 'rss' or 'search'
    source_credibility REAL DEFAULT 0.5,
    keyword_id INTEGER,
    collected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (keyword_id) REFERENCES keywords(id)
);
```

### Table: `topic_snapshots`
```sql
CREATE TABLE topic_snapshots (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    keyword_id INTEGER,
    date_range_start TIMESTAMP,
    date_range_end TIMESTAMP,
    volume INTEGER DEFAULT 0,
    freshness_score REAL DEFAULT 0,
    total_score REAL DEFAULT 0,
    top_terms TEXT,  -- JSON array
    top_article_ids TEXT,  -- JSON array of IDs
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (keyword_id) REFERENCES keywords(id)
);
```

### Table: `newsletter_issues`
```sql
CREATE TABLE newsletter_issues (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    keyword_id INTEGER,
    status TEXT DEFAULT 'draft',  -- 'draft', 'approved', 'sent'
    subject TEXT,
    summary_6lines TEXT,
    risk_note TEXT,
    links TEXT,  -- JSON array of {title, url, publisher}
    assets TEXT,  -- JSON array of {ticker, name, metrics}
    chart_image_path TEXT,
    scheduled_send_at TIMESTAMP,
    sent_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (keyword_id) REFERENCES keywords(id)
);
```

### Table: `ticker_dictionary`
```sql
CREATE TABLE ticker_dictionary (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ticker TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    name_kr TEXT,
    type TEXT DEFAULT 'stock',  -- 'stock' or 'etf'
    country TEXT DEFAULT 'US',  -- 'US', 'KR'
    sector TEXT,
    themes TEXT,  -- JSON array
    keywords TEXT,  -- JSON array
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

## File Structure

```
project-keynopsis/
├── plan/
│   └── masterplan.md                 # This file
├── docs/
│   ├── keyword-market-newsletter-PRD.md
│   ├── technical-design-document.md
│   └── TODOS.md
├── app/
│   ├── __init__.py
│   ├── main.py                       # Streamlit entry point
│   ├── pages/
│   │   ├── 1_📊_Dashboard.py
│   │   ├── 2_📰_Collection.py
│   │   ├── 3_✉️_Newsletter.py
│   │   └── 4_📧_Send.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── collector.py              # Article collection logic
│   │   ├── scorer.py                 # Topic scoring logic
│   │   ├── generator.py              # LLM summary generation
│   │   ├── visualizer.py             # Chart generation
│   │   └── sender.py                 # Email sending logic
│   ├── models/
│   │   ├── __init__.py
│   │   └── database.py               # SQLAlchemy models
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── config.py                 # Configuration loader
│   │   ├── logger.py                 # Logging setup
│   │   └── prompts.py                # LLM prompts
│   └── templates/
│       └── newsletter.html           # Email template
├── data/
│   ├── keynopsis.db                  # SQLite database (auto-created)
│   ├── images/                       # Generated charts
│   ├── ticker_seed.json              # Initial ticker dictionary
│   └── rss_feeds.json                # RSS feed URLs
├── tests/
│   ├── test_collector.py
│   ├── test_scorer.py
│   └── test_generator.py
├── .env.example                      # Environment variables template
├── .env                              # Actual secrets (git-ignored)
├── .gitignore
├── requirements.txt                  # Python dependencies
├── run_mvp.sh                        # Launch script
└── README.md                         # Setup instructions
```

---

## Implementation Phases

### Phase 1: Foundation (Days 1-3)
**Goal**: Database + Basic Services

- [x] Create project structure
- [ ] Set up SQLite database with schema
- [ ] Create SQLAlchemy models
- [ ] Implement keyword management (CRUD)
- [ ] Create ticker seed dictionary (100 entries)
- [ ] Set up configuration (.env file)
- [ ] Basic logging

**Deliverable**: Can add keywords and view them in database

---

### Phase 2: Data Collection (Days 4-5)
**Goal**: Collect articles from RSS

- [ ] Implement RSS feed parser
- [ ] Add 5-10 Korean news RSS feeds
- [ ] Implement article deduplication
- [ ] Implement web scraping fallback (newspaper3k)
- [ ] Store articles in database
- [ ] Test: Collect 50+ articles for "양자컴퓨터"

**Deliverable**: Can collect and store articles

---

### Phase 3: Intelligence (Days 6-8)
**Goal**: Scoring + LLM summaries

- [ ] Implement topic scorer (volume + freshness)
- [ ] Create OpenAI client wrapper
- [ ] Write 6-line summary prompt
- [ ] Write entity extraction prompt
- [ ] Implement ticker matching logic
- [ ] Fetch stock prices from Yahoo Finance
- [ ] Test: Generate 3 newsletters manually

**Deliverable**: Can generate summaries with tickers

---

### Phase 4: Visualization (Day 9)
**Goal**: Charts and images

- [ ] Implement trend chart generator (matplotlib)
- [ ] Implement asset card generator (PIL)
- [ ] Save images to `data/images/`
- [ ] Test: Generate charts for sample data

**Deliverable**: Newsletter includes visual charts

---

### Phase 5: Web UI (Days 10-11)
**Goal**: Streamlit dashboard

- [ ] Create Streamlit app structure
- [ ] Page 1: Dashboard (show stats)
- [ ] Page 2: Collection (trigger collection)
- [ ] Page 3: Newsletter (preview issue)
- [ ] Page 4: Send (email form)
- [ ] Add authentication (streamlit-authenticator)
- [ ] Test: Navigate all pages

**Deliverable**: Functional web interface

---

### Phase 6: Email Delivery (Day 12)
**Goal**: Send emails via Gmail

- [ ] Create HTML email template
- [ ] Implement Gmail SMTP client
- [ ] Add preview functionality
- [ ] Implement send logic with rate limiting
- [ ] Test: Send 5 test emails

**Deliverable**: Can send formatted newsletters

---

### Phase 7: Integration & Testing (Days 13-14)
**Goal**: End-to-end workflow

- [ ] Test complete workflow: Collect → Score → Generate → Visualize → Send
- [ ] Fix bugs and edge cases
- [ ] Add error handling
- [ ] Create run_mvp.sh script
- [ ] Write README with setup instructions
- [ ] Create demo video (optional)

**Deliverable**: Production-ready MVP

---

## Configuration Management

### Environment Variables (.env)
```bash
# OpenAI API
OPENAI_API_KEY=sk-...

# Email (Gmail)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password  # NOT regular password!

# Database
DATABASE_URL=sqlite:///data/keynopsis.db

# App Settings
APP_NAME=Keynopsis
APP_ENV=development
LOG_LEVEL=INFO

# Streamlit Auth
ADMIN_USERNAME=admin
ADMIN_PASSWORD=changeme123  # Change in production!
```

---

## Cost Breakdown (MVP Phase)

| Service | Free Tier | Expected Usage | Cost |
|---------|-----------|----------------|------|
| Data Collection (RSS) | Unlimited | 100 articles/day | ₩0 |
| OpenAI (GPT-4o-mini) | Pay-per-use | 10 summaries/day | ₩600/month |
| Yahoo Finance | Unlimited | 50 requests/day | ₩0 |
| Gmail SMTP | 500 emails/day | 10 emails/week | ₩0 |
| SQLite | Unlimited | <1GB | ₩0 |
| Local Hosting | - | - | ₩0 |
| **Total** | | | **₩600/month** |

**Compared to original estimate** (₩70,490/month): **99% cost reduction** 🎉

---

## Risk Mitigation

### Technical Risks

**Risk 1**: OpenAI API outage
- **Mitigation**: Cache previous summaries, show cached version with warning

**Risk 2**: RSS feeds go down
- **Mitigation**: Use multiple feeds (5-10), gracefully degrade

**Risk 3**: Gmail blocks SMTP
- **Mitigation**: Use app password, follow Gmail sending limits (500/day)

**Risk 4**: Ticker matching fails
- **Mitigation**: Manual override list, show "No related assets" if none found

### Business Risks

**Risk 1**: Low quality summaries
- **Mitigation**: Manual review before sending, iterate on prompts

**Risk 2**: Copyright issues
- **Mitigation**: Use only titles + snippets, link to original sources

**Risk 3**: Users unsubscribe
- **Mitigation**: Not in MVP scope (single admin user)

---

## Success Metrics (MVP)

**Milestone 1**: Technical validation (Week 1)
- [ ] Collect 100+ articles for 3 keywords
- [ ] Generate 5 newsletters with >90% quality (manual review)
- [ ] Send 5 test emails with 100% delivery

**Milestone 2**: Internal beta (Week 2)
- [ ] 5-10 internal users receive newsletters
- [ ] 2 newsletters/week schedule
- [ ] <5% error rate
- [ ] <₩1,000/week in API costs

**Success criteria**:
- ✅ End-to-end workflow works without manual intervention
- ✅ Summaries are coherent and accurate
- ✅ Emails look professional (no broken images)
- ✅ Total cost < ₩5,000/month

---

## Migration to Production (Phase 2)

**When to migrate**:
- More than 50 subscribers
- Need automated scheduling
- Want cloud accessibility

**Changes required**:
1. Database: SQLite → PostgreSQL or Firebase
2. Email: Gmail → Resend or SendGrid
3. Hosting: Local → Cloud Run or Railway
4. Scheduler: Manual → Cloud Scheduler or Celery
5. Auth: Simple password → Firebase Auth
6. Domain: localhost → custom domain
7. Monitoring: Logs → Cloud Logging + Alerts

**Estimated migration time**: 1 week
**Estimated cost increase**: ₩600/month → ₩50,000/month (at 100 subscribers)

---

## Next Steps (Immediate)

1. ✅ Read this masterplan thoroughly
2. [ ] Set up Python virtual environment
3. [ ] Install dependencies (`requirements.txt`)
4. [ ] Create `.env` file with API keys
5. [ ] Run `python app/models/database.py` (initialize DB)
6. [ ] Run `./run_mvp.sh` (start Streamlit)
7. [ ] Open browser: http://localhost:8501

**Development workflow**:
1. Code changes in `app/` directory
2. Streamlit auto-reloads on file save
3. Test in browser immediately
4. Iterate quickly

---

## Questions & Decisions

### Decision Log

| # | Question | Options | Decision | Date |
|---|----------|---------|----------|------|
| 1 | Data source | SerpAPI / RSS / Web scraping | RSS + scraping | 2025-10-30 |
| 2 | Frontend | React / Streamlit / Django | Streamlit | 2025-10-30 |
| 3 | Database | Firebase / PostgreSQL / SQLite | SQLite (MVP) | 2025-10-30 |
| 4 | Email | Resend / SendGrid / Gmail | Gmail SMTP (MVP) | 2025-10-30 |
| 5 | Deployment | Cloud Run / Railway / Local | Local (MVP) | 2025-10-30 |

### Open Questions (TBD)

- [ ] Which 5-10 RSS feeds to use? (Need URLs)
- [ ] What is Gmail app password? (Need setup guide)
- [ ] Where to get 100 ticker symbols for seed data? (Need list)

---

## Appendix A: RSS Feed List (Korean)

```json
[
  {
    "name": "한국경제",
    "url": "https://www.hankyung.com/feed/economy",
    "lang": "ko"
  },
  {
    "name": "매일경제",
    "url": "https://www.mk.co.kr/rss/30300001/",
    "lang": "ko"
  },
  {
    "name": "연합뉴스 - 경제",
    "url": "https://www.yonhapnewsagency.co.kr/rss/",
    "lang": "ko"
  }
]
```

---

## Appendix B: Ticker Seed List (Sample)

Top 20 for testing:
```
US Stocks: AAPL, MSFT, GOOGL, AMZN, NVDA, TSLA, META, AMD, INTC, QCOM
Korean Stocks: 005930.KS (삼성전자), 000660.KS (SK하이닉스), 035420.KS (NAVER)
ETFs: QQQ, SPY, VOO, SOXX (semiconductors), QTUM (quantum), BOTZ (robotics)
```

---

## Appendix C: Email Template Preview

**Subject**: [양자컴퓨터] 이번 주 핵심 포인트

**Body**:
```
━━━━━━━━━━━━━━━━━━━━━━━━━━
📊 6줄 요약

1. IBM이 10월 28일 433큐비트 '오스프리' 칩 발표, 전작 대비 3배 증가
2. 양자컴퓨팅 오류정정(QEC) 기술 돌파로 실용화 가능성 제기
3. Google, MS도 양자 클라우드 서비스 확대 중 (각각 54큐비트, 40큐비트)
4. 단, 상용화까지 5-10년 소요 예상, 단기 수익성 불투명
5. 2024년 CES에서 양자암호 통신 상용 제품 공개 예정
6. 투자자 체크리스트: IBM 실적, 관련 ETF(QTUM) 편입 기업 동향

⚠️ 리스크: 기술 성숙도 낮아 단기 변동성 높음, 규제 리스크 상존

━━━━━━━━━━━━━━━━━━━━━━━━━━
🔗 신뢰 링크 3개

1. IBM "양자컴퓨터 시대 온다"...433큐비트 칩 공개 — 한국경제
2. Quantum Computing: The Next Frontier — Bloomberg
3. 구글·MS, 양자 클라우드 경쟁 가속 — 매일경제

━━━━━━━━━━━━━━━━━━━━━━━━━━
💼 관련 종목/ETF

[IBM]
• 가격: $185.32 (+2.4%)
• 섹터: Technology
• 1M: +5.2% | 3M: +12.8% | 1Y: +34.1%

[QTUM - Defiance Quantum ETF]
• 가격: $68.45 (+1.8%)
• 유형: ETF
• 1M: +7.1% | 3M: +15.3% | 1Y: +42.7%
• 비용률: 0.40%

━━━━━━━━━━━━━━━━━━━━━━━━━━

※ 본 메일은 정보 제공 목적이며 투자 권유가 아닙니다.
데이터 출처: Yahoo Finance, 한국경제, Bloomberg

Keynopsis | support@keynopsis.com
```

---

*End of Master Plan*
