from rest_framework import viewsets, permissions, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import Bid
from .serializers import BidSerializer, BidCreateSerializer
from .permissions import IsFreelancerOrReadOnly, IsBidOwnerOrJobOwner, CanAcceptBid
from notifications.services import notify_bid_submitted, notify_bid_accepted, notify_bid_rejected

class BidViewSet(viewsets.ModelViewSet):
    queryset = Bid.objects.all()
    serializer_class = BidSerializer
    permission_classes = [permissions.IsAuthenticated, IsFreelancerOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['job', 'status']
    ordering_fields = ['created_at', 'amount', 'delivery_time']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        if self.action == 'create':
            return BidCreateSerializer
        return BidSerializer
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context.update({'request': self.request})
        return context
    
    def get_permissions(self):
        if self.action in ['retrieve', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAuthenticated(), IsBidOwnerOrJobOwner()]
        elif self.action in ['accept', 'reject']:
            return [permissions.IsAuthenticated(), CanAcceptBid()]
        return super().get_permissions()
    
    def perform_create(self, serializer):
        bid = serializer.save()
        
        # Notify job owner about new bid
        notify_bid_submitted(bid)
    
    @action(detail=True, methods=['post'])
    def accept(self, request, pk=None):
        bid = self.get_object()
        
        if bid.status != 'pending':
            return Response(
                {'error': 'Only pending bids can be accepted.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Update bid status
        bid.status = 'accepted'
        bid.save()
        
        # Update job status
        job = bid.job
        job.status = 'in_progress'
        job.save()
        
        # Reject all other bids for this job
        other_bids = Bid.objects.filter(job=job, status='pending').exclude(id=bid.id)
        for other_bid in other_bids:
            other_bid.status = 'rejected'
            other_bid.save()
            notify_bid_rejected(other_bid)
        
        # Notify freelancer about accepted bid
        notify_bid_accepted(bid)
        
        serializer = self.get_serializer(bid)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        bid = self.get_object()
        
        if bid.status != 'pending':
            return Response(
                {'error': 'Only pending bids can be rejected.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Update bid status
        bid.status = 'rejected'
        bid.save()
        
        # Notify freelancer about rejected bid
        notify_bid_rejected(bid)
        
        serializer = self.get_serializer(bid)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def my_bids(self, request):
        """Get all bids submitted by the current user (freelancer)"""
        if request.user.user_type != 'freelancer':
            return Response(
                {'error': 'Only freelancers can view their bids.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        bids = Bid.objects.filter(freelancer=request.user)
        serializer = self.get_serializer(bids, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def job_bids(self, request):
        """Get all bids for jobs posted by the current user (client)"""
        if request.user.user_type != 'client':
            return Response(
                {'error': 'Only clients can view bids for their jobs.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        bids = Bid.objects.filter(job__client=request.user)
        serializer = self.get_serializer(bids, many=True)
        return Response(serializer.data)