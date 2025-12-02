from rest_framework import serializers
from .models import Review
from users.serializers import UserSerializer
from jobs.serializers import JobSerializer

class ReviewSerializer(serializers.ModelSerializer):
    reviewer = UserSerializer(read_only=True)
    reviewee = UserSerializer(read_only=True)
    job = JobSerializer(read_only=True)
    
    class Meta:
        model = Review
        fields = ['id', 'job', 'reviewer', 'reviewee', 'rating', 'content', 'created_at', 'updated_at']
        read_only_fields = ['id', 'reviewer', 'reviewee', 'job', 'created_at', 'updated_at']

class ReviewCreateSerializer(serializers.ModelSerializer):
    job_id = serializers.IntegerField(write_only=True)
    reviewee_id = serializers.IntegerField(write_only=True)
    
    class Meta:
        model = Review
        fields = ['job_id', 'reviewee_id', 'rating', 'content']
    
    def validate(self, attrs):
        job_id = attrs.get('job_id')
        reviewee_id = attrs.get('reviewee_id')
        user = self.context['request'].user
        
        from jobs.models import Job
        from users.models import User
        
        try:
            job = Job.objects.get(id=job_id)
            reviewee = User.objects.get(id=reviewee_id)
        except Job.DoesNotExist:
            raise serializers.ValidationError({'job_id': 'Job not found.'})
        except User.DoesNotExist:
            raise serializers.ValidationError({'reviewee_id': 'User not found.'})
        
        # Check if job is completed
        if job.status != 'completed':
            raise serializers.ValidationError({'job_id': 'Job is not completed yet.'})
        
        # Check if user is a participant in the job
        if job.client != user and job.bids.filter(freelancer=user, status='accepted').count() == 0:
            raise serializers.ValidationError({'job_id': 'You are not a participant in this job.'})
        
        # Check if reviewee is a participant in the job
        if job.client != reviewee and job.bids.filter(freelancer=reviewee, status='accepted').count() == 0:
            raise serializers.ValidationError({'reviewee_id': 'Reviewee is not a participant in this job.'})
        
        # Check if user is not reviewing themselves
        if user == reviewee:
            raise serializers.ValidationError({'reviewee_id': 'You cannot review yourself.'})
        
        # Check if user has already reviewed this user for this job
        if Review.objects.filter(job=job, reviewer=user, reviewee=reviewee).exists():
            raise serializers.ValidationError({'error': 'You have already reviewed this user for this job.'})
        
        return attrs
    
    def create(self, validated_data):
        job_id = validated_data.pop('job_id')
        reviewee_id = validated_data.pop('reviewee_id')
        
        from jobs.models import Job
        from users.models import User
        
        job = Job.objects.get(id=job_id)
        reviewee = User.objects.get(id=reviewee_id)
        user = self.context['request'].user
        
        review = Review.objects.create(
            job=job,
            reviewer=user,
            reviewee=reviewee,
            **validated_data
        )
        
        return review