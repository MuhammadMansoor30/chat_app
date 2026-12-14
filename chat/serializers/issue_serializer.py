from rest_framework import serializers
from chat.models import Issue, IssueType, Comment
from minio import Minio
from pathlib import Path
from dotenv import load_dotenv
from datetime import timedelta
import os

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

# region Issue Serializer
class IssueSerializer(serializers.ModelSerializer):
    class Meta:
        model = Issue
        fields = '__all__'

    def to_representation(self, instance):
        type_name = instance.type.name if instance.type else None
        assigned_to_name = instance.assigned_to.full_name if instance.assigned_to else None
        reported_by_name = instance.reported_by.full_name if instance.reported_by else None
        organization_name = instance.organization.name if instance.organization else None
        attachment = instance.attachments if instance.attachments else None
        instance = super().to_representation(instance)
        instance['type_name'] = type_name
        instance['assigned_to_name'] = assigned_to_name
        instance['reported_by_name'] = reported_by_name
        instance['organization_name'] = organization_name
        instance['attachments'] = self.fetch_attachments(attachment) if attachment else None
        
        return instance
    
    def fetch_attachments(self, filename):
        client = Minio(os.environ["BUCKET_HOST"],access_key=os.environ["BUCKET_KEY"],secret_key=os.environ["BUCKET_SECRET"])
        bucket_name = os.environ["BUCKET_NAME"]

        url = client.get_presigned_url(
            "GET",
            bucket_name,
            filename,
            expires=timedelta(minutes=5),
        )

        return url

# region Comment Serializer
class CommentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = '__all__'
    
    def to_representation(self, instance):
        issue_name = instance.issue.name if instance.issue else None
        created_by_name = instance.created_by.full_name if instance.created_by else None
        instance = super().to_representation(instance)
        instance['issue_name'] = issue_name
        instance['created_by_name'] = created_by_name
        
        return instance

# region IssueType Serializer
class IssueTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = IssueType
        fields = '__all__'