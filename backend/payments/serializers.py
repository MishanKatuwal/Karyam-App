from rest_framework import serializers
from .models import Payment, Transaction, Withdrawal
from users.serializers import UserSerializer
from jobs.serializers import JobSerializer

class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = ['id', 'payment', 'amount', 'transaction_type', 'status', 
                  'transaction_id', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']

class PaymentSerializer(serializers.ModelSerializer):
    client = UserSerializer(read_only=True)
    freelancer = UserSerializer(read_only=True)
    job = JobSerializer(read_only=True)
    transactions = TransactionSerializer(many=True, read_only=True)
    
    class Meta:
        model = Payment
        fields = ['id', 'job', 'client', 'freelancer', 'amount', 'description', 
                  'status', 'created_at', 'updated_at', 'transactions']
        read_only_fields = ['id', 'created_at', 'updated_at']

class PaymentCreateSerializer(serializers.ModelSerializer):
    job_id = serializers.IntegerField(write_only=True)
    freelancer_id = serializers.IntegerField(write_only=True)
    
    class Meta:
        model = Payment
        fields = ['job_id', 'freelancer_id', 'amount', 'description']
    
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
        
        # Check if job is in progress
        if job.status != 'in_progress':
            raise serializers.ValidationError({'job_id': 'Job is not in progress.'})
        
        return attrs
    
    def create(self, validated_data):
        job_id = validated_data.pop('job_id')
        freelancer_id = validated_data.pop('freelancer_id')
        
        from jobs.models import Job
        from users.models import User
        
        job = Job.objects.get(id=job_id)
        freelancer = User.objects.get(id=freelancer_id)
        user = self.context['request'].user
        
        payment = Payment.objects.create(
            job=job,
            client=user,
            freelancer=freelancer,
            **validated_data
        )
        
        # Create transaction record
        Transaction.objects.create(
            payment=payment,
            amount=payment.amount,
            transaction_type='deposit',
            status='pending'
        )
        
        return payment

class WithdrawalSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = Withdrawal
        fields = ['id', 'user', 'amount', 'payment_method', 'payment_details', 
                  'status', 'created_at', 'updated_at']
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']

class WithdrawalCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Withdrawal
        fields = ['amount', 'payment_method', 'payment_details']
    
    def validate(self, attrs):
        user = self.context['request'].user
        amount = attrs.get('amount')
        
        # Check if user is a freelancer
        if user.user_type != 'freelancer':
            raise serializers.ValidationError({'user': 'Only freelancers can request withdrawals.'})
        
        # Check if user has enough balance
        from django.db.models import Sum
        from .models import Payment
        
        total_earnings = Payment.objects.filter(
            freelancer=user,
            status='completed'
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        total_withdrawals = Withdrawal.objects.filter(
            user=user,
            status__in=['pending', 'approved', 'completed']
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        available_balance = total_earnings - total_withdrawals
        
        if amount > available_balance:
            raise serializers.ValidationError({'amount': f'Insufficient balance. Available: {available_balance}'})
        
        return attrs
    
    def create(self, validated_data):
        user = self.context['request'].user
        
        withdrawal = Withdrawal.objects.create(
            user=user,
            **validated_data
        )
        
        return withdrawal