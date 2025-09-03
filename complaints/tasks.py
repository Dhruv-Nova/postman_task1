from celery import Celery
from django.core.mail import send_mail
from django.conf import settings

app = Celery('hostel_complaint_portal', broker='redis://localhost:6379/0')

def send_email_notification(recipient_email, complaint_title, new_status):
    subject = f"Complaint Status Update: {complaint_title}"
    message = f"Hello,\n\nThe status of your complaint '{complaint_title}' has been updated to '{new_status}'.\n\nThanks,\nHostel Complaint Portal"
    from_email = settings.EMAIL_HOST_USER
    send_mail(
        subject,
        message,
        from_email,
        [recipient_email],
        fail_silently=False,
    )