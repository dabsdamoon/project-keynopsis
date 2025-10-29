# Implementation TODOs
**Project**: Keyword-based Visual Stock Market Newsletter (MVP)
**Source**: Technical Design Document Sections 5-12
**Created**: 2025-10-30

---

## 📋 Table of Contents
- [Section 5: System Architecture](#section-5-system-architecture)
- [Section 6: API Specifications](#section-6-api-specifications)
- [Section 7: LLM Integration](#section-7-llm-integration)
- [Section 8: Email Delivery System](#section-8-email-delivery-system)
- [Section 9: Scheduler & Job Management](#section-9-scheduler--job-management)
- [Section 10: Cost Estimation](#section-10-cost-estimation)
- [Section 11: Error Handling & Monitoring](#section-11-error-handling--monitoring)
- [Section 12: Security & Compliance](#section-12-security--compliance)

---

## Section 5: System Architecture

### 5.1 Component Development
- [ ] **Collector Service** (`services/collector/main.py`)
  - [ ] Create FastAPI endpoint `/collect`
  - [ ] Implement SerpAPI client wrapper
  - [ ] Implement RSS parser for Korean news sources
  - [ ] Add URL deduplication logic (SHA-256 hash)
  - [ ] Integrate LLM for entity extraction (light prompt)
  - [ ] Write to Firestore `articles` collection
  - [ ] Add error handling for API timeouts
  - [ ] Test: Collect 50+ articles for "양자컴퓨터" keyword

- [ ] **Scorer Service** (`services/scorer/main.py`)
  - [ ] Create FastAPI endpoint `/score`
  - [ ] Implement volume calculation (7-day window)
  - [ ] Implement delta calculation (week-over-week comparison)
  - [ ] Implement freshness score (time decay function)
  - [ ] Calculate composite score: `0.4*Volume + 0.3*Delta + 0.2*SourceCred + 0.1*Freshness`
  - [ ] Extract top co-occurring terms using PMI algorithm
  - [ ] Write to Firestore `topic_snapshots` collection
  - [ ] Test: Verify score increases with more articles

- [ ] **Generator Service** (`services/generator/main.py`)
  - [ ] Create FastAPI endpoint `/generate`
  - [ ] Implement link selection with diversity check (max 1 per domain)
  - [ ] Call OpenAI API with 6-line summary prompt
  - [ ] Extract tickers from article text using NER
  - [ ] Lookup `ticker_dictionary` for ETF matches
  - [ ] Fetch latest prices from Yahoo Finance API
  - [ ] Create draft `newsletter_issue` in Firestore
  - [ ] Add token limit controls (max 4,000 input tokens)
  - [ ] Test: Generate 3 newsletters, manually review quality

- [ ] **Visualizer Service** (`services/visualizer/main.py`)
  - [ ] Create FastAPI endpoint `/visualize`
  - [ ] Generate trend chart using matplotlib (30-day line chart)
  - [ ] Generate keyword network using networkx + plotly (top 15 terms)
  - [ ] Generate asset cards using PIL/Pillow (custom template)
  - [ ] Upload images to Firebase Storage
  - [ ] Update `newsletter_issues` with image URLs
  - [ ] Test: Verify images render in Gmail/Outlook/Naver Mail

- [ ] **Sender Service** (`services/sender/main.py`)
  - [ ] Create FastAPI endpoint `/send`
  - [ ] Load Jinja2 email template
  - [ ] Query subscribers filtered by keyword preference
  - [ ] Batch send via Resend API with rate limiting (10 emails/sec)
  - [ ] Add UTM parameters to all links
  - [ ] Update issue status to "sent"
  - [ ] Log delivery status to Firestore metrics
  - [ ] Test: Send to 5 test emails, verify delivery

### 5.2 Deployment
- [ ] **Set up Google Cloud Project**
  - [ ] Enable Cloud Run API
  - [ ] Enable Secret Manager API
  - [ ] Enable Cloud Scheduler API
  - [ ] Enable Firestore API
  - [ ] Set up billing alerts (₩150,000 threshold)

- [ ] **Deploy each service to Cloud Run**
  - [ ] Write `Dockerfile` for each service
  - [ ] Configure Cloud Run settings:
    - Collector: 1GB memory, 600s timeout, min 0 instances
    - Scorer: 512MB memory, 300s timeout
    - Generator: 1GB memory, 900s timeout
    - Visualizer: 1GB memory, 300s timeout
    - Sender: 512MB memory, 600s timeout
  - [ ] Set environment variables (use Secret Manager)
  - [ ] Test each service endpoint manually

- [ ] **Create deployment script**
  - [ ] Write `infrastructure/cloud_run_deploy.sh`
  - [ ] Add commands for building Docker images
  - [ ] Add commands for pushing to Google Container Registry
  - [ ] Add commands for deploying to Cloud Run

---

## Section 6: API Specifications

### 6.1 Admin Dashboard Backend
- [ ] **Choose framework**
  - [ ] Option A: Streamlit (ultra-fast MVP, 2 days)
  - [ ] Option B: FastAPI + React (polished, 2 weeks)
  - [ ] Decision: _____________ (fill in your choice)

- [ ] **Implement API endpoints**
  - [ ] `GET /api/issues?status=draft` - List pending issues
  - [ ] `GET /api/issues/{issue_id}` - Get full issue with preview
  - [ ] `PUT /api/issues/{issue_id}/approve` - Mark as approved
  - [ ] `PUT /api/issues/{issue_id}/edit` - Allow manual editing
  - [ ] `POST /api/issues/{issue_id}/send` - Trigger immediate send
  - [ ] `GET /api/health` - Health check endpoint

- [ ] **Add authentication**
  - [ ] Set up Firebase Auth (email/password)
  - [ ] Create admin user accounts
  - [ ] Add JWT token verification middleware
  - [ ] Test: Login and access dashboard

- [ ] **Create basic UI**
  - [ ] Dashboard homepage (show today's issues)
  - [ ] Issue preview page (summary + links + assets)
  - [ ] Edit form (modify summary text)
  - [ ] Approve/Send buttons
  - [ ] Test: Edit and send a newsletter through UI

---

## Section 7: LLM Integration

### 7.1 Setup
- [ ] **Create OpenAI account**
  - [ ] Sign up at https://platform.openai.com
  - [ ] Add payment method
  - [ ] Generate API key
  - [ ] Store key in Google Secret Manager
  - [ ] Set usage limits ($50/month)

- [ ] **Install libraries**
  - [ ] Add `openai==1.3.5` to requirements.txt
  - [ ] Add `langchain==0.0.340` (optional, for advanced features)

### 7.2 Prompt Engineering
- [ ] **Create summary generation prompt**
  - [ ] Write prompt template in `services/generator/prompts/summary_prompt.py`
  - [ ] Include 6-line structure instructions
  - [ ] Add examples (few-shot learning)
  - [ ] Test with 10 different articles
  - [ ] Iterate based on quality (aim for 90% accuracy)

- [ ] **Create entity extraction prompt**
  - [ ] Write prompt template in `services/collector/prompts/entity_prompt.py`
  - [ ] Define output JSON schema
  - [ ] Include theme taxonomy list
  - [ ] Test with Korean + English articles
  - [ ] Verify ticker extraction accuracy (>95%)

- [ ] **Implement LLM client wrapper**
  - [ ] Create `services/generator/llm_client.py`
  - [ ] Add retry logic (3 attempts with exponential backoff)
  - [ ] Add timeout handling (30 seconds)
  - [ ] Add token counting (track usage)
  - [ ] Add response validation (check JSON structure)
  - [ ] Implement fallback (extractive summary if API fails)

### 7.3 Cost Control
- [ ] **Implement token limits**
  - [ ] Truncate articles to 4,000 tokens max
  - [ ] Use `tiktoken` library to count tokens before API call
  - [ ] Log token usage per request

- [ ] **Add caching layer**
  - [ ] Cache summaries in Firestore for 24 hours
  - [ ] Check cache before making API call
  - [ ] Use article URL hash as cache key

- [ ] **Set up monitoring**
  - [ ] Track daily LLM cost in Firestore `cost_tracking` collection
  - [ ] Create alert if daily cost > ₩1,000
  - [ ] Generate weekly cost report

---

## Section 8: Email Delivery System

### 8.1 Resend Setup
- [ ] **Create Resend account**
  - [ ] Sign up at https://resend.com
  - [ ] Verify email address
  - [ ] Generate API key
  - [ ] Store key in Google Secret Manager

- [ ] **Configure domain**
  - [ ] Buy domain (e.g., `keynopsis.com`) if not already owned
  - [ ] Add DNS records (SPF, DKIM, DMARC) for email authentication
  - [ ] Verify domain in Resend dashboard
  - [ ] Test: Send test email from `newsletter@keynopsis.com`

- [ ] **Install Resend library**
  - [ ] Add `resend==0.8.0` to requirements.txt
  - [ ] Create `services/sender/email_client.py` wrapper

### 8.2 Email Template
- [ ] **Design HTML template**
  - [ ] Create `services/sender/templates/newsletter.html`
  - [ ] Use inline CSS (for email client compatibility)
  - [ ] Add responsive design (mobile-friendly)
  - [ ] Include placeholders: `{{ keyword }}`, `{{ summary_html }}`, `{{ links }}`, `{{ assets }}`
  - [ ] Add footer with disclaimer + unsubscribe link
  - [ ] Test rendering in:
    - [ ] Gmail (desktop + mobile)
    - [ ] Outlook (desktop)
    - [ ] Naver Mail
    - [ ] Apple Mail

- [ ] **Create Jinja2 rendering function**
  - [ ] Install `jinja2==3.1.2`
  - [ ] Write `render_template(issue_data)` function
  - [ ] Handle Korean text encoding properly (UTF-8)
  - [ ] Test: Render sample newsletter with real data

### 8.3 Sending Logic
- [ ] **Implement batch sending**
  - [ ] Query subscribers from Firestore (filter by keyword + status)
  - [ ] Loop through subscribers with rate limiting (0.1s delay)
  - [ ] Handle errors (log failed sends, retry once)
  - [ ] Update `newsletter_issues.metrics` after completion

- [ ] **Add UTM tracking**
  - [ ] Append UTM parameters to all article links:
    - `utm_source=keynopsis_newsletter`
    - `utm_medium=email`
    - `utm_campaign={{ issue_id }}`
    - `utm_content={{ link_index }}`
  - [ ] Test: Click link and verify parameters in URL

- [ ] **Set up webhooks**
  - [ ] Configure Resend webhook endpoint (`POST /webhooks/resend`)
  - [ ] Handle events: `email.delivered`, `email.opened`, `email.clicked`
  - [ ] Update Firestore metrics on each event
  - [ ] Test: Send email, open it, verify metric updates

### 8.4 Unsubscribe Functionality
- [ ] **Create unsubscribe endpoint**
  - [ ] Endpoint: `GET /unsubscribe?email={email}&token={token}`
  - [ ] Verify token (HMAC signature)
  - [ ] Update user status to "unsubscribed" in Firestore
  - [ ] Show confirmation page
  - [ ] Test: Click unsubscribe link, verify no more emails sent

- [ ] **Add preference center (optional)**
  - [ ] Page: `GET /preferences?email={email}&token={token}`
  - [ ] Allow users to:
    - [ ] Change frequency (daily → twice weekly)
    - [ ] Add/remove keywords
    - [ ] Pause temporarily
  - [ ] Save changes to Firestore

---

## Section 9: Scheduler & Job Management

### 9.1 Cloud Scheduler Setup
- [ ] **Create scheduler jobs**
  - [ ] Job 1: `collect-articles`
    - Schedule: `0 */6 * * *` (every 6 hours)
    - Target: Collector service URL
    - Timezone: Asia/Seoul
  - [ ] Job 2: `score-topics`
    - Schedule: `0 8 * * *` (8 AM daily)
    - Target: Scorer service URL
  - [ ] Job 3: `generate-newsletters`
    - Schedule: `0 9 * * TUE,THU` (Tuesday & Thursday 9 AM)
    - Target: Generator service URL
  - [ ] Job 4: `auto-send`
    - Schedule: `0 18 * * TUE,THU` (6 PM same days)
    - Target: Sender service URL

- [ ] **Configure retry policy**
  - [ ] Set max retries: 3
  - [ ] Set retry interval: Exponential backoff (1min, 2min, 4min)
  - [ ] Test: Intentionally fail a job, verify retry behavior

- [ ] **Write configuration file**
  - [ ] Create `infrastructure/scheduler_jobs.yaml`
  - [ ] Document each job's purpose and schedule
  - [ ] Add commands to create jobs via `gcloud` CLI

### 9.2 Manual Triggers
- [ ] **Add manual trigger endpoints**
  - [ ] `POST /api/trigger/collect` - Manual collection trigger
  - [ ] `POST /api/trigger/score` - Manual scoring trigger
  - [ ] `POST /api/trigger/generate` - Manual generation trigger
  - [ ] Add authentication check (admin only)

- [ ] **Add "Run Now" buttons to dashboard**
  - [ ] Collector: "Collect Articles Now"
  - [ ] Scorer: "Recalculate Scores"
  - [ ] Generator: "Regenerate Newsletter"
  - [ ] Sender: "Send Immediately"
  - [ ] Show loading spinner during execution
  - [ ] Display result (success/error message)

---

## Section 10: Cost Estimation

### 10.1 Initial Setup
- [ ] **Create cost tracking spreadsheet**
  - [ ] Column A: Service name
  - [ ] Column B: Unit cost
  - [ ] Column C: Expected usage
  - [ ] Column D: Monthly cost (auto-calculate)
  - [ ] Add row for each service (SerpAPI, OpenAI, Cloud Run, etc.)
  - [ ] Total at bottom

- [ ] **Set up budget alerts**
  - [ ] Google Cloud Console → Billing → Budgets
  - [ ] Create budget: ₩150,000/month
  - [ ] Alert thresholds: 50%, 80%, 100%
  - [ ] Notification: Email to admin

### 10.2 Cost Monitoring
- [ ] **Implement cost tracking in Firestore**
  - [ ] Create `cost_tracking` collection
  - [ ] Log costs daily:
    ```javascript
    {
      date: "2025-10-30",
      serpapi_calls: 120,
      serpapi_cost: 2400,  // KRW
      openai_tokens: 150000,
      openai_cost: 200,
      resend_emails: 400,
      resend_cost: 0,
      total_cost: 2600
    }
    ```
  - [ ] Create daily Cloud Function to aggregate costs

- [ ] **Create cost dashboard**
  - [ ] Show daily/weekly/monthly costs
  - [ ] Chart: Cost trend over time
  - [ ] Highlight: Most expensive service
  - [ ] Alert if approaching budget

### 10.3 Cost Optimization
- [ ] **Evaluate cheaper alternatives**
  - [ ] Test Bing Search API ($5/month) vs SerpAPI ($50/month)
  - [ ] Compare quality: Same articles found?
  - [ ] Decision: Switch if quality is >90% similar

- [ ] **Implement aggressive caching**
  - [ ] Cache article content for 7 days (avoid re-fetching)
  - [ ] Cache LLM responses for 24 hours
  - [ ] Cache Yahoo Finance data for 1 hour
  - [ ] Measure: Reduction in API calls (target: 30% reduction)

- [ ] **Optimize LLM usage**
  - [ ] Use prompt caching (OpenAI feature)
  - [ ] Reduce input tokens (smarter article selection)
  - [ ] Test GPT-4o-mini vs Claude Haiku (price comparison)

---

## Section 11: Error Handling & Monitoring

### 11.1 Error Handling Implementation
- [ ] **Define error scenarios**
  - [ ] Scenario 1: SerpAPI timeout (>30s)
    - Response: Fall back to RSS feeds only
  - [ ] Scenario 2: OpenAI rate limit hit
    - Response: Use cached summary from previous day, log warning
  - [ ] Scenario 3: No articles found for keyword
    - Response: Send "No major updates" email, suggest related keywords
  - [ ] Scenario 4: Email bounce (invalid address)
    - Response: Mark user as "bounced", retry once after 24h
  - [ ] Scenario 5: Ticker lookup fails
    - Response: Skip asset, show only found ones (min 2 required)

- [ ] **Implement error handlers in each service**
  - [ ] Add try-catch blocks around API calls
  - [ ] Log errors with context (service name, issue_id, keyword)
  - [ ] Return graceful error messages (no stack traces to users)
  - [ ] Test: Simulate each error, verify handling

### 11.2 Logging Setup
- [ ] **Configure structured logging**
  - [ ] Install `google-cloud-logging==3.8.0`
  - [ ] Create logger wrapper (`utils/logger.py`)
  - [ ] Log format:
    ```python
    {
      "timestamp": "2025-10-30T12:34:56Z",
      "severity": "INFO",  # or ERROR, WARNING
      "service": "collector",
      "message": "Collected 47 articles",
      "context": {
        "keyword": "양자컴퓨터",
        "article_count": 47,
        "duration_seconds": 8.3
      }
    }
    ```

- [ ] **Add logging to critical points**
  - [ ] Start of each service execution
  - [ ] API call start/end (with timing)
  - [ ] Database writes
  - [ ] Errors (with full context)
  - [ ] End of execution (success/failure)

### 11.3 Monitoring & Alerting
- [ ] **Set up Cloud Monitoring dashboards**
  - [ ] Dashboard 1: Service Health
    - Uptime per service
    - Request count per hour
    - Average response time
  - [ ] Dashboard 2: Content Metrics
    - Articles collected per day
    - Newsletters generated per week
    - Emails sent per day
  - [ ] Dashboard 3: Error Rates
    - Error count per service
    - Failed email sends
    - API timeout rate

- [ ] **Create alert policies**
  - [ ] Alert 1: High error rate
    - Condition: Error count > 5 in 10 minutes
    - Notification: Email to `admin@keynopsis.com`
  - [ ] Alert 2: No emails sent
    - Condition: `newsletter_issues.sent_count == 0` at 8 PM on send day
    - Notification: Email + SMS
  - [ ] Alert 3: API cost spike
    - Condition: Daily cost > ₩10,000
    - Notification: Email
  - [ ] Alert 4: Service down
    - Condition: Health check fails 3 times in row
    - Notification: Email immediately

- [ ] **Implement health check endpoint**
  - [ ] Endpoint: `GET /health` for each service
  - [ ] Checks:
    - [ ] Firestore connection (query test document)
    - [ ] SerpAPI quota remaining
    - [ ] OpenAI API status
    - [ ] Last successful collection time
  - [ ] Return status: `{"status": "ok", "details": {...}}`
  - [ ] Set up uptime monitoring (ping every 5 minutes)

### 11.4 Incident Response Plan
- [ ] **Document runbook**
  - [ ] Create `docs/incident-response.md`
  - [ ] For each error type, document:
    - Symptoms (how to detect)
    - Diagnosis steps (logs to check)
    - Resolution steps (commands to run)
    - Prevention (how to avoid in future)

- [ ] **Create emergency contacts list**
  - [ ] Primary: [Your email]
  - [ ] Secondary: [Backup person]
  - [ ] Escalation: [Manager/CTO if applicable]

---

## Section 12: Security & Compliance

### 12.1 API Key Management
- [ ] **Set up Google Secret Manager**
  - [ ] Enable Secret Manager API
  - [ ] Create secrets:
    - [ ] `openai-api-key`
    - [ ] `serpapi-key`
    - [ ] `resend-api-key`
    - [ ] `firebase-credentials` (service account JSON)
  - [ ] Grant access to Cloud Run service accounts

- [ ] **Implement secret access function**
  - [ ] Create `utils/secrets.py`
  - [ ] Function: `get_secret(secret_id)`
  - [ ] Add caching (load once per service start)
  - [ ] Test: Retrieve and use each secret

- [ ] **Remove hardcoded keys**
  - [ ] Search codebase for API keys (regex: `[A-Za-z0-9_-]{32,}`)
  - [ ] Replace with `get_secret()` calls
  - [ ] Add `.env.example` file (with placeholder values)
  - [ ] Update `.gitignore` to exclude `.env`

- [ ] **Plan secret rotation**
  - [ ] Schedule: Rotate all keys every 90 days
  - [ ] Process: Generate new key → Update Secret Manager → Delete old key
  - [ ] Document in `docs/security-procedures.md`

### 12.2 User Data Protection (GDPR/PIPA)
- [ ] **Implement consent flow**
  - [ ] Sign-up form with checkbox: "I agree to receive newsletters"
  - [ ] Send confirmation email (double opt-in)
  - [ ] Only send newsletters after email confirmation
  - [ ] Store consent timestamp in Firestore

- [ ] **Add data access endpoint**
  - [ ] Endpoint: `POST /api/user/export`
  - [ ] Input: Email + verification token
  - [ ] Output: JSON with all user data
  - [ ] Include: User profile, keyword preferences, newsletters received, click events
  - [ ] Test: Request export, verify completeness

- [ ] **Add data deletion endpoint**
  - [ ] Endpoint: `POST /api/user/delete`
  - [ ] Input: Email + verification token
  - [ ] Process:
    - [ ] Mark user as "deleted" (don't hard delete immediately)
    - [ ] Anonymize email (replace with `deleted_user_{hash}`)
    - [ ] Remove personal data (keep anonymous analytics)
    - [ ] Hard delete after 30 days (compliance requirement)
  - [ ] Test: Delete account, verify no emails sent

- [ ] **Create privacy policy**
  - [ ] Document: `docs/privacy-policy.md`
  - [ ] Sections:
    - What data we collect (email, keywords, clicks)
    - Why we collect it (to send newsletters)
    - How we protect it (encryption, access control)
    - User rights (access, deletion, portability)
    - Contact info (support@keynopsis.com)
  - [ ] Review with legal counsel (if available)
  - [ ] Publish at: `https://keynopsis.com/privacy`

- [ ] **Create terms of service**
  - [ ] Document: `docs/terms-of-service.md`
  - [ ] Sections:
    - Service description
    - User responsibilities (accurate email, no abuse)
    - Disclaimer (not investment advice)
    - Termination rights
    - Liability limitations
  - [ ] Publish at: `https://keynopsis.com/terms`

### 12.3 Content Compliance
- [ ] **Add disclaimer to every email**
  - [ ] Text (in Korean):
    ```
    ※ 본 뉴스레터는 공개된 정보를 기반으로 한 참고 자료이며,
    특정 종목의 매수·매도를 권유하는 것이 아닙니다.
    투자 결정은 본인의 판단과 책임하에 이루어져야 합니다.

    데이터 출처: [명시된 뉴스 소스], Yahoo Finance
    서비스 제공: [회사명]
    문의: support@keynopsis.com
    ```
  - [ ] Place in email footer (visible without scrolling)
  - [ ] Test: Verify disclaimer appears in all emails

- [ ] **Verify copyright compliance**
  - [ ] Check: Are we using only titles + snippets? (Yes = OK)
  - [ ] Check: Do we link to original sources? (Yes = OK)
  - [ ] Check: Are we respecting `robots.txt`? (Test with each source)
  - [ ] Document sources used in `docs/data-sources.md`

- [ ] **Add source attribution**
  - [ ] In each newsletter, list all news sources used
  - [ ] Format: "데이터 출처: 한국경제, Bloomberg, Reuters"
  - [ ] Link to original articles (not copying full text)

### 12.4 Security Audit
- [ ] **Check for exposed secrets**
  - [ ] Run: `git log -p | grep -i "api_key"` (search history)
  - [ ] Use tool: `truffleHog` or `git-secrets`
  - [ ] If found: Rotate all exposed keys immediately

- [ ] **Review authentication**
  - [ ] Admin dashboard: Requires login? (Yes = OK)
  - [ ] API endpoints: Require authentication? (Yes = OK)
  - [ ] Public endpoints: Only unsubscribe/preferences (OK)

- [ ] **Enable Firestore security rules**
  - [ ] Rule: Only authenticated services can write
  - [ ] Rule: Users can only read their own data
  - [ ] Rule: No public write access
  - [ ] Test: Try to write from unauthenticated client (should fail)

- [ ] **Set up HTTPS only**
  - [ ] Cloud Run: Force HTTPS (default, verify)
  - [ ] Admin dashboard: Redirect HTTP → HTTPS
  - [ ] Email links: Use `https://` not `http://`

- [ ] **Enable Cloud Armor (optional, if DDoS risk)**
  - [ ] Configure rate limiting (100 requests/minute per IP)
  - [ ] Block suspicious IPs automatically
  - [ ] Cost: Free tier available, ~₩10,000/month with moderate traffic

---

## 📊 Progress Tracking

### Quick Stats
- **Total TODOs**: 200+
- **Estimated Time**: 8 weeks for MVP
- **Priority Sections**:
  - 🔴 High: Section 5 (Architecture), Section 7 (LLM), Section 8 (Email)
  - 🟡 Medium: Section 9 (Scheduler), Section 11 (Monitoring)
  - 🟢 Low: Section 10 (Cost Tracking), Section 12 (Compliance)

### Completion Checklist
- [ ] Section 5: System Architecture (0/XX tasks)
- [ ] Section 6: API Specifications (0/XX tasks)
- [ ] Section 7: LLM Integration (0/XX tasks)
- [ ] Section 8: Email Delivery System (0/XX tasks)
- [ ] Section 9: Scheduler & Job Management (0/XX tasks)
- [ ] Section 10: Cost Estimation (0/XX tasks)
- [ ] Section 11: Error Handling & Monitoring (0/XX tasks)
- [ ] Section 12: Security & Compliance (0/XX tasks)

---

## 🎯 Next Steps

1. **Start with Section 5.1** (Collector Service) - foundational component
2. **Complete Section 7.1** (OpenAI Setup) - needed for testing
3. **Tackle Section 8.2** (Email Template) - high user-facing impact
4. **Review this list weekly** - check off completed items, adjust priorities

**Tip**: Use `Ctrl+F` to search for specific tasks (e.g., "Firestore", "LLM", "email")

---

*Last updated: 2025-10-30*
*Source: technical-design-document.md (Sections 5-12)*
