from rest_framework import serializers
from .models import Conversation, Message, Attachment
from users.serializers import UserSerializer
from jobs.serializers import JobSerializer

class AttachmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Attachment
        fields = ['id', 'file', 'file_name', 'uploaded_at']
        read_only_fields = ['id', 'uploaded_at']

class MessageSerializer(serializers.ModelSerializer):
    sender = UserSerializer(read_only=True)
    attachments = AttachmentSerializer(many=True, read_only=True)
    
    class Meta:
        model = Message
        fields = ['id', 'conversation', 'sender', 'content', 'is_read', 'created_at', 'attachments']
        read_only_fields = ['id', 'conversation', 'sender', 'created_at']

class MessageCreateSerializer(serializers.ModelSerializer):
    conversation_id = serializers.IntegerField(write_only=True)
    
    class Meta:
        model = Message
        fields = ['conversation_id', 'content']
    
    def create(self, validated_data):
        conversation_id = validated_data.pop('conversation_id')
        
        from .models import Conversation
        
        try:
            conversation = Conversation.objects.get(id=conversation_id)
        except Conversation.DoesNotExist:
            raise serializers.ValidationError({'conversation_id': 'Conversation not found.'})
        
        # Check if user is a participant in the conversation
        user = self.context['request'].user
        if conversation.client != user and conversation.freelancer != user:
            raise serializers.ValidationError({'conversation_id': 'You are not a participant in this conversation.'})
        
        message = Message.objects.create(
            conversation=conversation,
            sender=user,
            **validated_data
        )
        
        return message

class ConversationSerializer(serializers.ModelSerializer):
    client = UserSerializer(read_only=True)
    freelancer = UserSerializer(read_only=True)
    job = JobSerializer(read_only=True)
    last_message = serializers.SerializerMethodField()
    unread_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Conversation
        fields = ['id', 'job', 'client', 'freelancer', 'created_at', 'updated_at', 'last_message', 'unread_count']
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_last_message(self, obj):
        last_message = obj.messages.order_by('-created_at').first()
        if last_message:
            return {
                'id': last_message.id,
                'content': last_message.content,
                'sender_id': last_message.sender.id,
                'sender_name': last_message.sender.get_full_name(),
                'created_at': last_message.created_at
            }
        return None
    
    def get_unread_count(self, obj):
        user = self.context['request'].user
        return obj.messages.filter(is_read=False).exclude(sender=user).count()

class ConversationCreateSerializer(serializers.ModelSerializer):
    job_id = serializers.IntegerField(write_only=True)
    freelancer_id = serializers.IntegerField(write_only=True)
    initial_message = serializers.CharField(write_only=True)
    
    class Meta:
        model = Conversation
        fields = ['job_id', 'freelancer_id', 'initial_message']
    
    def validate(self, attrs):
        job_id = attrs.get('job_id')
        freelancer_id = attrs.get('freelancer_id')
        user = self.context['request'].user
        
        from jobs.models import Job
        from users.models import User
        
        try:
            job = Job.objects.get(id=job_id)
            freelancer = User.objects.get(id=freelancer_id, user_type='freelancer')
        except Job.DoesNotExist:
            raise serializers.ValidationError({'job_id': 'Job not found.'})
        except User.DoesNotExist:
            raise serializers.ValidationError({'freelancer_id': 'Freelancer not found.'})
        
        # Check if user is the client of the job
        if job.client != user:
            raise serializers.ValidationError({'job_id': 'You are not the client of this job.'})
        
        # Check if conversation already exists
        if Conversation.objects.filter(job=job, client=user, freelancer=freelancer).exists():
            raise serializers.ValidationError({'error': 'Conversation already exists.'})
        
        return attrs
    
    def create(self, validated_data):
        job_id = validated_data.pop('job_id')
        freelancer_id = validated_data.pop('freelancer_id')
        initial_message = validated_data.pop('initial_message')
        
        from jobs.models import Job
        from users.models import User
        
        job = Job.objects.get(id=job_id)
        freelancer = User.objects.get(id=freelancer_id)
        user = self.context['request'].user
        
        conversation = Conversation.objects.create(
            job=job,
            client=user,
            freelancer=freelancer
        )
        
        # Create initial message
        Message.objects.create(
            conversation=conversation,
            sender=user,
            content=initial_message
        )
        
        return conversation