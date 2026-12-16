from chat.decorator import permission_required
from chat.serializers import IssueSerializer, IssueTypeSerializer, CommentSerializer
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from chat.models import Issue, IssueType, Comment
from chat.filters import IssueFilter, IssueTypeFilter, CommentFilter
from rest_framework.generics import ListAPIView
from chat.util import CustomPagination
from minio import Minio
from pathlib import Path
from dotenv import load_dotenv
import os
from datetime import datetime, timedelta

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

# region Issue List Create View
class IssueListCreateView(ListAPIView):
    permission_classes = (IsAuthenticated,)
    pagination_class = CustomPagination
    serializer_class = IssueSerializer
    filterset_class = IssueFilter

    @permission_required(['get_issues'])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    def get_queryset(self):
        return Issue.objects.filter(deleted=False, organization=self.request.user.organization).order_by("-id")

    @permission_required(['create_issue'])
    def post(self, request, *args, **kwargs):
        data = request.data
        data['reported_by'] = request.user.id
        url = ""
        attachment = data.pop("attachment") if data.get("attachment") else None

        client = Minio(os.environ["BUCKET_HOST"],access_key=os.environ["BUCKET_KEY"],secret_key=os.environ["BUCKET_SECRET"])
        serializer = self.serializer_class(data=data)
        if serializer.is_valid():
            issue = serializer.save(created_by = request.user, updated_at = datetime.now(), updated_by = request.user, organization = self.request.user.organization)

            if attachment:
                file_path = f"chat_app/issues/{issue.id}/{attachment}"
                url = client.presigned_put_object(os.environ["BUCKET_NAME"], file_path, expires=timedelta(hours=2))

                issue.attachments = file_path
                issue.save()

            return Response({"msg": "Issue Created Successfully", "url": url}, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# region Comment List Create View
class CommentListCreateView(ListAPIView):
    permission_classes = (IsAuthenticated,)
    pagination_class = CustomPagination
    serializer_class = CommentSerializer
    filterset_class = CommentFilter

    @permission_required(['get_comments'])
    def get(self, request, *args, **kwargs):
        return super().get(self, request, *args, **kwargs)

    def get_queryset(self):
        return Comment.objects.filter(deleted=False, issue=self.request.GET.get("issue"))

    @permission_required(['create_comment'])
    def post(self, request, *args, **kwargs):
        data = request.data

        serializer = self.serializer_class(data=data)
        if serializer.is_valid():
            serializer.save(created_by = request.user, updated_at = datetime.now(), updated_by = request.user)

            return Response({"msg": "Comment Created Successfully"}, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# region Issue Type List Create View
class IssueTypeListCreateView(ListAPIView):
    permission_classes = (IsAuthenticated,)
    pagination_class = CustomPagination
    serializer_class = IssueTypeSerializer
    filterset_class = IssueTypeFilter

    @permission_required(['get_issue_types'])
    def get(self, request, *args, **kwargs):
        return super().get(self, request, *args, **kwargs)

    def get_queryset(self):
        return IssueType.objects.filter(deleted=False).order_by("-id")

    @permission_required(['create_issue_type'])
    def post(self, request, *args, **kwargs):
        data = request.data

        serializer = self.serializer_class(data=data)
        if serializer.is_valid():
            serializer.save(created_by = request.user, updated_at = datetime.now(), updated_by = request.user)

            return Response({"msg": "Issue Type Created Successfully"}, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)