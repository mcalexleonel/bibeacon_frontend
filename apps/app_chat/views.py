from django.shortcuts import render, get_object_or_404, redirect 
from django.utils.translation import gettext as _
from django.contrib.auth.decorators import login_required
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from django.http import HttpResponse
from django.contrib import messages
from django.http import Http404
from django.conf import settings
from django.db.models import Max, Count, Q, Subquery, OuterRef
from django.http import HttpResponseRedirect
from django.urls import reverse

from .models import *
from .forms import *

from .tasks import ai_insertion



def conversations_panel(request, chat_type):
    """
    Vista para mostrar la lista de conversaciones (grupos + chats privados)
    con:
    - Último mensaje (texto o archivo)
    - Hora del último mensaje
    - Número de mensajes no leídos
    - Estado online/offline
    """

    # Filtramos los grupos según el tipo de chat
    if chat_type == "private":
        chat_groups = ChatGroup.objects.filter(chat_type="private_chat", members=request.user)
    elif chat_type == "group":
        chat_groups = ChatGroup.objects.filter(chat_type="group_chat", members=request.user)
    else:  # "all"
        chat_groups = ChatGroup.objects.filter(chat_type="all_chat", members=request.user)

    # Subquery para obtener el texto o archivo del último mensaje
    last_message_subquery = GroupMessage.objects.filter(
        group=OuterRef("pk")
    ).order_by("-created").values("body")[:1]  # Solo el contenido

    # Subquery para obtener el autor del último mensaje
    last_author_subquery = GroupMessage.objects.filter(
        group=OuterRef("pk")
    ).order_by("-created").values("author__username")[:1]

    # Anotamos datos extra
    chat_groups = chat_groups.annotate(
        last_message_time=Max("chat_messages__created"),
        last_message=Subquery(last_message_subquery),
        last_author=Subquery(last_author_subquery),
        total_messages=Count("chat_messages"),
        unread_messages=Count(
            "chat_messages",
            filter=Q(chat_messages__created__gt=request.user.last_login)
        )
    ).order_by("-last_message_time")

    return chat_groups


@login_required
def chat_view(request,chatroom_name='demo-chat-001'):

    chat_type = 'private'
    chat_groups = conversations_panel(request, chat_type)

    chat_group = get_object_or_404(ChatGroup, group_name=chatroom_name)
    chat_messages = chat_group.chat_messages.all()[:30]
    form = ChatmessageCreateForm()
    
    other_user = None
    if chat_group.is_private:
        if request.user not in chat_group.members.all():
            raise Http404()
        for member in chat_group.members.all():
            if member != request.user:
                other_user = member
                break
            
    if chat_group.groupchat_name:
        if request.user not in chat_group.members.all():
            if request.user.emailaddress_set.filter(verified=True).exists():
                chat_group.members.add(request.user)
            else:
                messages.warning(request, 'You need to verify your email to join the chat!')
                return redirect(settings.LOGIN_REDIRECT_URL)

    # if request.htmx:
    #     form = ChatmessageCreateForm(request.POST)
    #     if form.is_valid:
    #         print('ingresar a ')
    #         message = form.save(commit=False)
    #         message.author = request.user
    #         message.group = chat_group
    #         message.save()
  
    #         # Llamada a Celery en background
    #         ai_insertion.delay(request.user.id, chat_group.id, message)

    #         context = {
    #             'message' : message,
    #             'user' : request.user
    #         }
    #         return render(request, 'apps/app_chat/partials/chat_message_p.html', context)

    

    context = {
        "chat_type": chat_type,
        "chat_groups": chat_groups,

        'messages' : chat_messages, 
        'form' : form,

        'user' : request.user,
        'chatroom_name' : chatroom_name,
    }

    return render(request, 'apps/app_chat/chat.html', context)

@login_required
def load_tab(request, chat_type='private'):

    chat_groups = conversations_panel(request, chat_type)

    context = {
        "chat_type": chat_type,
        "chat_groups": chat_groups,
    }

    return render(request, "apps/app_chat/partials/_conversation_list.html", context)

@login_required
def load_conversation(request, chatroom_name='demo-chat-001'):

    # if request.method == "GET" and request.META.get("HTTP_REFERER") is None:
    #     return redirect(reverse("chat-room", kwargs={"chatroom_name": chatroom_name}))

    if request.method == "GET" and request.META.get("HTTP_REFERER") is None:
        return redirect(f"/en/chat/apps/chat-room/{chatroom_name}/")
   
    chat_group = get_object_or_404(ChatGroup, group_name=chatroom_name)
    chat_messages = chat_group.chat_messages.exclude(body__isnull=True).exclude(body__exact='')[:30]
    form = ChatmessageCreateForm()
    

    # Depuración: imprime cantidad y contenido de mensajes
    print(f"[DEBUG] Cargando {chat_messages.count()} mensajes para chatroom '{chatroom_name}'")
    for msg in chat_messages:
        print(f" - [{msg.author}] {msg.body}")

        
    return render(request, "apps/app_chat/partials/_conversation_messages.html", {
        "messages": chat_messages,
        'chatroom_name' : chatroom_name,
        'form' : form
    })





# @login_required
# def remove_message(request, msg_id):
#     """
#     Permite a un usuario eliminar su propio mensaje en un chat grupal.
#     """
#     # Obtenemos el mensaje o lanzamos 404 si no existe
#     message = get_object_or_404(GroupMessage, id=msg_id)

#     # Verificamos si el usuario es el autor del mensaje
#     if message.author != request.user:
#         return HttpResponse("No tienes permiso para eliminar este mensaje.", status=403)

#     chatroom_name = message.group.group_name

