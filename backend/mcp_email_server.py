"""
Custom MCP Server for Email Notifications.

This MCP server exposes a `send_review_email` tool that sends
spaced-repetition review reminders to learners via Gmail SMTP.

Usage:
    python mcp_email_server.py

Requires .env:
    GMAIL_ADDRESS=your-gmail@gmail.com
    GMAIL_APP_PASSWORD=xxxx-xxxx-xxxx-xxxx
    NOTIFICATION_EMAIL=learner@example.com  (recipient)
    APP_URL=http://localhost:5173  (frontend URL for review links)
"""

import os
import smtplib
from pathlib import Path
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

# Load environment variables from the .env file next to this script,
# regardless of the working directory (important when run as a subprocess)
load_dotenv(dotenv_path=Path(__file__).parent / ".env")

# Create MCP server
mcp = FastMCP("seekho-email-notifications")


def _build_review_email_html(
    learner_name: str,
    concept_name: str,
    challenge_question: str,
    review_link: str,
    video_title: str,
) -> str:
    """Build a styled HTML email for review notifications."""
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <style>
            body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #f5f5f5; margin: 0; padding: 20px; }}
            .container {{ max-width: 520px; margin: 0 auto; background: #ffffff; border-radius: 12px; overflow: hidden; box-shadow: 0 2px 8px rgba(0,0,0,0.1); }}
            .header {{ background: linear-gradient(135deg, #6c5ce7, #a855f7); padding: 24px; text-align: center; }}
            .header h1 {{ color: white; margin: 0; font-size: 20px; }}
            .header p {{ color: rgba(255,255,255,0.85); margin: 8px 0 0; font-size: 14px; }}
            .body {{ padding: 24px; }}
            .challenge-box {{ background: #f8f5ff; border-left: 4px solid #6c5ce7; padding: 16px; border-radius: 0 8px 8px 0; margin: 16px 0; }}
            .challenge-box p {{ margin: 0; color: #333; font-size: 15px; line-height: 1.5; }}
            .meta {{ color: #888; font-size: 13px; margin: 8px 0; }}
            .btn {{ display: inline-block; background: #6c5ce7; color: white; text-decoration: none; padding: 12px 32px; border-radius: 8px; font-weight: 600; font-size: 15px; margin: 16px 0; }}
            .btn:hover {{ background: #5a4bd1; }}
            .footer {{ padding: 16px 24px; background: #f9f9f9; text-align: center; color: #999; font-size: 12px; }}
            .brain {{ font-size: 32px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <div class="brain">🧠</div>
                <h1>Time for a Quick Review!</h1>
                <p>30 seconds to lock in your learning</p>
            </div>
            <div class="body">
                <p>Hey {learner_name}!</p>
                <p>Your brain is about to forget <strong>{concept_name}</strong> from <em>"{video_title}"</em>. A quick review now will move it to long-term memory.</p>

                <div class="challenge-box">
                    <p><strong>Your Challenge:</strong></p>
                    <p>{challenge_question}</p>
                </div>

                <div style="text-align: center;">
                    <a href="{review_link}" class="btn">Answer Now →</a>
                </div>

                <p class="meta">This takes ~30 seconds. Your future self will thank you.</p>
            </div>
            <div class="footer">
                Seekho Adaptive Retention Engine · Powered by spaced repetition
            </div>
        </div>
    </body>
    </html>
    """


@mcp.tool()
def send_review_email(
    learner_name: str,
    concept_name: str,
    challenge_question: str,
    review_url: str,
    video_title: str,
) -> str:
    """
    Send a spaced-repetition review email notification to a learner.

    Args:
        learner_name: Name of the learner
        concept_name: The concept to review
        challenge_question: The micro-challenge question
        review_url: URL link to the review page
        video_title: Title of the original video
    """
    gmail_address = os.getenv("GMAIL_ADDRESS")
    gmail_password = os.getenv("GMAIL_APP_PASSWORD")
    recipient = os.getenv("NOTIFICATION_EMAIL")

    if not all([gmail_address, gmail_password, recipient]):
        return "ERROR: Email not configured. Set GMAIL_ADDRESS, GMAIL_APP_PASSWORD, and NOTIFICATION_EMAIL in .env"

    # Build email
    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"🧠 Quick Review: {concept_name}"
    msg["From"] = f"Seekho Learning <{gmail_address}>"
    msg["To"] = recipient

    # Plain text fallback
    plain_text = f"""Time for a Quick Review!

Hey {learner_name}!

Your brain is about to forget "{concept_name}" from "{video_title}".

Your Challenge: {challenge_question}

Answer now: {review_url}

This takes ~30 seconds. Your future self will thank you.
"""

    html_body = _build_review_email_html(
        learner_name, concept_name, challenge_question, review_url, video_title
    )

    msg.attach(MIMEText(plain_text, "plain"))
    msg.attach(MIMEText(html_body, "html"))

    # Send via Gmail SMTP
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(gmail_address, gmail_password)
            server.send_message(msg)
        return f"SUCCESS: Review email sent to {recipient} for concept '{concept_name}'"
    except smtplib.SMTPAuthenticationError:
        return "ERROR: Gmail authentication failed. Check GMAIL_ADDRESS and GMAIL_APP_PASSWORD"
    except Exception as e:
        return f"ERROR: Failed to send email: {str(e)}"


@mcp.tool()
def send_session_summary_email(
    learner_name: str,
    video_title: str,
    concepts_summary: str,
    overall_mastery: float,
    dashboard_url: str,
) -> str:
    """
    Send a session completion summary email to a learner.

    Args:
        learner_name: Name of the learner
        video_title: Title of the video they studied
        concepts_summary: Text summary of concept scores
        overall_mastery: Overall mastery percentage (0.0 to 1.0)
        dashboard_url: URL link to the dashboard
    """
    gmail_address = os.getenv("GMAIL_ADDRESS")
    gmail_password = os.getenv("GMAIL_APP_PASSWORD")
    recipient = os.getenv("NOTIFICATION_EMAIL")

    if not all([gmail_address, gmail_password, recipient]):
        return "ERROR: Email not configured."

    mastery_pct = int(overall_mastery * 100)

    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"📊 Session Complete: {video_title} — {mastery_pct}% mastery"
    msg["From"] = f"Seekho Learning <{gmail_address}>"
    msg["To"] = recipient

    plain_text = f"""Session Complete!

Hey {learner_name}, you just finished studying "{video_title}".

Overall Mastery: {mastery_pct}%

{concepts_summary}

View your full dashboard: {dashboard_url}

Reviews have been scheduled to help you retain what you learned.
"""

    msg.attach(MIMEText(plain_text, "plain"))

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(gmail_address, gmail_password)
            server.send_message(msg)
        return f"SUCCESS: Summary email sent to {recipient}"
    except Exception as e:
        return f"ERROR: Failed to send email: {str(e)}"


if __name__ == "__main__":
    mcp.run()
