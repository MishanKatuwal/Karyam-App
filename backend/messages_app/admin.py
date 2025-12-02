from django.contrib import admin
from .models import Conversation, Message

class MessageInline(admin.TabularInline):
    model = Message
    extra = 0
    readonly_fields = ('sender', 'content', 'created_at')

@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ('id', 'job', 'client', 'freelancer', 'created_at')
    search_fields = ('job__title', 'client__email', 'freelancer__email')
    date_hierarchy = 'created_at'
    inlines = [MessageInline]

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('id', 'conversation', 'sender', 'created_at')
    list_filter = ('conversation',)
    search_fields = ('content', 'sender__email')
    date_hierarchy = 'created_at'