# 🚀 Quick Start Guide

## Prerequisites Checklist

Before running the MVP, make sure you have:

- [ ] **Python 3.11+** installed
- [ ] **OpenAI API Key** ([Get it here](https://platform.openai.com/api-keys))
- [ ] **Gmail App Password** ([Setup guide](https://support.google.com/accounts/answer/185833))

---

## Step-by-Step Setup (5 minutes)

### 1. Get Your API Keys

**OpenAI API Key:**
1. Go to https://platform.openai.com/api-keys
2. Click "Create new secret key"
3. Copy the key (starts with `sk-...`)
4. Add $5-10 credit to your account

**Gmail App Password:**
1. Go to https://myaccount.google.com/security
2. Enable "2-Step Verification" if not already on
3. Search for "App passwords"
4. Create password for "Mail"
5. Copy the 16-character password (e.g., `abcd efgh ijkl mnop`)

### 2. Configure Environment

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env with your favorite editor
nano .env  # or vim, code, etc.
```

**Required changes in `.env`:**
```bash
# Replace these values:
OPENAI_API_KEY=sk-your-actual-key-here
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=abcd efgh ijkl mnop  # Your 16-char app password

# Optional: Change default credentials
ADMIN_USERNAME=your-username
ADMIN_PASSWORD=your-secure-password
```

### 3. Launch the MVP

```bash
# Simply run the script:
./run_mvp.sh

# It will:
# ✅ Create virtual environment
# ✅ Install dependencies
# ✅ Initialize database
# ✅ Start Streamlit app
```

### 4. Access the Web Interface

1. Open browser: **http://localhost:8501**
2. Login with credentials from `.env` (default: `admin` / `changeme123`)
3. You're in! 🎉

---

## First Newsletter in 10 Minutes

### Step 1: Initialize (1 min)

1. Click **"Initialize Database"** in sidebar
2. Click **"Load Seed Data"** (loads 25 tickers)

### Step 2: Add Keywords (1 min)

1. Go to **Keywords** page
2. Add your first keyword:
   - Text: `양자컴퓨터` (or `AI`, `Tesla`, etc.)
   - Language: `ko` (or `en`)
   - Priority: `High`
3. Click "Add Keyword"

### Step 3: Collect Articles (3 min)

1. Go to **Collection** page
2. Select your keyword
3. Set days back: `7`
4. Click **"Start Collection"**
5. Wait while it fetches from RSS feeds (2-3 minutes)
6. You should see 10-50 articles collected

### Step 4: Generate Newsletter (2 min)

1. Go to **Generator** page
2. Click **"Calculate Scores"** (calculates topic relevance)
3. Find your keyword in the list
4. Click **"Generate Newsletter"** next to it
5. AI will create:
   - 6-line summary
   - Risk note
   - Top 3 links
   - Related stocks/ETFs
   - Trend chart

### Step 5: Send Email (1 min)

1. Go to **Send** page
2. Expand your newsletter
3. Review the preview
4. Enter your email in the recipient box
5. Click **"Send Now"**
6. Check your inbox! 📧

---

## Testing Email Setup

Before running the full workflow, test your email configuration:

1. Go to **Settings** page
2. Scroll to "Test Email" section
3. Enter your email
4. Click "Send Test Email"
5. You should receive a test email within 30 seconds

If it fails:
- Check `SMTP_USER` and `SMTP_PASSWORD` in `.env`
- Verify you're using Gmail App Password (not regular password)
- Make sure 2-Step Verification is enabled

---

## Common Issues & Solutions

### "OPENAI_API_KEY is not set"

**Problem:** `.env` file not loaded or key is wrong

**Solution:**
```bash
# Check .env file exists
ls -la .env

# Check key format (should start with sk-)
cat .env | grep OPENAI_API_KEY

# Make sure no spaces around =
OPENAI_API_KEY=sk-your-key  # Correct
OPENAI_API_KEY = sk-your-key  # Wrong!
```

### "SMTP authentication failed"

**Problem:** Not using Gmail App Password

**Solution:**
- DO NOT use your regular Gmail password
- MUST use 16-character App Password
- Format: `abcd efgh ijkl mnop` (with spaces is fine)

### "No articles collected"

**Possible causes:**
1. Keyword is too specific → Try broader terms
2. RSS feeds are down → Try again in 1 hour
3. No recent news → Try different keyword

**Debug:**
```bash
# Check logs
tail -n 50 data/keynopsis.log

# Test collector directly
python -m app.services.collector
```

### Port 8501 already in use

**Problem:** Another Streamlit app is running

**Solution:**
```bash
# Find process using port 8501
lsof -i :8501

# Kill it
kill -9 <PID>

# Or use different port
streamlit run app/main.py --server.port=8502
```

---

## Cost Tracking

After running for a day, check your costs:

**OpenAI Usage:**
1. Go to https://platform.openai.com/usage
2. Check today's usage (should be <$0.50)

**Gmail:**
- Free up to 500 emails/day
- Check in Gmail settings if concerned

**Expected MVP costs:**
- 10 newsletters: ~$0.30
- 50 newsletters: ~$1.50
- 100 newsletters: ~$3.00

All per month!

---

## What's Next?

### After Your First Newsletter

1. **Add more keywords:**
   - Try different topics
   - Mix Korean and English

2. **Customize settings:**
   - Edit `.env` for different collection intervals
   - Adjust `MAX_ARTICLES_PER_KEYWORD`

3. **Schedule regular runs:**
   - Create a cron job (Linux/Mac):
     ```bash
     # Collect articles daily at 8 AM
     0 8 * * * cd /path/to/project && ./run_mvp.sh
     ```

4. **Build subscriber list:**
   - Start with 5-10 test users
   - Gather feedback
   - Iterate on content quality

### When to Scale Up

Consider upgrading from MVP when:
- ✅ More than 50 subscribers
- ✅ Need automated daily sending
- ✅ Want cloud accessibility
- ✅ Require analytics/tracking

See `plan/masterplan.md` Section "Migration to Production" for upgrade path.

---

## Getting Help

**Documentation:**
- 📖 **Full Guide:** `README.md`
- 🏗️ **Architecture:** `plan/masterplan.md`
- 📋 **Requirements:** `keyword-market-newsletter-PRD.md`

**Troubleshooting:**
- Check logs: `data/keynopsis.log`
- Test services individually (see README)
- Review `.env` configuration

**Support:**
- Open GitHub issue
- Email: support@keynopsis.com

---

## Success Checklist

After following this guide, you should be able to:

- [x] Run the app on localhost:8501
- [x] Login to the dashboard
- [x] Add and manage keywords
- [x] Collect articles from RSS feeds
- [x] Generate AI-powered newsletters
- [x] Send emails to yourself
- [x] See trend charts and asset cards

**If all checked: Congratulations! Your MVP is working! 🎉**

---

<div align="center">

**Need help?** [Open an issue](https://github.com/yourusername/keynopsis/issues) | **Want to contribute?** [See README](README.md)

Made with ❤️ for smarter investing

</div>
