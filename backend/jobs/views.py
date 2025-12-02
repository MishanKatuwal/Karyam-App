from rest_framework import viewsets, permissions, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from .models import Job, Category, JobAttachment
from .serializers import JobSerializer, JobCreateSerializer, CategorySerializer, JobAttachmentSerializer
from users.permissions import IsClientOrReadOnly
# Remove this import from here
# from notifications.services import notify_job_posted

class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAuthenticated]

class JobViewSet(viewsets.ModelViewSet):
    queryset = Job.objects.all()
    serializer_class = JobSerializer
    permission_classes = [permissions.IsAuthenticated, IsClientOrReadOnly]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'job_type', 'experience_level', 'is_remote', 'status']
    search_fields = ['title', 'description', 'skills__name']
    ordering_fields = ['created_at', 'deadline', 'budget', 'hourly_rate_min']
    ordering = ['-created_at']
    
    def get_serializer_class(self):
        if self.action == 'create':
            return JobCreateSerializer
        return JobSerializer
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context.update({'request': self.request})
        return context
    
    def perform_create(self, serializer):
        job = serializer.save()
        
        # Move the import here to avoid circular imports
        try:
            from notifications.services import notify_job_posted
            # Notify freelancers about new job
            notify_job_posted(job)
        except ImportError:
            # Handle the case where notifications app is not available
            print("Notification service not available")
    
    @action(detail=False, methods=['get'])
    def my_jobs(self, request):
        """Get all jobs posted by the current user (client)"""
        if request.user.user_type != 'client':
            return Response(
                {'error': 'Only clients can view their posted jobs.'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        jobs = Job.objects.filter(client=request.user)
        serializer = self.get_serializer(jobs, many=True)
        return Response(serializer.data)

class JobAttachmentViewSet(viewsets.ModelViewSet):
    serializer_class = JobAttachmentSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return JobAttachment.objects.filter(job__client=self.request.user)
    
    def perform_create(self, serializer):
        job_id = self.request.data.get('job_id')
        try:
            job = Job.objects.get(id=job_id, client=self.request.user)
            serializer.save(job=job)
        except Job.DoesNotExist:
            return Response(
                {'error': 'Job not found or you are not the owner.'},
                status=status.HTTP_404_NOT_FOUND
            )