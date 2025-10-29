"""
Email Sender Service
Sends newsletters via Gmail SMTP
"""

import smtplib
import time
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.image import MIMEImage
from pathlib import Path
from typing import List, Optional
from jinja2 import Template
from datetime import datetime

from app.models import NewsletterIssue, Keyword, session_scope
from app.utils import get_logger, get_config

logger = get_logger()
Config = get_config()


class EmailSender:
    """Sends newsletter emails via SMTP"""

    def __init__(self):
        self.smtp_host = Config.SMTP_HOST
        self.smtp_port = Config.SMTP_PORT
        self.smtp_user = Config.SMTP_USER
        self.smtp_password = Config.SMTP_PASSWORD
        self.from_name = Config.SMTP_FROM_NAME

    def send_newsletter(self, issue: NewsletterIssue, recipient_emails: List[str]) -> bool:
        """
        Send newsletter to recipients

        Args:
            issue: NewsletterIssue to send
            recipient_emails: List of recipient email addresses

        Returns:
            True if successful, False otherwise
        """
        logger.info(f"Sending newsletter {issue.id} to {len(recipient_emails)} recipients")

        try:
            # Load email template
            template_path = Path(__file__).parent.parent / 'templates' / 'newsletter.html'
            with open(template_path, 'r', encoding='utf-8') as f:
                template_content = f.read()

            template = Template(template_content)

            # Get keyword
            with session_scope() as session:
                keyword = session.query(Keyword).get(issue.keyword_id)
                if not keyword:
                    logger.error("Keyword not found")
                    return False

                # Render email content
                html_content = template.render(
                    keyword=keyword.text,
                    date=datetime.now().strftime('%Y년 %m월 %d일'),
                    summary_lines=issue.summary_6lines.split('\n'),
                    risk_note=issue.risk_note,
                    links=issue.get_links(),
                    assets=issue.get_assets(),
                    chart_image_path=issue.chart_image_path
                )

                # Send to each recipient
                success_count = 0
                for recipient in recipient_emails:
                    if self._send_email(recipient, issue.subject, html_content, issue.chart_image_path):
                        success_count += 1
                        time.sleep(2)  # Rate limiting

                # Update issue status
                if success_count > 0:
                    issue.status = 'sent'
                    issue.sent_at = datetime.now()
                    session.commit()

                logger.info(f"Sent to {success_count}/{len(recipient_emails)} recipients")

                return success_count > 0

        except Exception as e:
            logger.error(f"Error sending newsletter: {e}")
            return False

    def _send_email(self, to_email: str, subject: str, html_content: str, chart_path: Optional[str] = None) -> bool:
        """Send single email"""
        try:
            # Create message
            msg = MIMEMultipart('related')
            msg['From'] = f"{self.from_name} <{self.smtp_user}>"
            msg['To'] = to_email
            msg['Subject'] = subject

            # Attach HTML content
            html_part = MIMEText(html_content, 'html', 'utf-8')
            msg.attach(html_part)

            # Attach chart image if exists
            if chart_path and Path(chart_path).exists():
                with open(chart_path, 'rb') as f:
                    img = MIMEImage(f.read())
                    img.add_header('Content-ID', '<chart_image>')
                    msg.attach(img)

            # Send email
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg)

            logger.info(f"Email sent to {to_email}")
            return True

        except Exception as e:
            logger.error(f"Failed to send email to {to_email}: {e}")
            return False

    def send_test_email(self, to_email: str) -> bool:
        """Send a test email"""
        subject = f"{Config.APP_NAME} - 테스트 이메일"
        html_content = f"""
        <html>
        <body>
            <h1>{Config.APP_NAME}</h1>
            <p>이메일 설정이 성공적으로 완료되었습니다!</p>
            <p>테스트 시간: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </body>
        </html>
        """

        return self._send_email(to_email, subject, html_content)


def test_sender():
    """Test the sender"""
    logger.info("Testing email sender...")

    sender = EmailSender()

    # Send test email
    test_email = input("Enter test email address: ")
    if test_email:
        success = sender.send_test_email(test_email)
        if success:
            logger.info("Test email sent successfully!")
        else:
            logger.error("Failed to send test email")


if __name__ == '__main__':
    test_sender()
