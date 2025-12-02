from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import UserViewSet, SkillViewSet, EducationViewSet, ExperienceViewSet, PortfolioViewSet

router = DefaultRouter()
router.register(r'', UserViewSet)
router.register(r'skills', SkillViewSet)
router.register(r'education', EducationViewSet, basename='education')
router.register(r'experience', ExperienceViewSet, basename='experience')
router.register(r'portfolio', PortfolioViewSet, basename='portfolio')

urlpatterns = [
    path('', include(router.urls)),
]