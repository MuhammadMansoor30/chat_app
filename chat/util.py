from rest_framework import pagination
from rest_framework.response import Response
from django.conf import settings
from django.db import transaction
from django.db.models import Count
from django.utils import timezone
from channels.layers import get_channel_layer
from rest_framework_simplejwt.tokens import RefreshToken
from chat.models import User, Conversation, Message, MessagePreview
from channels.db import database_sync_to_async
from datetime import datetime

class CustomPagination(pagination.PageNumberPagination):
    
    def get_from(self):
        return int((self.page.paginator.per_page * self.page.number) - self.page.paginator.per_page + 1)

    def get_to(self):
        return self.get_from() + int(len(self.page.object_list)) - 1

    def get_paginated_response(self, data):
        return Response({
            'next': self.get_next_link(),
            'previous': self.get_previous_link(),
            'count': self.page.paginator.count,
            'total_pages': self.page.paginator.num_pages,
            'page_number': self.page.number,
            'per_page': self.page.paginator.per_page,
            'from': self.get_from(),
            'to': self.get_to(),
            'results': data
        })

def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)
    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }


def set_access_cookies(response, access_token):
    response.set_cookie(
        key=settings.SIMPLE_JWT['AUTH_ACCESS_COOKIE'],
        value=access_token,
        expires=settings.SIMPLE_JWT['ACCESS_TOKEN_LIFETIME'],
        secure=settings.SIMPLE_JWT['AUTH_COOKIE_SECURE'],
        httponly=settings.SIMPLE_JWT['AUTH_COOKIE_HTTP_ONLY'],
        samesite=settings.SIMPLE_JWT['AUTH_COOKIE_SAMESITE']
    )

def set_refresh_cookies(response, refresh_token):
    response.set_cookie(
        key=settings.SIMPLE_JWT['AUTH_REFRESH_COOKIE'],
        value=refresh_token,
        expires=settings.SIMPLE_JWT['REFRESH_TOKEN_LIFETIME'],
        secure=settings.SIMPLE_JWT['AUTH_COOKIE_SECURE'],
        httponly=settings.SIMPLE_JWT['AUTH_COOKIE_HTTP_ONLY'],
        samesite=settings.SIMPLE_JWT['AUTH_COOKIE_SAMESITE']
    )


def unset_cookies(response):
    response.delete_cookie(settings.SIMPLE_JWT['AUTH_ACCESS_COOKIE'])
    response.delete_cookie(settings.SIMPLE_JWT['AUTH_REFRESH_COOKIE'])
    response.delete_cookie(settings.CSRF_COOKIE_NAME)

def get_permissions_from_roles(roles):
    permissions = []

    for role in roles:
        role_permissions = role.permissions.all()
        for permission in role_permissions:
            permissions.append(permission.code_name)

    return permissions


ALLOWED_CONTENT_TYPES = [
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",  
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",   
    "application/vnd.ms-excel",                                               
    "application/x-compressed",        
    "application/x-zip-compressed",
    "application/pdf"                                         
]

def send_message_sync(sender_id, recipients, group_name, content, content_type, user, data=None):
    # content = content.strip()
    if not content:
        raise ValueError("No Content Provided")

    sender = User.objects.get(deleted=False, id=sender_id)
    recipients = User.objects.filter(deleted=False, id__in=recipients)
        
    # print(data)
    with transaction.atomic():
        # conversation = Conversation.objects.filter(participants__in=[sender, recipient]).distinct().first()    
        conversation = Conversation.objects.filter(participants__in=[sender, *recipients])

        if not group_name:
            conversation = conversation.annotate(num_participants=Count('participants', distinct=True)).filter(num_participants=2).first()
        else:
            conversation = conversation.filter(group_name=group_name).annotate(num_participants=Count('participants', distinct=True)).filter(num_participants__gte=2).first()

        if conversation is not None:
            conversation.last_message_time = datetime.now()
            conversation.last_message = content
            conversation.last_message_by = sender
            conversation.save()
            
        else:
            conversation = Conversation.objects.create(organization=user.organization, last_message_time=datetime.now(), last_message=content, last_message_by=sender)
            conversation.participants.add(sender, recipient)
            conversation.save()


        if content_type == "text":
            message = Message.objects.create(conversation=conversation, message=content, sender=sender, created_by=user, status=data['status'])
        elif "image" in content_type:
            message = Message.objects.create(conversation=conversation, attachment=content, sender=sender, created_by=user, status=data['status'], type=Message.PICTURE)
        elif "video" in content_type:
            message = Message.objects.create(conversation=conversation, attachment=content, sender=sender, created_by=user, status=data['status'], type=Message.VIDEO)
        elif content_type in ALLOWED_CONTENT_TYPES:
            message = Message.objects.create(conversation=conversation, attachment=content, sender=sender, created_by=user, status=data['status'], type=Message.DOCUMENT)
        elif "audio" in content_type:
            message = Message.objects.create(conversation=conversation, attachment=content, sender=sender, created_by=user, status=data['status'], type=Message.VOICE)

        for recipient in recipients:
            MessagePreview.objects.create(message=message, recipient=recipient, status=data['status'])

    return message

