from django.db import models
from users.models import User
from jobs.models import Job

class Review(models.Model):
    """Review for a job."""
    
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='reviews')
    reviewer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='given_reviews')
    reviewee = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_reviews')
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Review for {self.job.title} by {self.reviewer.get_full_name()}"
    
    class Meta:
        ordering = ['-created_at']
        unique_together = ['job', 'reviewer', 'reviewee']