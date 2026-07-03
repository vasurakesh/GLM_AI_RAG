from django.contrib import admin
from .models import AIModel, SystemSetting

@admin.register(AIModel)
class AIModelAdmin(admin.ModelAdmin):
    list_display = ('name', 'model_id', 'model_type', 'is_active')
    list_filter = ('model_type', 'is_active')

@admin.register(SystemSetting)
class SystemSettingAdmin(admin.ModelAdmin):
    list_display = ('key', 'value', 'description')