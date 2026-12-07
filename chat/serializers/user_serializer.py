from rest_framework import serializers
from chat.models import User
from minio import Minio
from datetime import timedelta
import os

class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = User
        exclude = ('last_login', 'created_by', 'updated_by', 'created_at', 'updated_at', 'deleted', 'is_staff',)

    def to_representation(self, instance):
        organization_name = instance.organization.name if instance.organization else None
        profile_image = instance.profile_image if instance.profile_image else None

        instance = super().to_representation(instance)
        instance['organization_name'] = organization_name
        instance['profile_image'] = self.fetch_attachments(profile_image) if profile_image else None
        
        return instance

    def fetch_attachments(self, filename):
        client = Minio(os.environ["BUCKET_HOST"],access_key=os.environ["BUCKET_KEY"],secret_key=os.environ["BUCKET_SECRET"])
        bucket_name = os.environ["BUCKET_NAME"]

        url = client.get_presigned_url(
            "GET",
            bucket_name,
            filename,
            expires=timedelta(days=1),
        )

        return url
