# home/utils.py

import os
import requests
from django.template.loader import render_to_string

# This is your base function for sending emails. It's correct.
def send_email_brevo(subject, sender, to_emails, html_content, text_content):
    url = "https://api.brevo.com/v3/smtp/email"
    headers = {
        "accept": "application/json",
        "api-key": os.getenv("BREVO_API_KEY"),
        "content-type": "application/json",
    }
    data = {
        "sender": {"name": "Issue Tracker", "email": sender},
        "to": [{"email": email} for email in to_emails],
        "subject": subject,
        "htmlContent": html_content,
        "textContent": text_content,
    }

    response = requests.post(url, json=data, headers=headers)
    if response.status_code == 201:
        return True
    else:
        print("Brevo send error:", response.status_code, response.text)
        return False

# This is your existing function for assignment notifications. It's also correct.
def send_assignment_notification(issue, user, issue_url):
    subject = f"You’ve been assigned to issue: {issue.title}"
    context = {
        'user': user,
        'issue': issue,
        'issue_url': issue_url,
    }
    html_body = render_to_string('home/email/assignment_notification.html', context)
    text_body = render_to_string('home/email/assignment_notification.txt', context)

    return send_email_brevo(
        subject=subject,
        sender=os.getenv("EMAIL_USER"),
        to_emails=[user.email],
        html_content=html_body,
        text_content=text_body
    )

# --- ADD THIS MISSING FUNCTION ---
# This function notifies the project author about a new, unassigned issue.
def send_new_issue_notification(issue, issue_url):
    project_author = issue.project.author
    subject = f"New Unassigned Issue in '{issue.project.name}': {issue.title}"
    context = {
        'project_author': project_author,
        'issue': issue,
        'issue_url': issue_url,
    }
    html_body = render_to_string('home/emails/assignment_notification.html', context)
    text_body = render_to_string('home/emails/assignment_notification.txt', context)

    return send_email_brevo(
        subject=subject,
        sender=os.getenv("EMAIL_USER"),
        to_emails=[project_author.email],
        html_content=html_body,
        text_content=text_body
    )