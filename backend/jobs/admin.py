from django.contrib import admin
from .models import Category, Job, JobAttachment

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)

class JobAttachmentInline(admin.TabularInline):
    model = JobAttachment
    extra = 1

@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ('title', 'client', 'job_type', 'status', 'created_at')
    list_filter = ('status', 'job_type', 'experience_level', 'is_remote')
    search_fields = ('title', 'description', 'client__email', 'client__first_name', 'client__last_name')
    date_hierarchy = 'created_at'
    inlines = [JobAttachmentInline]