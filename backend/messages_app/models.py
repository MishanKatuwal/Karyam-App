from django.db import models
from users.models import User
from jobs.models import Job

class Conversation(models.Model):
    """Conversation between a client and a freelancer about a job."""
    
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='conversations')
    client = models.ForeignKey(User, on_delete=models.CASCADE, related_name='client_conversations')
    freelancer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='freelancer_conversations')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Conversation about {self.job.title} between {self.client.get_full_name()} and {self.freelancer.get_full_name()}"
    
    class Meta:
        ordering = ['-updated_at']
        unique_together = ['job', 'client', 'freelancer']

class Message(models.Model):
    """Message within a conversation."""
    
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    content = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Message from {self.sender.get_full_name()} at {self.created_at}"
    
    class Meta:
        ordering = ['created_at']

class Attachment(models.Model):
    """Attachment for a message."""
    
    message = models.ForeignKey(Message, on_delete=models.CASCADE, related_name='attachments')
    file = models.FileField(upload_to='message_attachments/')
    file_name = models.CharField(max_length=255)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.file_name