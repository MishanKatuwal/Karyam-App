from rest_framework import serializers
from .models import Job, Category, JobAttachment
from users.serializers import UserSerializer, SkillSerializer

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'description']

class JobAttachmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = JobAttachment
        fields = ['id', 'file', 'file_name', 'uploaded_at']
        read_only_fields = ['id', 'uploaded_at']

class JobSerializer(serializers.ModelSerializer):
    client = UserSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    skills = SkillSerializer(many=True, read_only=True)
    attachments = JobAttachmentSerializer(many=True, read_only=True)
    
    class Meta:
        model = Job
        fields = [
            'id', 'title', 'description', 'client', 'category', 'skills',
            'job_type', 'budget', 'hourly_rate_min', 'hourly_rate_max',
            'experience_level', 'estimated_duration', 'deadline', 'location',
            'is_remote', 'status', 'created_at', 'updated_at', 'attachments'
        ]
        read_only_fields = ['id', 'client', 'created_at', 'updated_at']

class JobCreateSerializer(serializers.ModelSerializer):
    category_id = serializers.IntegerField(write_only=True)
    skill_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True
    )
    
    class Meta:
        model = Job
        fields = [
            'title', 'description', 'category_id', 'skill_ids',
            'job_type', 'budget', 'hourly_rate_min', 'hourly_rate_max',
            'experience_level', 'estimated_duration', 'deadline', 'location',
            'is_remote'
        ]
    
    def validate(self, attrs):
        job_type = attrs.get('job_type')
        budget = attrs.get('budget')
        hourly_rate_min = attrs.get('hourly_rate_min')
        hourly_rate_max = attrs.get('hourly_rate_max')
        
        if job_type == 'fixed' and not budget:
            raise serializers.ValidationError({'budget': 'Budget is required for fixed price jobs.'})
        
        if job_type == 'hourly' and (not hourly_rate_min or not hourly_rate_max):
            raise serializers.ValidationError({'hourly_rate': 'Hourly rate range is required for hourly jobs.'})
        
        return attrs
    
    def create(self, validated_data):
        category_id = validated_data.pop('category_id')
        skill_ids = validated_data.pop('skill_ids')
        
        from users.models import Skill
        
        job = Job.objects.create(
            client=self.context['request'].user,
            category_id=category_id,
            **validated_data
        )
        
        # Add skills
        for skill_id in skill_ids:
            try:
                skill = Skill.objects.get(id=skill_id)
                job.skills.add(skill)
            except Skill.DoesNotExist:
                pass
        
        return job