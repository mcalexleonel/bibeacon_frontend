from django.urls import path

from .views import *

app_name = "chat"

# urlpatterns = [

    # # CRUD
    # path('CRUD/profile-list', views.ProfileList, name='profile-list'),
    # path('CRUD/profile-create/<int:step>', views.ProfileCreate, name='profile-create'),
    # path('CRUD/profile-store/<int:step>', views.ProfileStore, name='profile-store'),
    # path('CRUD/profile-review/<int:id>', views.ProfileReview, name='profile-review'),
    # path('CRUD/profile-update/<int:id>', views.ProfileUpdate, name='profile-update'),
    # path('CRUD/profile-delete/<int:id>', views.ProfileDelete, name='profile-delete'),
    
    # Displays
    # path('apps/chat-room', views.ChatRoom, name='chat-room'),

urlpatterns = [

    path('apps/chat-room', chat_view, name='chat-home'),
    path('apps/chat-room/<str:chatroom_name>/', chat_view, name='chat-room'),

    path("apps/chat-room/load-tab/<str:chat_type>/", load_tab, name="load_tab"),
    path('apps/chat-room/room/<str:chatroom_name>/', load_conversation, name="load_conversation"),

    # path("apps/chat-room/remove-msg/<str:msg_id>/", remove_message, name="remove_message"),

    # path("apps/chat-room/conversations/<str:chat_type>/", conversations_list, name="conversations"),
    # path('apps/chat-room/create/<str:chat_type>', create_groupchat, name="new-groupchat"),

    
    # #  path("messages/<int:group_id>/", views.conversation_messages, name="messages"),

    
    # path('apps/chat-room/room/<chatroom_name>', chat_view, name="chatroom"),
    # path('apps/chat-room/<username>', get_or_create_chatroom, name="start-chat"),
    # # path('apps/chat-room/new_groupchat/', create_groupchat, name="new-groupchat"),
    # path('apps/chat-room/edit/<chatroom_name>', chatroom_edit_view, name="edit-chatroom"),
    # path('apps/chat-room/delete/<chatroom_name>', chatroom_delete_view, name="chatroom-delete"),
    # path('apps/chat-room/leave/<chatroom_name>', chatroom_leave_view, name="chatroom-leave"),
    # path('apps/chat-room/fileupload/<chatroom_name>', chat_file_upload, name="chat-file-upload"),



]




