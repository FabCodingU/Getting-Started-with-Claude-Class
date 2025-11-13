#!/usr/bin/env python3
"""
Email/SMTP Test Script

Tests email configuration and sends test email.

Usage:
    python test_email.py --to recipient@example.com
"""

import argparse
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))


def test_smtp_connection():
    """Test SMTP server connection"""
    import smtplib

    mail_server = os.getenv('MAIL_SERVER')
    mail_port = int(os.getenv('MAIL_PORT', 587))
    mail_username = os.getenv('MAIL_USERNAME')
    mail_password = os.getenv('MAIL_PASSWORD')
    mail_use_tls = os.getenv('MAIL_USE_TLS', 'True').lower() == 'true'

    if not all([mail_server, mail_username, mail_password]):
        print("✗ Email configuration incomplete in .env file")
        print("  Required: MAIL_SERVER, MAIL_USERNAME, MAIL_PASSWORD")
        return False

    print(f"Testing connection to {mail_server}:{mail_port}...")

    try:
        server = smtplib.SMTP(mail_server, mail_port, timeout=10)
        server.ehlo()

        if mail_use_tls:
            server.starttls()
            server.ehlo()

        server.login(mail_username, mail_password)
        print("✓ SMTP connection successful")
        print(f"  Server: {mail_server}")
        print(f"  Port: {mail_port}")
        print(f"  Username: {mail_username}")
        server.quit()
        return True

    except smtplib.SMTPAuthenticationError:
        print("✗ SMTP authentication failed")
        print("  Check MAIL_USERNAME and MAIL_PASSWORD")
        return False
    except smtplib.SMTPException as e:
        print(f"✗ SMTP error: {e}")
        return False
    except Exception as e:
        print(f"✗ Connection error: {e}")
        return False


def send_test_email(recipient):
    """Send test email using Flask-Mail"""

    try:
        from app import create_app, mail
        from flask_mail import Message
    except ImportError as e:
        print(f"✗ Error importing application: {e}")
        return False

    print(f"\nSending test email to {recipient}...")

    app = create_app()

    with app.app_context():
        try:
            msg = Message(
                subject='Test Email from Flask Application',
                recipients=[recipient],
                body=f"""
This is a test email from your Flask application.

Sent at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Server: {os.getenv('APP_NAME', 'Flask App')}
Environment: {os.getenv('FLASK_ENV', 'development')}

If you received this email, your email configuration is working correctly!

---
This is an automated test message.
                """.strip(),
                html=f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
        .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
        .header {{ background-color: #4CAF50; color: white; padding: 10px; text-align: center; }}
        .content {{ padding: 20px; background-color: #f9f9f9; }}
        .footer {{ text-align: center; padding: 10px; font-size: 12px; color: #666; }}
        .success {{ color: #4CAF50; font-weight: bold; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h2>✓ Test Email</h2>
        </div>
        <div class="content">
            <p class="success">Success! Your email configuration is working correctly.</p>

            <h3>Test Details:</h3>
            <ul>
                <li><strong>Sent at:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</li>
                <li><strong>Server:</strong> {os.getenv('APP_NAME', 'Flask App')}</li>
                <li><strong>Environment:</strong> {os.getenv('FLASK_ENV', 'development')}</li>
            </ul>

            <p>If you received this email, you can be confident that:</p>
            <ul>
                <li>SMTP server connection is working</li>
                <li>Authentication is successful</li>
                <li>Email sending functionality is operational</li>
            </ul>
        </div>
        <div class="footer">
            <p>This is an automated test message.</p>
        </div>
    </div>
</body>
</html>
                """
            )

            mail.send(msg)
            print("✓ Test email sent successfully")
            print(f"  Recipient: {recipient}")
            print(f"  From: {os.getenv('MAIL_DEFAULT_SENDER', os.getenv('MAIL_USERNAME'))}")
            return True

        except Exception as e:
            print(f"✗ Failed to send email: {e}")
            return False


def main():
    parser = argparse.ArgumentParser(
        description='Test email configuration'
    )
    parser.add_argument(
        '--to',
        required=True,
        help='Recipient email address'
    )
    parser.add_argument(
        '--skip-connection-test',
        action='store_true',
        help='Skip SMTP connection test'
    )

    args = parser.parse_args()

    print("=" * 60)
    print("Email Configuration Test")
    print("=" * 60)

    # Test 1: SMTP Connection
    if not args.skip_connection_test:
        print("\n1. Testing SMTP connection...")
        if not test_smtp_connection():
            print("\n✗ SMTP connection test failed")
            sys.exit(1)
    else:
        print("\n1. Skipping SMTP connection test")

    # Test 2: Send test email
    print("\n2. Sending test email...")
    if not send_test_email(args.to):
        print("\n✗ Email send test failed")
        sys.exit(1)

    # Summary
    print("\n" + "=" * 60)
    print("Email Test Complete")
    print("=" * 60)
    print("\n✓ All tests passed!")
    print(f"\nCheck your inbox at {args.to} for the test email.")
    print("If you don't see it, check your spam folder.")


if __name__ == '__main__':
    main()
