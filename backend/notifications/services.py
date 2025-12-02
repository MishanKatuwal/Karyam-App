from .models import Notification

def create_notification(user, notification_type, content, related_id=None):
    """
    Create a notification for a user.
    """
    return Notification.objects.create(
        user=user,
        notification_type=notification_type,
        content=content,
        related_id=related_id
    )

def notify_job_posted(job):
    """
    Notify freelancers about a new job posting.
    """
    from users.models import User
    
    # In a real application, you would filter freelancers based on skills, etc.
    freelancers = User.objects.filter(user_type='freelancer')
    
    for freelancer in freelancers:
        create_notification(
            user=freelancer,
            notification_type='job_posted',
            content=f"New job posted: {job.title}",
            related_id=job.id
        )

def notify_bid_submitted(bid):
    """
    Notify job owner about a new bid.
    """
    create_notification(
        user=bid.job.client,
        notification_type='bid_submitted',
        content=f"{bid.freelancer.get_full_name()} submitted a bid for {bid.job.title}",
        related_id=bid.id
    )

def notify_bid_accepted(bid):
    """
    Notify freelancer about accepted bid.
    """
    create_notification(
        user=bid.freelancer,
        notification_type='bid_accepted',
        content=f"Your bid for {bid.job.title} has been accepted",
        related_id=bid.id
    )

def notify_bid_rejected(bid):
    """
    Notify freelancer about rejected bid.
    """
    create_notification(
        user=bid.freelancer,
        notification_type='bid_rejected',
        content=f"Your bid for {bid.job.title} has been rejected",
        related_id=bid.id
    )

def notify_new_message(message):
    """
    Notify recipient about a new message.
    """
    conversation = message.conversation
    recipient = conversation.client if message.sender == conversation.freelancer else conversation.freelancer
    
    create_notification(
        user=recipient,
        notification_type='message_received',
        content=f"New message from {message.sender.get_full_name()}",
        related_id=conversation.id
    )

def notify_payment_created(payment):
    """
    Notify freelancer about a new payment.
    """
    create_notification(
        user=payment.freelancer,
        notification_type='payment_received',
        content=f"New payment received for {payment.job.title}",
        related_id=payment.id
    )

def notify_payment_completed(payment):
    """
    Notify freelancer about a completed payment.
    """
    create_notification(
        user=payment.freelancer,
        notification_type='payment_completed',
        content=f"Payment for {payment.job.title} has been completed",
        related_id=payment.id
    )

def notify_review_received(review):
    """
    Notify user about a new review.
    """
    create_notification(
        user=review.reviewee,
        notification_type='review_received',
        content=f"{review.reviewer.get_full_name()} left a review for {review.job.title}",
        related_id=review.id
    )

def notify_withdrawal_status_changed(withdrawal):
    """
    Notify user about withdrawal status change.
    """
    create_notification(
        user=withdrawal.user,
        notification_type='withdrawal_status',
        content=f"Your withdrawal request for ${withdrawal.amount} is now {withdrawal.status}",
        related_id=withdrawal.id
    )