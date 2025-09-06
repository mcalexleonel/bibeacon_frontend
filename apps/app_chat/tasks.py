from celery import shared_task
from .models import GroupMessage, ChatGroup
from django.contrib.auth import get_user_model
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
import time  # para simular procesamiento LLM

User = get_user_model()

@shared_task
def ai_insertion(user_id, chat_group_id, message_id):
    """
    Task para procesar un mensaje con un LLM y enviar la respuesta al chat.
    """
    user = User.objects.get(id=user_id)
    chat_group = ChatGroup.objects.get(id=chat_group_id)
    message = GroupMessage.objects.get(id=message_id)

    # Obtener últimos 30 mensajes
    last_messages = chat_group.chat_messages.order_by('-created_at')[:30]
    last_messages_text = "\n".join([f"{m.author.username}: {m.message}" for m in reversed(last_messages)])

    # --- Aquí entra tu LLM ---
    # Simulación de procesamiento
    time.sleep(5)  # simula que el LLM "piensa"
    llm_response = f"LLM response to: {message.message[:50]}"  # ejemplo

    # Crear un mensaje del LLM en la DB
    ai_user = 'Claire'
    llm_message = GroupMessage.objects.create(
        author=ai_user,  # o puedes crear un usuario "AI" separado
        group=chat_group,
        message=llm_response
    )

    # --- Enviar al canal para actualizar front-end ---
    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        f"chat_{chat_group.group_name}",  # nombre del grupo
        {
            "type": "chat.message",
            "message_id": llm_message.id,
            "author": llm_message.author.username,
            "content": llm_message.message,
            "created_at": str(llm_message.created_at)
        }
    )

    return llm_message.id