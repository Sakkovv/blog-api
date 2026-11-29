from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail

from .models import Comment


@shared_task
def send_comment_notification_task(comment_id: int) -> str:
    comment = (
        Comment.objects.select_related("post", "post__author", "author")
        .filter(pk=comment_id)
        .first()
    )
    if comment is None:
        return f"Comment {comment_id} not found."

    post = comment.post
    recipient_email = post.author.email
    subject = f'New comment on your post "{post.title}"'
    message = (
        f"Hellom {post.author.first_name or post.author.email}!\n\n"
        f"{comment.author.email} commented on your post "
        f'"{post.title}":\n\n'
        f"{comment.body}\n"
    )
    from_email = getattr(
        settings,
        "DEFAULT_FROM_EMAIL",
        "nonreply@blog-api.local",
    )
    send_mail(
        subject=subject,
        message=message,
        from_email=from_email,
        recipient_list=[recipient_email],
        fail_silently=False,
    )
    return f"Notification email sent to {recipient_email} for comment {comment_id}."