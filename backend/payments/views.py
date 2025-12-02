from rest_framework import viewsets, permissions, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import Payment, Transaction, Withdrawal
from .serializers import (
    PaymentSerializer, PaymentCreateSerializer,
    WithdrawalSerializer, WithdrawalCreateSerializer
)
from .permissions import IsClientOrReadOnly, IsPaymentParticipant, IsWithdrawalOwner
from notifications.services import notify_payment_created, notify_payment_completed, notify_withdrawal_status_changed

class PaymentViewSet(viewsets.ModelViewSet):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
    permission_classes = [permissions.IsAuthenticated, IsClientOrReadOnly, IsPaymentParticipant]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['job', 'status']
    ordering_fields = ['created_at', 'amount']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        if self.action == 'create':
            return PaymentCreateSerializer
        return PaymentSerializer
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context.update({'request': self.request})
        return context
    
    def get_queryset(self):
        user = self.request.user
        return Payment.objects.filter(
            models.Q(client=user) | models.Q(freelancer=user)
        )
    
    def perform_create(self, serializer):
        payment = serializer.save()
        
        # Notify freelancer about new payment
        notify_payment_created(payment)
    
    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        payment = self.get_object()
        
        # Check if user is the client
        if payment.client != request.user:
            return Response(
                {'error': 'Only the client can complete the payment.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Check if payment is pending
        if payment.status != 'pending':
            return Response(
                {'error': 'Only pending payments can be completed.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Update payment status
        payment.status = 'completed'
        payment.save()
        
        # Update transaction status
        transaction = payment.transactions.first()
        if transaction:
            transaction.status = 'completed'
            transaction.save()
        
        # Update job status if all payments are completed
        job = payment.job
        if not job.payments.filter(status='pending').exists():
            job.status = 'completed'
            job.save()
        
        # Notify freelancer about completed payment
        notify_payment_completed(payment)
        
        serializer = self.get_serializer(payment)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def my_payments(self, request):
        """Get all payments for the current user"""
        payments = self.get_queryset()
        serializer = self.get_serializer(payments, many=True)
        return Response(serializer.data)

class WithdrawalViewSet(viewsets.ModelViewSet):
    queryset = Withdrawal.objects.all()
    serializer_class = WithdrawalSerializer
    permission_classes = [permissions.IsAuthenticated, IsWithdrawalOwner]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['created_at', 'amount']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        if self.action == 'create':
            return WithdrawalCreateSerializer
        return WithdrawalSerializer
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context.update({'request': self.request})
        return context
    
    def get_queryset(self):
        user = self.request.user
        return Withdrawal.objects.filter(user=user)
    
    def perform_create(self, serializer):
        withdrawal = serializer.save()
        
        # Notify admin about new withdrawal request
        # This would typically be handled by an admin notification system
        
    @action(detail=False, methods=['get'])
    def my_withdrawals(self, request):
        """Get all withdrawals for the current user"""
        withdrawals = self.get_queryset()
        serializer = self.get_serializer(withdrawals, many=True)
        return Response(serializer.data)