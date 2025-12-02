from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import JobViewSet, CategoryViewSet, JobAttachmentViewSet

router = DefaultRouter()
router.register(r'', JobViewSet)
router.register(r'categories', CategoryViewSet)
router.register(r'attachments', JobAttachmentViewSet, basename='job-attachments')

urlpatterns = [
    path('', include(router.urls)),
]