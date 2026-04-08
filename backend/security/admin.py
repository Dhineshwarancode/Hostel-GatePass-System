from django.contrib import admin
from .models import EntryExitLog

@admin.register(EntryExitLog)
class EntryExitLogAdmin(admin.ModelAdmin):
    list_display = ['id', 'gatepass', 'scan_result', 'scan_time', 'verified_by']
    list_filter = ['scan_result']
    readonly_fields = ['scan_time']
