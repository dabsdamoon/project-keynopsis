"""
Keynopsis MVP - Main Streamlit App
Web interface for newsletter management
"""

import streamlit as st
import json
from pathlib import Path

from app.models import init_db, Keyword, Article, TopicSnapshot, NewsletterIssue, TickerDictionary, session_scope
from app.services import ArticleCollector, TopicScorer, NewsletterGenerator, ChartVisualizer, EmailSender
from app.utils import get_logger, get_config

# Page config
st.set_page_config(
    page_title="Keynopsis - Newsletter Manager",
    page_icon="📰",
    layout="wide",
    initial_sidebar_state="expanded"
)

logger = get_logger()
Config = get_config()


def init_session_state():
    """Initialize session state"""
    if 'initialized' not in st.session_state:
        st.session_state.initialized = True
        st.session_state.authenticated = False


def check_authentication():
    """Simple authentication check"""
    if not st.session_state.authenticated:
        st.title("🔐 Keynopsis Login")

        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submit = st.form_submit_button("Login")

            if submit:
                if username == Config.ADMIN_USERNAME and password == Config.ADMIN_PASSWORD:
                    st.session_state.authenticated = True
                    st.success("✅ Login successful!")
                    st.rerun()
                else:
                    st.error("❌ Invalid credentials")

        return False

    return True


def load_seed_data():
    """Load seed ticker data into database"""
    seed_file = Path(__file__).parent.parent / 'data' / 'ticker_seed.json'

    if not seed_file.exists():
        st.error(f"Seed file not found: {seed_file}")
        return 0

    with open(seed_file, 'r', encoding='utf-8') as f:
        seed_data = json.load(f)

    count = 0
    with session_scope() as session:
        for item in seed_data:
            # Check if already exists
            existing = session.query(TickerDictionary).filter_by(ticker=item['ticker']).first()

            if not existing:
                ticker = TickerDictionary(
                    ticker=item['ticker'],
                    name=item['name'],
                    name_kr=item.get('name_kr'),
                    type=item['type'],
                    country=item['country'],
                    sector=item.get('sector'),
                    themes=json.dumps(item.get('themes', []), ensure_ascii=False),
                    keywords=json.dumps(item.get('keywords', []), ensure_ascii=False)
                )
                session.add(ticker)
                count += 1

    return count


def main():
    """Main app"""
    init_session_state()

    # Check authentication
    if not check_authentication():
        return

    # Sidebar
    st.sidebar.title("📰 Keynopsis")
    st.sidebar.markdown("**Newsletter Manager MVP**")
    st.sidebar.markdown("---")

    # Navigation
    page = st.sidebar.radio(
        "Navigation",
        ["🏠 Dashboard", "🔑 Keywords", "📰 Collection", "✍️ Generator", "📧 Send", "⚙️ Settings"]
    )

    # Initialize database if needed
    if st.sidebar.button("🔧 Initialize Database"):
        with st.spinner("Initializing database..."):
            init_db()
            st.sidebar.success("✅ Database initialized!")

    if st.sidebar.button("📥 Load Seed Data"):
        with st.spinner("Loading seed ticker data..."):
            count = load_seed_data()
            st.sidebar.success(f"✅ Loaded {count} tickers!")

    st.sidebar.markdown("---")
    if st.sidebar.button("🚪 Logout"):
        st.session_state.authenticated = False
        st.rerun()

    # Main content
    if page == "🏠 Dashboard":
        show_dashboard()
    elif page == "🔑 Keywords":
        show_keywords()
    elif page == "📰 Collection":
        show_collection()
    elif page == "✍️ Generator":
        show_generator()
    elif page == "📧 Send":
        show_sender()
    elif page == "⚙️ Settings":
        show_settings()


def show_dashboard():
    """Dashboard page"""
    st.title("🏠 Dashboard")

    col1, col2, col3, col4 = st.columns(4)

    with session_scope() as session:
        keyword_count = session.query(Keyword).filter_by(active=True).count()
        article_count = session.query(Article).count()
        snapshot_count = session.query(TopicSnapshot).count()
        issue_count = session.query(NewsletterIssue).count()

    col1.metric("Active Keywords", keyword_count)
    col2.metric("Total Articles", article_count)
    col3.metric("Topic Snapshots", snapshot_count)
    col4.metric("Newsletters", issue_count)

    st.markdown("---")

    # Recent activity
    st.subheader("📊 Recent Activity")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Recent Articles**")
        with session_scope() as session:
            articles = session.query(Article).order_by(Article.collected_at.desc()).limit(5).all()

            if articles:
                for article in articles:
                    st.markdown(f"- [{article.title[:60]}...]({article.url})")
                    st.caption(f"  {article.publisher} | {article.published_at.strftime('%Y-%m-%d')}")
            else:
                st.info("No articles yet. Go to Collection to start collecting!")

    with col2:
        st.markdown("**Recent Newsletters**")
        with session_scope() as session:
            issues = session.query(NewsletterIssue).order_by(NewsletterIssue.created_at.desc()).limit(5).all()

            if issues:
                for issue in issues:
                    status_emoji = {"draft": "📝", "approved": "✅", "sent": "📧"}.get(issue.status, "❓")
                    st.markdown(f"{status_emoji} {issue.subject}")
                    st.caption(f"  Created: {issue.created_at.strftime('%Y-%m-%d %H:%M')}")
            else:
                st.info("No newsletters yet. Go to Generator to create one!")


