from chat.decorator import permission_required
from chat.serializers import UserSerializer
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from chat.models import User
from rest_framework.views import APIView
from django.http import Http404
from datetime import timedelta
from minio import Minio
import os

class UserDetailView(APIView):
    permission_classes = (IsAuthenticated, )

    def get_object(self, pk):
        try:
            return User.objects.get(pk=pk)
        except:
            return Http404
    
    def get(self, request, pk, *args, **kwargs):
        user = self.get_object(pk)
        serializer = UserSerializer(user)
        return Response(serializer.data, status=status.HTTP_200_OK)
        
    @permission_required(['user_update'])
    def put(self, request, pk, *args, **kwargs):
        user = self.get_object(pk)
        image_path = request.data.get("image")

        try:
            client = Minio(os.environ["BUCKET_HOST"],access_key=os.environ["BUCKET_KEY"],secret_key=os.environ["BUCKET_SECRET"])
            file_path = f"chat_app/profile_images/{user.id}/{image_path}"

            url = client.presigned_put_object(os.environ["BUCKET_NAME"], file_path, expires=timedelta(hours=2))

            user.profile_image = file_path
            user.save()
            
            return Response({"url": url}, status=status.HTTP_200_OK)
        
        except Exception as e:
            return Response({"msg": "Error Uploading image date"}, status=status.HTTP_400_BAD_REQUEST)