from django.db import models
from gatepass.models import GatepassRequest
from accounts.models import User


class EntryExitLog(models.Model):
    gatepass = models.ForeignKey(GatepassRequest, on_delete=models.CASCADE, related_name='logs')
    verified_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='verified_logs')
    scan_time = models.DateTimeField(auto_now_add=True)
    entry_time = models.DateTimeField(null=True, blank=True)
    exit_time = models.DateTimeField(null=True, blank=True)
    scan_result = models.CharField(max_length=20, default='VALID')  # VALID, INVALID, EXPIRED
    notes = models.TextField(blank=True, null=True)

    class Meta:
        db_table = 'entry_exit_logs'
        ordering = ['-scan_time']

    def __str__(self):
        return f"Log for GP-{self.gatepass_id} by {self.verified_by} at {self.scan_time}"
