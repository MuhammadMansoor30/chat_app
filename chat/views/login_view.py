from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from chat.permissions import LoggingHasAPIKey
from chat.models import User, Organization, Role
from chat.serializers import UserSerializer, RoleLoginSerializer
from django.contrib.auth import authenticate
from pathlib import Path
from dotenv import load_dotenv
from datetime import datetime
from chat.util import get_tokens_for_user, set_access_cookies, set_refresh_cookies, get_permissions_from_roles
import requests, os, json

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

# region Login View
class LoginView(APIView):
    authentication_classes = ()
    permission_classes = (LoggingHasAPIKey,)

    def post(self, request, *args, **kwargs):
        data = request.data
        try:
            user = User.objects.get(username=data['username'])
            if user.type == User.MAIN_APP_USER:  
                res = requests.post(url=os.getenv("APP_LOGIN_URL"), data=json.dumps(data), headers={"Content-Type": "application/json"})
                if res.status_code == 200:
                    user.set_password(data.get("password"))
                    user.save()
                else:
                    return Response({"msg": "Invalid Credentials"}, status=status.HTTP_400_BAD_REQUEST)
        except User.DoesNotExist:
            res = requests.post(url=os.getenv("APP_LOGIN_URL"), data=json.dumps(data), headers={"Content-Type": "application/json"})
            if res.status_code == 200:
                res_data = res.json()

                user = User.objects.create(username=res_data['username'], first_name=res_data['first_name'], last_name=res_data['last_name'], mobile=res_data['mobile'], gender=res_data['gender'], type=User.MAIN_APP_USER)

                user.set_password(data.get("password"))
                user.save()

        authenticated_user = authenticate(username=data.get('username'), password=data.get('password'))
        if authenticated_user.deleted:
            return Response({"msg": "Invalid Credentials"}, status=status.HTTP_400_BAD_REQUEST)

        authenticated_user.last_login = datetime.now()
        response = Response()
        tokens = get_tokens_for_user(authenticated_user)

        # Add cookies if its web app else go for headers
        set_access_cookies(response, tokens['access'])
        set_refresh_cookies(response, tokens['refresh'])

        serializer = UserSerializer(authenticated_user)
        data = serializer.data

        roles = user.roles.all()
        permissions = get_permissions_from_roles(roles)

        data['roles'] = RoleLoginSerializer(roles, many=True).data
        data['permissions'] = permissions

        response.status_code = status.HTTP_200_OK
        response.headers['random_value_1'] = tokens['access']
        response.headers['random_value_2'] = tokens['refresh']
        
        response.data = {"msg": "Login Successful", "user": data}

        return response
    
# endregion

# region Register User View
class RegisterUserView(APIView):
    permission_classes = (LoggingHasAPIKey,)

    def post(self, request, *args, **kwargs):
        data = request.data
        organization_name = data.get("organization", None)
        organization = None

        if not (data.get("username") or data.get("first_name") or data.get("last_name") or data.get("email") or data.get("mobile") or data.get("gender") or data.get("password")):
            return Response({"msg": "Please Provide all the details required for registration"}, status=status.HTTP_400_BAD_REQUEST)
        
        if organization_name:
            organization, _ = Organization.objects.get_or_create(
                name__iexact=organization_name,
                defaults={"name": organization_name}
            )

        full_name = f"{data.get('first_name')} {data.get("last_name")}" 

        try:
            user, _ = User.objects.get_or_create(
                deleted=False, username=data.get("username"), 
                defaults={
                    "username": data.get("username"),
                    "first_name": data.get("first_name"),
                    "last_name": data.get("last_name"),
                    "full_name": full_name,
                    "mobile": data.get("mobile"),
                    "gender": data.get("gender"),
                    "organization": organization,
                })
            
            user.set_password(data.get("password"))
            role = Role.objects.get(code_name = 'chat_user')

            if role:
                user.roles.add(role)
                user.save()

            return Response({"msg": "Account created Succsessfully. Please Login to continue"}, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            return Response({"msg": str(e)}, status=status.HTTP_400_BAD_REQUEST)

# endregion