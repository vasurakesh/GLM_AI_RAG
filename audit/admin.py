from django.contrib import admin
from .models import AuditLog

@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'action', 'ip_address', 'created_at')
    list_filter = ('action',)
    search_fields = ('user__username', 'details')
    readonly_fields = ('user', 'action', 'ip_address', 'details', 'created_at')
    
    # Prevent adding or deleting audit logs manually from Admin
    def has_add_permission(self, request):
        return False
    def has_delete_permission(self, request, obj=None):
        return False