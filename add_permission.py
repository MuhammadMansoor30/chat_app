import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE',
                      'chat_app.settings')

import django
django.setup()

from chat.models import Permission

all_permission = [
    {"name": "Read User", "code_name": "user_read", "description": "User can read other users"},
    {"name": "Update User", "code_name": "user_update", "description": "User can update profile details"},
    {"name": "Read Role", "code_name": "role_read", "description": "User can read all roles"},
    {"name": "Create Role", "code_name": "role_create", "description": "User can create roles"},
    {"name": "Update Role", "code_name": "role_update", "description": "User can udpate roles"},
    {"name": "Delete Role", "code_name": "role_delete", "description": "User can delete roles"},
    {"name": "Read Organization", "code_name": "organization_read", "description": "User can read all organization"},
    {"name": "Create Organization", "code_name": "organization_create", "description": "User can create an organization"},
    {"name": "Update Organization", "code_name": "organization_update", "description": "User can update an organization"},
    {"name": "Delete Organization", "code_name": "organization_delete", "description": "User can delete an organization"},
    {"name": "Read Conversation", "code_name": "conversation_read", "description": "User can view a conversation"},
    {"name": "Create Conversation", "code_name": "conversation_create", "description": "Users can create a conversation"},
    {"name": "Read Message", "code_name": "message_read", "description": "User can view a message"},
    {"name": "Create Message", "code_name": "message_create", "description": "User can send a message"},
    {"name": "Delete Message", "code_name": "message_delete", "description": "User can delete a message"},
    {"name": "Get Issues", "code_name": "get_issues", "description": "User can view issues"},
    {"name": "Create Issue", "code_name": "create_issue", "description": "User can create an issue"},
    {"name": "Update Issue", "code_name": "update_issue", "description": "User can update an issue"},
    {"name": "Delete Issue", "code_name": "delete_issue", "description": "User can delete an issue"},
    {"name": "Get Comments", "code_name": "get_comments", "description": "User can view comments"},
    {"name": "Create Comment", "code_name": "create_comment", "description": "User can create a comment"},
    {"name": "Update Comment", "code_name": "update_comment", "description": "User can update a comment"},
    {"name": "Delete Comment", "code_name": "delete_comment", "description": "User can delete a comment"},
    {"name": "Get Issue Types", "code_name": "get_issue_types", "description": "User can view issue types"},
    {"name": "Create Issue Type", "code_name": "create_issue_type", "description": "User can create an issue type"},
    {"name": "Update Issue Type", "code_name": "update_issue_type", "description": "User can update an issue type"},
    {"name": "Delete Issue Type", "code_name": "delete_issue_type", "description": "User can delete an issue type"},
]

def add_permission():
    for perm_dict in all_permission:
        try:
            Permission.objects.get(code_name=perm_dict['code_name'])
        except Permission.DoesNotExist:
            Permission.objects.create(
                name=perm_dict['name'],
                code_name=perm_dict['code_name'],
                description=perm_dict['description'],
            )


if __name__ == '__main__':
    print("Adding permissions to Chat App...")
    add_permission()

