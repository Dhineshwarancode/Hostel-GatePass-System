from django.contrib import admin
from .models import GatepassRequest

@admin.register(GatepassRequest)
class GatepassRequestAdmin(admin.ModelAdmin):
    list_display = ['id', 'student', 'date', 'status', 'out_time', 'in_time', 'is_used', 'created_at']
    list_filter = ['status', 'is_used', 'date']
    search_fields = ['student__email', 'reason']
    readonly_fields = ['qr_code', 'created_at', 'updated_at']
