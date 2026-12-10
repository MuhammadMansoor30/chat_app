import django_filters as filters
from chat.models import User, Role, Organization, Issue, IssueType, Comment

class OrganizationFilter(filters.FilterSet):
    name = filters.CharFilter(field_name="name", lookup_expr="icontains")

    class Meta:
        model = Organization
        fields = ['name']

class RoleFilter(filters.FilterSet):
    name = filters.CharFilter(field_name="name", lookup_expr="icontains")

    class Meta:
        model = Role
        fields = ['name']

class IssueFilter(filters.FilterSet):
    name = filters.CharFilter(field_name="name", lookup_expr="icontains")
    status = filters.NumberFilter(field_name="status", lookup_expr="exact")
    type   = filters.NumberFilter(field_name="type", lookup_expr="exact")

    class Meta:
        model = Issue
        fields = ['name', 'status', 'type']

class CommentFilter(filters.FilterSet):
    issue   = filters.NumberFilter(field_name="issue", lookup_expr="exact")

    class Meta:
        model = Comment
        fields = ['issue']

class IssueTypeFilter(filters.FilterSet):
    name = filters.CharFilter(field_name="name", lookup_expr="icontains")

    class Meta:
        model = IssueType
        fields = ['name']