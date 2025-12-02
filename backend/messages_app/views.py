from rest_framework import viewsets, permissions, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import Conversation, Message, Attachment
from .serializers import (
    ConversationSerializer, ConversationCreateSerializer,
    MessageSerializer, MessageCreateSerializer,
    AttachmentSerializer
)
from .permissions import IsConversationParticipant, IsMessageSender
from notifications.services import notify_new_message

class ConversationViewSet(viewsets.ModelViewSet):
    queryset = Conversation.objects.all()
    serializer_class = ConversationSerializer
    permission_classes = [permissions.IsAuthenticated, IsConversationParticipant]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['updated_at', 'created_at']
    ordering = ['-updated_at']
    
    def get_serializer_class(self):
        if self.action == 'create':
            return ConversationCreateSerializer
        return ConversationSerializer
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context.update({'request': self.request})
        return context
    
    def get_queryset(self):
        user = self.request.user
        return Conversation.objects.filter(
            models.Q(client=user) | models.Q(freelancer=user)
        )
    
    @action(detail=False, methods=['get'])
    def my_conversations(self, request):
        """Get all conversations for the current user"""
        conversations = self.get_queryset()
        serializer = self.get_serializer(conversations, many=True)
        return Response(serializer.data)

class MessageViewSet(viewsets.ModelViewSet):
    queryset = Message.objects.all()
    serializer_class = MessageSerializer
    permission_classes = [permissions.IsAuthenticated, IsMessageSender]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['conversation']
    ordering_fields = ['created_at']
    ordering = ['created_at']
    
    def get_serializer_class(self):
        if self.action == 'create':
            return MessageCreateSerializer
        return MessageSerializer
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context.update({'request': self.request})
        return context
    
    def get_queryset(self):
        user = self.request.user
        return Message.objects.filter(
            models.Q(conversation__client=user) | models.Q(conversation__freelancer=user)
        )
    
    def perform_create(self, serializer):
        message = serializer.save()
        
        # Notify recipient about new message
        notify_new_message(message)
    
    @action(detail=False, methods=['post'])
    def mark_as_read(self, request):
        """Mark messages as read"""
        conversation_id = request.data.get('conversation_id')
        
        if not conversation_id:
            return Response(
                {'error': 'conversation_id is required.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            conversation = Conversation.objects.get(id=conversation_id)
        except Conversation.DoesNotExist:
            return Response(
                {'error': 'Conversation not found.'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Check if user is a participant in the conversation
        user = request.user
        if conversation.client != user and conversation.freelancer != user:
            return Response(
                {'error': 'You are not a participant in this conversation.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Mark all messages from the other user as read
        Message.objects.filter(
            conversation=conversation,
            is_read=False
        ).exclude(
            sender=user
        ).update(is_read=True)
        
        return Response({'status': 'messages marked as read'})