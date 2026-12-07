
import json
import logging

from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.http import JsonResponse
from django.shortcuts import render, get_object_or_404
from django.views.decorators.http import require_POST, require_GET

from .models import Customer, ChatSession, ChatMessage
from .gemini_service import generate_ai_response

logger = logging.getLogger(__name__)


def home(request):
    return render(request, 'chatbot/index.html')


@require_POST
def send_message(request):
    try:
        data = json.loads(request.body)

        user_message = data.get('message', '').strip()
        session_id = data.get('session_id')

        if not user_message:
            return JsonResponse(
                {'error': 'Message cannot be empty'},
                status=400
            )

        # Get an existing conversation
        if session_id:
            try:
                chat_session = ChatSession.objects.get(
                    session_id=session_id
                )
            except (ChatSession.DoesNotExist, ValueError):
                return JsonResponse(
                    {'error': 'Invalid chat session'},
                    status=400
                )

        # Create a new customer-linked conversation
        else:
            customer_name = data.get('customer_name', '').strip()
            customer_email = data.get('customer_email', '').strip()

            if not customer_name or not customer_email:
                return JsonResponse(
                    {'error': 'Customer name and email are required'},
                    status=400
                )

            try:
                validate_email(customer_email)
            except ValidationError:
                return JsonResponse(
                    {'error': 'Please enter a valid email address'},
                    status=400
                )

            customer, created = Customer.objects.get_or_create(
                email=customer_email,
                defaults={'name': customer_name}
            )

            chat_session = ChatSession.objects.create(
                customer=customer
            )

        # Save customer message
        ChatMessage.objects.create(
            session=chat_session,
            sender='user',
            message=user_message
        )

        conversation_history = ChatMessage.objects.filter(
            session=chat_session
        ).order_by('created_at')

        try:
            bot_reply = generate_ai_response(
                user_message,
                conversation_history
            )

        except Exception:
            logger.exception("Gemini API request failed")

            bot_reply = (
                "Sorry, our AI assistant is temporarily unavailable. "
                "Please try again."
            )

        # Save AI response
        ChatMessage.objects.create(
            session=chat_session,
            sender='bot',
            message=bot_reply
        )

        return JsonResponse({
            'session_id': str(chat_session.session_id),
            'reply': bot_reply
        })

    except json.JSONDecodeError:
        return JsonResponse(
            {'error': 'Invalid JSON data'},
            status=400
        )


@require_GET
def get_chat_history(request):
    sessions = ChatSession.objects.all().order_by('-created_at')

    history = []

    for session in sessions:
        first_message = ChatMessage.objects.filter(
            session=session,
            sender='user'
        ).order_by('created_at').first()

        if first_message:
            history.append({
                'session_id': str(session.session_id),
                'title': first_message.message[:40],
                'created_at': session.created_at.strftime(
                    '%d %b %Y, %I:%M %p'
                )
            })

    return JsonResponse({
        'history': history
    })


@require_GET
def load_chat(request, session_id):
    chat_session = get_object_or_404(
        ChatSession,
        session_id=session_id
    )

    messages = ChatMessage.objects.filter(
        session=chat_session
    ).order_by('created_at')

    message_list = []

    for message in messages:
        message_list.append({
            'sender': message.sender,
            'message': message.message
        })

    return JsonResponse({
        'session_id': str(chat_session.session_id),
        'messages': message_list
    })
