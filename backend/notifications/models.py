from django.db import models
from users.models import User

class Notification(models.Model):
    """Notification for users."""
    
    NOTIFICATION_TYPE_CHOICES = (
        ('job_posted', 'Job Posted'),
        ('bid_submitted', 'Bid Submitted'),
        ('bid_accepted', 'Bid Accepted'),
        ('bid_rejected', 'Bid Rejected'),
        ('message_received', 'Message Received'),
        ('payment_received', 'Payment Received'),
        ('payment_completed', 'Payment Completed'),
        ('review_received', 'Review Received'),
        ('withdrawal_status', 'Withdrawal Status Changed'),
    )
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPE_CHOICES)
    content = models.TextField()
    is_read = models.BooleanField(default=False)
    related_id = models.IntegerField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.notification_type} for {self.user.get_full_name()}"
    
    class Meta:
        ordering = ['-created_at']