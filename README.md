# Keynopsis - Keyword-based Newsletter Generator (MVP)

<div align="center">

📰 **Automated newsletter generation powered by AI**

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.29+-red.svg)](https://streamlit.io)
[![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4o--mini-green.svg)](https://platform.openai.com)

</div>

---

## 📋 Overview

Keynopsis is a web-based MVP that automatically:

1. ✅ Collects news articles from RSS feeds based on keywords (e.g., "양자컴퓨터", "AI 반도체")
2. ✅ Scores and ranks topics by relevance and recency
3. ✅ Generates 6-line summaries using OpenAI GPT-4o-mini
4. ✅ Matches related stocks and ETFs from a ticker dictionary
5. ✅ Creates trend charts and visualizations
6. ✅ Sends formatted email newsletters via Gmail SMTP

**Target Use Case**: Weekly/bi-weekly curated newsletters for personal investment research.

---

## 🎯 Features

### Core Functionality

- **Keyword Management**: Add/remove keywords to track specific topics
- **Automated Collection**: Fetch articles from 5+ RSS feeds (Korean + English)
- **Smart Scoring**: Rank topics by volume, freshness, and source credibility
- **AI Summaries**: Generate 6-line summaries with risk notes using LLM
- **Asset Matching**: Automatically find related stocks/ETFs from 25+ ticker database
- **Visualizations**: Generate trend charts showing mention volume over time
- **Email Delivery**: Send professional HTML newsletters via Gmail

### User Interface

- **Web Dashboard**: Streamlit-based UI for managing the entire workflow
- **Real-time Preview**: See newsletter preview before sending
- **Manual Approval**: Review and edit content before distribution
- **Test Mode**: Send test emails to verify configuration

---

## 🚀 Quick Start

### Prerequisites

- Python 3.11 or higher
- OpenAI API key ([Get one here](https://platform.openai.com/api-keys))
- Gmail account with App Password ([Setup guide](https://support.google.com/accounts/answer/185833))

### Installation

1. **Clone the repository** (or navigate to project directory):
   ```bash
   cd project-keynopsis
   ```

2. **Run the setup script**:
   ```bash
   ./run_mvp.sh
   ```

   The script will:
   - Create a virtual environment
   - Install dependencies
   - Initialize the database
   - Start the Streamlit web app

3. **First-time setup**:
   - The script will create a `.env` file from `.env.example`
   - Edit `.env` and add your API keys:
     ```bash
     OPENAI_API_KEY=sk-your-key-here
     SMTP_USER=your-email@gmail.com
     SMTP_PASSWORD=your-app-password
     ```
   - Run `./run_mvp.sh` again

4. **Access the web interface**:
   - Open browser: http://localhost:8501
   - Login with default credentials:
     - Username: `admin`
     - Password: `changeme123`

---

## 📖 Usage Guide

### Step 1: Initialize Setup

1. Click **"Initialize Database"** in the sidebar (first time only)
2. Click **"Load Seed Data"** to import 25 pre-configured tickers

### Step 2: Add Keywords

1. Go to **Keywords** page
2. Add keywords you want to track:
   - Examples: "양자컴퓨터", "AI 반도체", "2차전지", "quantum computing"
   - Set priority (High/Medium/Low)
   - Choose language (Korean/English)

### Step 3: Collect Articles

1. Go to **Collection** page
2. Select keywords to collect articles for
3. Choose how many days back to search (1-30 days)
4. Click **"Start Collection"**
5. Wait for RSS feeds to be fetched (2-5 minutes)

### Step 4: Generate Newsletter

1. Go to **Generator** page
2. Click **"Calculate Scores"** to rank topics
3. Review top topics by score
4. Click **"Generate Newsletter"** for desired topic
5. AI will create:
   - 6-line summary
   - Risk note
   - Top 3 article links
   - 2-4 related stocks/ETFs
   - Trend chart

### Step 5: Send Email

1. Go to **Send** page
2. Review newsletter preview
3. Enter recipient emails (one per line)
4. Click **"Send Now"**
5. Check your inbox!

---

## 🗂️ Project Structure

```
project-keynopsis/
├── app/
│   ├── main.py                    # Streamlit web app (entry point)
│   ├── models/
│   │   └── database.py            # SQLAlchemy ORM models
│   ├── services/
│   │   ├── collector.py           # Article collection from RSS
│   │   ├── scorer.py              # Topic scoring logic
│   │   ├── generator.py           # LLM-powered newsletter generation
│   │   ├── visualizer.py          # Chart generation
│   │   └── sender.py              # Email sending via SMTP
│   ├── utils/
│   │   ├── config.py              # Configuration loader
│   │   ├── logger.py              # Logging setup
│   │   └── prompts.py             # LLM prompts
│   └── templates/
│       └── newsletter.html        # Email template
├── data/
│   ├── keynopsis.db               # SQLite database (auto-created)
│   ├── images/                    # Generated charts
│   └── ticker_seed.json           # Initial ticker dictionary
├── plan/
│   └── masterplan.md              # Technical design document
├── .env                           # Environment variables (create from .env.example)
├── requirements.txt               # Python dependencies
├── run_mvp.sh                     # Launch script
└── README.md                      # This file
```

---

## ⚙️ Configuration

### Environment Variables (`.env`)

| Variable | Description | Example |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key | `sk-proj-...` |
| `SMTP_USER` | Gmail email address | `your-email@gmail.com` |
| `SMTP_PASSWORD` | Gmail app password | `abcd efgh ijkl mnop` |
| `ADMIN_USERNAME` | Dashboard login username | `admin` |
| `ADMIN_PASSWORD` | Dashboard login password | `changeme123` |
| `LLM_MODEL` | OpenAI model to use | `gpt-4o-mini` |
| `MAX_ARTICLES_PER_KEYWORD` | Max articles to collect | `50` |
| `COLLECTION_DAYS_BACK` | Days to look back | `7` |

### Gmail App Password Setup

1. Go to Google Account → Security
2. Enable 2-Step Verification
3. Go to App Passwords
4. Create password for "Mail"
5. Copy the 16-character password
6. Paste into `.env` as `SMTP_PASSWORD`

---

## 📊 Cost Estimate

**Monthly costs** for MVP (10 newsletters, 50 recipients):

| Service | Cost | Notes |
|---------|------|-------|
| RSS Feeds | ₩0 | Free public feeds |
| OpenAI API | ₩600 | ~$0.50/month (GPT-4o-mini) |
| Yahoo Finance | ₩0 | Free API |
| Gmail SMTP | ₩0 | 500 emails/day limit |
| Local Hosting | ₩0 | Runs on localhost |
| **Total** | **₩600/month** | **~$0.50/month** |

**Compared to paid services**: 99% cheaper than SerpAPI + cloud hosting alternatives.

---

## 🧪 Testing

### Test Individual Services

```bash
# Test article collector
python -m app.services.collector

# Test topic scorer
python -m app.services.scorer

# Test newsletter generator (requires articles)
python -m app.services.generator

# Test visualizer
python -m app.services.visualizer

# Test email sender
python -m app.services.sender
```

### Run Full Test

1. Add a test keyword (e.g., "AI")
2. Collect articles (wait 2-3 minutes)
3. Generate newsletter
4. Send to your own email

---

## 🐛 Troubleshooting

### "OPENAI_API_KEY is not set"

- Check that `.env` file exists and contains valid API key
- Ensure no extra spaces around `=` in `.env`
- Verify key starts with `sk-`

### "SMTP authentication failed"

- Make sure you're using Gmail **App Password**, not regular password
- Check that 2-Step Verification is enabled on Google Account
- Verify email and password are correct in `.env`

### "No articles collected"

- RSS feeds may be temporarily down (try again later)
- Keyword may be too specific (try broader terms)
- Check `data/keynopsis.log` for error details

### "Failed to generate summary"

- Check OpenAI API quota/balance
- Ensure you have valid API key
- Try with a different keyword (some may not have enough articles)

### Database is locked

- Close all other instances of the app
- Delete `data/keynopsis.db` and re-initialize

---

## 📈 Roadmap

### Planned Features (Post-MVP)

- [ ] Automated scheduling (cron jobs for daily collection)
- [ ] Multi-user support with email subscription management
- [ ] Cloud deployment (Google Cloud Run / Railway)
- [ ] Advanced NER for better ticker matching
- [ ] Click tracking and analytics
- [ ] A/B testing for email content
- [ ] Slack/Discord integration
- [ ] Export to PDF
- [ ] Multi-language support

### Migration Path

When ready to scale beyond 50 subscribers:

1. **Database**: SQLite → PostgreSQL / Firebase
2. **Email**: Gmail → Resend / SendGrid
3. **Hosting**: Local → Cloud Run / Railway
4. **Scheduler**: Manual → Cloud Scheduler / Celery

Estimated cost at 500 subscribers: ~₩100,000/month ($80/month)

---

## 📄 Documentation

- **[Master Plan](plan/masterplan.md)**: Detailed technical design and architecture
- **[PRD](keyword-market-newsletter-PRD.md)**: Full product requirements
- **[Technical Design](technical-design-document.md)**: Complete system specifications
- **[TODOs](TODOS.md)**: Implementation checklist

---

## 🤝 Contributing

This is an MVP project. Contributions welcome!

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

---

## ⚖️ License

MIT License - see LICENSE file for details.

---

## 📞 Support

- **Issues**: Open a GitHub issue
- **Email**: support@keynopsis.com
- **Documentation**: See `/plan/masterplan.md`

---

## 🙏 Acknowledgments

- **Data Sources**: RSS feeds from 한국경제, 매일경제, 연합뉴스, Bloomberg, Reuters
- **APIs**: OpenAI GPT-4o-mini, Yahoo Finance
- **Frameworks**: Streamlit, SQLAlchemy, FastAPI patterns

---

<div align="center">

**Made with ❤️ for smarter investing**

[⭐ Star on GitHub](https://github.com/yourusername/keynopsis) | [📖 Read the Docs](plan/masterplan.md) | [🐛 Report Bug](https://github.com/yourusername/keynopsis/issues)

</div>