@database_sync_to_async
def send_message(sender_id, recipient_id, group_name, content, content_type, user, data=None):
    return send_message_sync(sender_id, recipient_id, group_name, content, content_type, user, data)

@database_sync_to_async
def change_user_status(user_id, status):
    User.objects.filter(id=user_id).update(is_online=status, last_seen=None if status else timezone.now())

@database_sync_to_async
def update_message_status(message_data, online_users):
    completed = False
    messages_list = []
    if message_data['event'] == 'message_delivered':
        if message_data['contact_id'] in online_users:
            message_previews = MessagePreview.objects.filter(deleted=False, recipient=message_data['contact_id']).exclude(status__in=[2,3])
            messages_list = list(message_previews.values_list("message_id", flat=True))

            message_previews.update(status=2, delivered_at=timezone.now())
            messages = Message.objects.filter(deleted=False, id__in=messages_list)

            for message in messages:
                message_preview_count = MessagePreview.objects.filter(deleted=False, message=message, status=2).count()
                messages_count = message.message_preview.filter(deleted=False).count()

                if message_preview_count == messages_count:
                    message.status = Message.DELIVERED
                    message.save()

                    completed = True

    elif message_data['event'] == 'message_seen':
        if message_data['recipients'] in online_users:
            message_previews = MessagePreview.objects.filter(deleted=False, recipient=message_data['recipients']).exclude(status=3)
            messages_list = list(message_previews.values_list("message_id", flat=True))

            message_previews.update(status=3, seen_at=timezone.now())

            messages = Message.objects.filter(deleted=False, id__in=messages_list)

            for message in messages:
                message_preview_count = MessagePreview.objects.filter(deleted=False, message=message, status=3).count()
                messages_count = message.message_preview.filter(deleted=False).count()

                if message_preview_count == messages_count:
                    message.status = Message.SEEN
                    message.save()

                    completed = True
    
    return completed, messages_list

    # Old Code will be reused if req (26-11-2026)
    #     if message_data['contact_id']:
    #         print("here", message_data['contact_id'])
    #         message_previews = MessagePreview.objects.filter(deleted=False, recipient=message_data['contact_id']).exclude(status__in=[2,3])
    #         messages_list = list(message_previews.values_list("message_id", flat=True))

    #         print(messages_list)
    #         message_previews.update(status=2, delivered_at=timezone.now())

    #         messages = Message.objects.filter(deleted=False, id__in=messages_list)
    #         print(messages)

    #         for message in messages:
    #             message_preview_count = MessagePreview.objects.filter(deleted=False, message=message, status=2).count()
    #             messages_count = message.message_preview.filter(deleted=False).count()
    #             print(message_preview_count, messages_count)
    #             if message_preview_count == messages_count:
    #                 message.status = Message.DELIVERED
    #                 message.save()

    #                 print("here Done", message.status, message.id)
    #                 completed = True
    #     else:
    #         message = Message.objects.get(deleted=False, id=message_data['message_id'])

    #         for recipient in message_data['recipients']:
    #             if recipient in online_users:
    #                 # print(recipient)
    #                 MessagePreview.objects.filter(deleted=False, message=message, recipient=recipient).update(status=2, delivered_at=timezone.now())

    #         message_preview_count = MessagePreview.objects.filter(deleted=False, message=message, status=2).count()
    #         messages_count = message.message_preview.filter(deleted=False).count()

    #         if message_preview_count == messages_count:
    #             message.status = Message.DELIVERED
    #             message.save()

    #             completed = True
    # elif message_data['event'] == 'message_seen':
    #     recipients = set(message_data['recipients']) & set(online_users)

    #     for recipient in recipients:
    #         # print(recipient)
    #         for message in Message.objects.filter(deleted=False, id__in=message_data['message_id']):
    #             MessagePreview.objects.filter(deleted=False, message=message, recipient=recipient).update(status=3, seen_at=timezone.now())

    #             message_preview_count = MessagePreview.objects.filter(deleted=False, message=message, status=3).count()
    #             messages_count = message.message_preview.filter(deleted=False).count()

    #             if message_preview_count == messages_count:
    #                 message.status = Message.SEEN
    #                 message.save()

    #                 completed = True
    # return completed