def show_keywords():
    """Keywords management page"""
    st.title("🔑 Keywords Management")

    # Add keyword form
    with st.expander("➕ Add New Keyword"):
        with st.form("add_keyword_form"):
            text = st.text_input("Keyword (e.g., '양자컴퓨터', 'AI')")
            lang = st.selectbox("Language", ["ko", "en"])
            priority = st.selectbox("Priority", [1, 2, 3], format_func=lambda x: {1: "High", 2: "Medium", 3: "Low"}[x])

            if st.form_submit_button("Add Keyword"):
                if text:
                    with session_scope() as session:
                        keyword = Keyword(text=text, lang=lang, priority=priority)
                        session.add(keyword)
                    st.success(f"✅ Added keyword: {text}")
                    st.rerun()

    # List keywords
    st.subheader("📋 Current Keywords")

    with session_scope() as session:
        keywords = session.query(Keyword).order_by(Keyword.priority, Keyword.created_at.desc()).all()

        if keywords:
            for keyword in keywords:
                col1, col2, col3, col4, col5 = st.columns([3, 1, 1, 1, 1])

                with col1:
                    status = "🟢" if keyword.active else "🔴"
                    st.markdown(f"{status} **{keyword.text}**")

                with col2:
                    st.caption(f"Lang: {keyword.lang}")

                with col3:
                    priority_label = {1: "High", 2: "Med", 3: "Low"}[keyword.priority]
                    st.caption(f"Priority: {priority_label}")

                with col4:
                    article_count = session.query(Article).filter_by(keyword_id=keyword.id).count()
                    st.caption(f"Articles: {article_count}")

                with col5:
                    if st.button("🗑️", key=f"del_{keyword.id}"):
                        session.query(Keyword).filter_by(id=keyword.id).delete()
                        session.commit()
                        st.rerun()

                st.markdown("---")
        else:
            st.info("No keywords yet. Add your first keyword above!")


def show_collection():
    """Article collection page"""
    st.title("📰 Article Collection")

    with session_scope() as session:
        keywords = session.query(Keyword).filter_by(active=True).all()

        if not keywords:
            st.warning("⚠️ No active keywords. Please add keywords first!")
            return

        st.subheader("🎯 Select Keywords to Collect")

        selected_keywords = st.multiselect(
            "Choose keywords",
            options=keywords,
            format_func=lambda k: f"{k.text} ({k.lang})",
            default=keywords[:1] if keywords else []
        )

        days_back = st.slider("Days to look back", 1, 30, 7)

        if st.button("🚀 Start Collection", type="primary"):
            if selected_keywords:
                collector = ArticleCollector()
                progress_bar = st.progress(0)
                status_text = st.empty()

                for i, keyword in enumerate(selected_keywords):
                    status_text.text(f"Collecting for: {keyword.text}...")
                    saved = collector.collect_and_save(keyword)
                    st.info(f"✅ {keyword.text}: {saved} articles collected")
                    progress_bar.progress((i + 1) / len(selected_keywords))

                stats = collector.get_collection_stats()
                st.success(f"🎉 Collection complete! Total: {stats['collected']} collected, {stats['duplicates']} duplicates")
                st.rerun()

        st.markdown("---")

        # Show recent articles
        st.subheader("📚 Recent Articles")

        recent_articles = session.query(Article).order_by(Article.collected_at.desc()).limit(20).all()

        for article in recent_articles:
            with st.expander(f"{article.title} ({article.publisher})"):
                st.markdown(f"**URL:** {article.url}")
                st.markdown(f"**Published:** {article.published_at.strftime('%Y-%m-%d %H:%M')}")
                st.markdown(f"**Excerpt:** {article.content_excerpt[:200]}...")


