from django.contrib import admin
from .models import Payment, Transaction, Withdrawal

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('id', 'job', 'client', 'freelancer', 'amount', 'status', 'created_at')
    list_filter = ('status',)
    search_fields = ('job__title', 'client__email', 'freelancer__email')
    date_hierarchy = 'created_at'

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('id', 'payment', 'amount', 'transaction_type', 'status', 'created_at')
    list_filter = ('transaction_type', 'status')
    search_fields = ('payment__job__title', 'payment__client__email', 'payment__freelancer__email')
    date_hierarchy = 'created_at'

@admin.register(Withdrawal)
class WithdrawalAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'amount', 'status', 'created_at')
    list_filter = ('status',)
    search_fields = ('user__email',)
    date_hierarchy = 'created_at'