from rest_framework import serializers
from .models import Bid
from users.serializers import UserSerializer
from jobs.serializers import JobSerializer

class BidSerializer(serializers.ModelSerializer):
    freelancer = UserSerializer(read_only=True)
    job = JobSerializer(read_only=True)
    
    class Meta:
        model = Bid
        fields = ['id', 'job', 'freelancer', 'amount', 'delivery_time', 
                  'cover_letter', 'status', 'created_at', 'updated_at']
        read_only_fields = ['id', 'freelancer', 'job', 'created_at', 'updated_at']

class BidCreateSerializer(serializers.ModelSerializer):
    job_id = serializers.IntegerField(write_only=True)
    
    class Meta:
        model = Bid
        fields = ['job_id', 'amount', 'delivery_time', 'cover_letter']
    
    def validate(self, attrs):
        job_id = attrs.get('job_id')
        user = self.context['request'].user
        
        from jobs.models import Job
        
        try:
            job = Job.objects.get(id=job_id)
        except Job.DoesNotExist:
            raise serializers.ValidationError({'job_id': 'Job not found.'})
        
        # Check if job is open
        if job.status != 'open':
            raise serializers.ValidationError({'job_id': 'This job is not open for bidding.'})
        
        # Check if user is a freelancer
        if user.user_type != 'freelancer':
            raise serializers.ValidationError({'freelancer': 'Only freelancers can submit bids.'})
        
        # Check if user has already bid on this job
        if Bid.objects.filter(job=job, freelancer=user).exists():
            raise serializers.ValidationError({'job_id': 'You have already bid on this job.'})
        
        return attrs
    
    def create(self, validated_data):
        job_id = validated_data.pop('job_id')
        
        from jobs.models import Job
        
        job = Job.objects.get(id=job_id)
        
        bid = Bid.objects.create(
            job=job,
            freelancer=self.context['request'].user,
            **validated_data
        )
        
        return bid