def show_generator():
    """Newsletter generator page"""
    st.title("✍️ Newsletter Generator")

    # Step 1: Score Topics
    st.subheader("1️⃣ Score Topics")

    if st.button("📊 Calculate Scores", type="primary"):
        with st.spinner("Scoring topics..."):
            scorer = TopicScorer()
            snapshots = scorer.score_all_active_keywords()
            st.success(f"✅ Scored {len(snapshots)} topics!")
            st.rerun()

    # Step 2: View Top Topics
    st.subheader("2️⃣ Top Topics")

    with session_scope() as session:
        snapshots = session.query(TopicSnapshot).order_by(TopicSnapshot.total_score.desc()).limit(5).all()

        if snapshots:
            for snapshot in snapshots:
                keyword = session.query(Keyword).get(snapshot.keyword_id)

                col1, col2, col3, col4 = st.columns([3, 1, 1, 2])

                with col1:
                    st.markdown(f"**{keyword.text}**")

                with col2:
                    st.metric("Score", f"{snapshot.total_score:.1f}")

                with col3:
                    st.metric("Volume", snapshot.volume)

                with col4:
                    if st.button("✍️ Generate Newsletter", key=f"gen_{snapshot.id}"):
                        with st.spinner(f"Generating newsletter for {keyword.text}..."):
                            generator = NewsletterGenerator()
                            issue = generator.generate_for_snapshot(snapshot)

                            if issue:
                                # Generate chart
                                visualizer = ChartVisualizer()
                                chart_path = visualizer.generate_trend_chart(keyword)

                                if chart_path:
                                    issue.chart_image_path = chart_path
                                    session.commit()

                                st.success(f"✅ Newsletter generated! (ID: {issue.id})")
                                st.rerun()
                            else:
                                st.error("❌ Failed to generate newsletter")

                st.markdown("---")
        else:
            st.info("No topics scored yet. Click 'Calculate Scores' above!")


def show_sender():
    """Email sender page"""
    st.title("📧 Email Sender")

    with session_scope() as session:
        # Show draft newsletters
        issues = session.query(NewsletterIssue).filter(
            NewsletterIssue.status.in_(['draft', 'approved'])
        ).order_by(NewsletterIssue.created_at.desc()).all()

        if not issues:
            st.info("No newsletters ready to send. Go to Generator to create one!")
            return

        st.subheader("📬 Ready to Send")

        for issue in issues:
            keyword = session.query(Keyword).get(issue.keyword_id)

            with st.expander(f"{issue.subject} (Created: {issue.created_at.strftime('%Y-%m-%d %H:%M')})"):
                # Show preview
                st.markdown("**Summary:**")
                st.markdown(issue.summary_6lines)

                st.markdown("**Risk Note:**")
                st.warning(issue.risk_note)

                st.markdown("**Links:**")
                links = issue.get_links()
                for link in links:
                    st.markdown(f"- [{link['title']}]({link['url']}) — {link['publisher']}")

                st.markdown("**Assets:**")
                assets = issue.get_assets()
                for asset in assets:
                    st.markdown(f"- {asset['ticker']}: {asset['name']}")

                # Chart preview
                if issue.chart_image_path and Path(issue.chart_image_path).exists():
                    st.image(issue.chart_image_path, caption="Trend Chart")

                st.markdown("---")

                # Send form
                st.markdown("**📧 Send Email**")

                recipient_emails = st.text_area(
                    "Recipient emails (one per line)",
                    placeholder="example@email.com\nuser@domain.com",
                    key=f"recipients_{issue.id}"
                )

                col1, col2 = st.columns(2)

                with col1:
                    if st.button("✅ Approve", key=f"approve_{issue.id}"):
                        issue.status = 'approved'
                        session.commit()
                        st.success("✅ Approved!")
                        st.rerun()

                with col2:
                    if st.button("📧 Send Now", key=f"send_{issue.id}", type="primary"):
                        if recipient_emails:
                            emails = [e.strip() for e in recipient_emails.split('\n') if e.strip()]

                            if emails:
                                with st.spinner(f"Sending to {len(emails)} recipients..."):
                                    sender = EmailSender()
                                    success = sender.send_newsletter(issue, emails)

                                    if success:
                                        st.success(f"✅ Newsletter sent to {len(emails)} recipients!")
                                        st.rerun()
                                    else:
                                        st.error("❌ Failed to send newsletter")
                            else:
                                st.error("Please enter at least one email address")
                        else:
                            st.warning("Please enter recipient emails")


def show_settings():
    """Settings page"""
    st.title("⚙️ Settings")

    st.subheader("🔧 Configuration")

    st.markdown("**OpenAI API**")
    st.info(f"Model: {Config.LLM_MODEL}")
    st.info(f"Max Tokens: {Config.LLM_MAX_TOKENS}")

    st.markdown("**Email (SMTP)**")
    st.info(f"Host: {Config.SMTP_HOST}:{Config.SMTP_PORT}")
    st.info(f"User: {Config.SMTP_USER}")

    st.markdown("**Database**")
    st.info(f"URL: {Config.DATABASE_URL}")

    st.markdown("**Collection Settings**")
    st.info(f"Max Articles per Keyword: {Config.MAX_ARTICLES_PER_KEYWORD}")
    st.info(f"Days Back: {Config.COLLECTION_DAYS_BACK}")
    st.info(f"Request Delay: {Config.REQUEST_DELAY_SECONDS}s")

    st.markdown("---")

    st.subheader("🧪 Test Email")

    test_email = st.text_input("Test email address")
    if st.button("📧 Send Test Email"):
        if test_email:
            with st.spinner("Sending test email..."):
                sender = EmailSender()
                success = sender.send_test_email(test_email)

                if success:
                    st.success(f"✅ Test email sent to {test_email}!")
                else:
                    st.error("❌ Failed to send test email")
        else:
            st.warning("Please enter an email address")


if __name__ == '__main__':
    main()
