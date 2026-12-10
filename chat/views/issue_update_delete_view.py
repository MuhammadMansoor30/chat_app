from chat.decorator import permission_required
from chat.serializers import IssueSerializer, IssueTypeSerializer, CommentSerializer
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from chat.models import Issue, IssueType, Comment
from rest_framework.views import APIView
from django.http import Http404
from datetime import datetime

# region Issue Detail View
class IssueDetailView(APIView):
    permission_classes = (IsAuthenticated, )

    def get_object(self, pk):
        try:
            return Issue.objects.get(pk=pk)
        except:
            return Http404
    
    def get(self, request, pk, *args, **kwargs):
        issue = self.get_object(pk)
        serializer = IssueSerializer(issue)

        return Response(serializer.data, status=status.HTTP_200_OK)

    @permission_required(['update_issue'])
    def patch(self, request, pk):
        issue = self.get_object(pk)

        if issue is None:
            return Response({"msg": "Issue not found"}, status=status.HTTP_404_NOT_FOUND)

        serializer = IssueSerializer(issue, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save(updated_at = datetime.now(), updated_by = request.user)
            return Response({"msg": "Issue Updated Successfully"}, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @permission_required(['delete_issue'])
    def delete(self, request, pk):
        issue = self.get_object(pk)

        if issue is None:
            return Response({"msg": "Issue not found"}, status=status.HTTP_404_NOT_FOUND)

        issue.updated_by = request.user
        issue.delete()

        return Response({"msg": "Issue deleted successfully"}, status=status.HTTP_200_OK)

# region Comment Detail View
class CommentDetailView(APIView):
    permission_classes = (IsAuthenticated, )

    def get_object(self, pk):
        try:
            return Comment.objects.get(pk=pk)
        except Comment.DoesNotExist:
            return Http404

    def get(self, request, pk, *args, **kwargs):
        comment = self.get_object(pk)
        serializer = CommentSerializer(comment)

        return Response(serializer.data, status=status.HTTP_200_OK)

    @permission_required(['update_comment'])
    def patch(self, request, pk):
        comment = self.get_object(pk)

        if comment is None:
            return Response({"msg": "Comment not found"}, status=status.HTTP_404_NOT_FOUND)

        serializer = CommentSerializer(comment, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save(updated_at = datetime.now(), updated_by = request.user)
            return Response({"msg": "Comment Updated Successfully"}, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @permission_required(['delete_comment'])
    def delete(self, request, pk):
        comment = self.get_object(pk)

        if comment is None:
            return Response({"msg": "Comment not found"}, status=status.HTTP_404_NOT_FOUND)

        comment.updated_by = request.user
        comment.delete()

        return Response({"msg": "Comment deleted successfully"}, status=status.HTTP_200_OK)

# region Issue Type Detail View
class IssueTypeDetailView(APIView):
    permission_classes = (IsAuthenticated, )
    
    def get_object(self, pk):
        try:
            return IssueType.objects.get(pk=pk)
        except IssueType.DoesNotExist:
            return Http404

    @permission_required(['update_issue_type'])
    def patch(self, request, pk):
        issue_type = self.get_object(pk)

        if issue_type is None:
            return Response({"msg": "Issue type not found"}, status=status.HTTP_404_NOT_FOUND)

        serializer = IssueTypeSerializer(issue_type, data=request.data, partial=True)

        if serializer.is_valid():
            serializer.save(updated_at = datetime.now(), updated_by = request.user)
            return Response({"msg": "Issue Type Updated Successfully"}, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @permission_required(['delete_issue_type'])
    def delete(self, request, pk):
        issue_type = self.get_object(pk)

        if issue_type is None:
            return Response({"msg": "Issue type not found"}, status=status.HTTP_404_NOT_FOUND)

        issue_type.updated_by = request.user
        issue_type.delete()

        return Response({"message": "Issue type deleted successfully"}, status=status.HTTP_200_OK)