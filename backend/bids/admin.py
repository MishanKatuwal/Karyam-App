from django.contrib import admin
from .models import Bid

@admin.register(Bid)
class BidAdmin(admin.ModelAdmin):
    list_display = ('job', 'freelancer', 'amount', 'status', 'created_at')
    list_filter = ('status',)
    search_fields = ('job__title', 'freelancer__email', 'freelancer__first_name', 'freelancer__last_name')
    date_hierarchy = 'created_at'