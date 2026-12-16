from django.db import models
from .at_by_mixin import AtByMixin
from simple_history.models import HistoricalRecords

# region Issue Model
class Issue(AtByMixin):
    PENDING = 0
    IN_PROGRESS = 1
    RESOLVED = 2
    CLOSED = 3
    MORE_INFO_NEEDED = 4
    OUT_OF_SCOPE = 5
    STATUS_TYPES = ((PENDING, "Pending"),
    (IN_PROGRESS, "In Progress"),
    (RESOLVED, "Resolved"),
    (CLOSED, "Closed"))
    (MORE_INFO_NEEDED, "More Info Needed"),
    (OUT_OF_SCOPE, "Out of Scope"),

    PRIORITY_CHOICES = [
        ("low", "Low"),
        ("medium", "Medium"),
        ("high", "High"),
    ]

    name         = models.CharField(max_length=255)
    description  = models.TextField(null=True, blank=True)
    attachments  = models.CharField(max_length=255, null=True, blank=True)
    status       = models.IntegerField(choices=STATUS_TYPES, default=STATUS_TYPES[0][0])
    type         = models.ForeignKey("IssueType", on_delete=models.DO_NOTHING)
    priority     = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default="low")
    assigned_to  = models.ForeignKey("User", on_delete=models.DO_NOTHING, null=True, blank=True, related_name='assigned_to')
    reported_by  = models.ForeignKey("User", on_delete=models.DO_NOTHING)
    resolved_at  = models.DateTimeField(null=True, blank=True)
    remarks      = models.CharField(max_length=255, null=True, blank=True)
    organization = models.ForeignKey("Organization", on_delete=models.DO_NOTHING, null=True, blank=True)
    history      = HistoricalRecords()


    def __str__(self):
        return f"{self.name} | {self.type} | {self.status}"


# region Comment Model
class Comment(AtByMixin):
    text    = models.TextField(null=True, blank=True)
    issue   = models.ForeignKey("Issue", on_delete=models.DO_NOTHING, null=True, blank=True)
    history = HistoricalRecords()

    def __str__(self):
        return f"{self.issue.name} | {self.created_by}"


# region IssueType Model
class IssueType(AtByMixin):
    name    = models.CharField(max_length=255)
    history = HistoricalRecords()

    def __str__(self):
        return self.name