#     # Eliminamos el mensaje
#     message.delete()

#     # Opcional: imprimir para depuración
#     print(f"[DEBUG] Usuario {request.user} eliminó mensaje {msg_id} en chatroom '{chatroom_name}'")

#     # Si se llama via HTMX, devolvemos solo el HTML actualizado del chat
#     if request.htmx:
#         chat_group = message.group
#         chat_messages = chat_group.chat_messages.exclude(body__isnull=True).exclude(body__exact='')[:30]
#         form = ChatmessageCreateForm()
#         return render(request, "apps/app_chat/partials/_conversation_messages.html", {
#             "messages": chat_messages,
#             'chatroom_name': chatroom_name,
#             'form': form
#         })

#     # Para llamadas normales, redirigimos a la vista del chat
#     return render(request, "apps/app_chat/partials/_conversation_messages.html", {
#         "messages": chat_messages,
#         'chatroom_name' : chatroom_name,
#         'form' : form
#     })


@login_required
def conversations_list(request, chat_type):
    """
    Vista para mostrar la lista de conversaciones (grupos + chats privados)
    con la información de:
    - Último mensaje
    - Hora del último mensaje
    - Número de mensajes no leídos
    - Estado online/offline
    """

    chat_groups = conversations_panel(chat_type)

    context = {
        "chat_type": chat_type,
        "chat_groups": chat_groups,
    }

    return render(request, "apps/app_chat/partials/conversations_list.html", context)

@login_required
def create_chat(request, chat_type):
    if request.method == "POST":
        chat_type = request.POST.get("chat_type", "group")  # Por defecto "group"
        group_name = request.POST.get("group_name", None)

        # Crear el nuevo chat
        new_chat = ChatGroup.objects.create(
            groupchat_name=group_name if group_name else None,
            chat_type=chat_type,
            admin=request.user
        )

        # Agregar al usuario como miembro automáticamente
        new_chat.members.add(request.user)
        new_chat.users_online.add(request.user)
        new_chat.save()

        messages.success(request, "Nuevo chat creado exitosamente ✅")

        # Redirigir al usuario a la sala de chat
        return redirect("chatroom", group_name=new_chat.group_name)

    return redirect("conversations_list")


@login_required
def get_or_create_chatroom(request, username):
    if request.user.username == username:
        return redirect(settings.LOGIN_REDIRECT_URL)
    
    other_user = User.objects.get(username = username)
    my_chatrooms = request.user.chat_groups.filter(is_private=True)
    
    
    if my_chatrooms.exists():
        for chatroom in my_chatrooms:
            if other_user in chatroom.members.all():
                chatroom = chatroom
                break
            else:
                chatroom = ChatGroup.objects.create(is_private = True)
                chatroom.members.add(other_user, request.user)
    else:
        chatroom = ChatGroup.objects.create(is_private = True)
        chatroom.members.add(other_user, request.user)
        
    return redirect('chatroom', chatroom.group_name)


@login_required
def create_groupchat(request):
    form = NewGroupForm()
    
    if request.method == 'POST':
        form = NewGroupForm(request.POST)
        if form.is_valid():
            new_groupchat = form.save(commit=False)
            new_groupchat.admin = request.user
            new_groupchat.save()
            new_groupchat.members.add(request.user)
            return redirect('chat:chatroom', new_groupchat.group_name)
    
    context = {
        'form': form
    }
    return render(request, 'apps/app_chat/create_groupchat.html', context)


@login_required
def chatroom_edit_view(request, chatroom_name):
    chat_group = get_object_or_404(ChatGroup, group_name=chatroom_name)
    if request.user != chat_group.admin:
        raise Http404()
    
    form = ChatRoomEditForm(instance=chat_group) 
    
    if request.method == 'POST':
        form = ChatRoomEditForm(request.POST, instance=chat_group)
        if form.is_valid():
            form.save()
            
            remove_members = request.POST.getlist('remove_members')
            for member_id in remove_members:
                member = User.objects.get(id=member_id)
                chat_group.members.remove(member)  
                
            return redirect('chatroom', chatroom_name) 
    
    context = {
        'form' : form,
        'chat_group' : chat_group
    }   
    return render(request, 'a_rtchat/chatroom_edit.html', context) 


@login_required
def chatroom_delete_view(request, chatroom_name):
    chat_group = get_object_or_404(ChatGroup, group_name=chatroom_name)
    if request.user != chat_group.admin:
        raise Http404()
    
    if request.method == "POST":
        chat_group.delete()
        messages.success(request, 'Chatroom deleted')
        return redirect(settings.LOGIN_REDIRECT_URL)
    
    return render(request, 'apps/app_chat/chatroom_delete.html', {'chat_group':chat_group})


@login_required
def chatroom_leave_view(request, chatroom_name):
    chat_group = get_object_or_404(ChatGroup, group_name=chatroom_name)
    if request.user not in chat_group.members.all():
        raise Http404()
    
    if request.method == "POST":
        chat_group.members.remove(request.user)
        messages.success(request, 'You left the Chat')
        return redirect(settings.LOGIN_REDIRECT_URL)
    
@login_required  
def chat_file_upload(request, chatroom_name):
    chat_group = get_object_or_404(ChatGroup, group_name=chatroom_name)
    
    if request.htmx and request.FILES:
        file = request.FILES['file']
        message = GroupMessage.objects.create(
            file = file,
            author = request.user, 
            group = chat_group,
        )
        channel_layer = get_channel_layer()
        event = {
            'type': 'message_handler',
            'message_id': message.id,
        }
        async_to_sync(channel_layer.group_send)(
            chatroom_name, event
        )
    return HttpResponse()






