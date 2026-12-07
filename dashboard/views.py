from django.shortcuts import render, get_object_or_404
from django.db.models import Count
from django.db.models import Prefetch
from django.contrib.admin.views.decorators import staff_member_required
from chatbot.models import ChatSession, ChatMessage, Customer
import pandas as pd

from django.http import HttpResponse


# Create your views here.

@staff_member_required(login_url='login')

def dashboard_home(request):

    # Calculate dashboard statistics
    total_conversations = ChatSession.objects.count()

    total_messages = ChatMessage.objects.count()

    total_queries = ChatMessage.objects.filter(
        sender='user'
    ).count()

    total_ai_responses = ChatMessage.objects.filter(
        sender='bot'
    ).count()

    # Retrieve the five most recent conversations
    recent_sessions = ChatSession.objects.prefetch_related(
        Prefetch(
            'messages',
            queryset=ChatMessage.objects.order_by('-created_at'),
            to_attr='ordered_messages'
        )
    ).order_by('-created_at')[:5]

    recent_conversations = []

    for session in recent_sessions:

        messages = session.ordered_messages

        latest_message = messages[0] if messages else None

        recent_conversations.append({
            'session_id': session.session_id,
            'created_at': session.created_at,
            'latest_message': latest_message,
            'message_count': len(messages),
        })

    context = {
        'total_conversations': total_conversations,
        'total_messages': total_messages,
        'total_queries': total_queries,
        'total_ai_responses': total_ai_responses,
        'recent_conversations': recent_conversations,
    }

    return render(
        request,
        'dashboard/dashboard.html',
        context
    )

@staff_member_required(login_url='login')
def conversations_list(request):

    conversations = ChatSession.objects.annotate(
        message_count=Count('messages')
    ).prefetch_related(
        Prefetch(
            'messages',
            queryset=ChatMessage.objects.order_by('-created_at'),
            to_attr='recent_messages'
        )
    ).order_by('-created_at')

    return render(
        request,
        'dashboard/conversations.html',
        {'conversations': conversations}
    )

@staff_member_required(login_url='login')
def conversation_detail(request, session_id):

    conversation = get_object_or_404(
        ChatSession,
        session_id=session_id
    )

    messages = conversation.messages.order_by('created_at')

    return render(
        request,
        'dashboard/conversation_detail.html',
        {
            'conversation': conversation,
            'messages': messages
        }
    )

@staff_member_required(login_url='login')
def customers_list(request):
    customers = Customer.objects.annotate(
        total_conversations=Count('chat_sessions')
    ).order_by('-created_at')

    return render(
        request,
        'dashboard/customers.html',
        {'customers': customers}
    )

@staff_member_required(login_url='login')
def customer_detail(request, customer_id):
    customer = get_object_or_404(
        Customer,
        id=customer_id
    )

    conversations = customer.chat_sessions.annotate(
        message_count=Count('messages')
    ).order_by('-created_at')

    total_conversations = conversations.count()

    total_messages = ChatMessage.objects.filter(
        session__customer=customer
    ).count()

    context = {
        'customer': customer,
        'conversations': conversations,
        'total_conversations': total_conversations,
        'total_messages': total_messages,
    }

    return render(
        request,
        'dashboard/customer_detail.html',
        context
    )

@staff_member_required(login_url='login')
def analytics_dashboard(request):
    # Fetch conversation and customer data
    total_conversations = ChatSession.objects.count()
    total_customers = Customer.objects.count()

    # Fetch messages from MySQL
    messages_data = list(
        ChatMessage.objects.values('sender', 'created_at')
    )

    # Convert database records into a Pandas DataFrame
    df = pd.DataFrame(messages_data)

    # Calculate message statistics
    if not df.empty:
        message_counts = df['sender'].value_counts()

        total_queries = int(message_counts.get('user', 0))
        total_ai_responses = int(message_counts.get('bot', 0))

    else:
        total_queries = 0
        total_ai_responses = 0


    # Daily conversation analysis

    conversation_data = list(
     ChatSession.objects.values('created_at')
    )
    conversation_df = pd.DataFrame(conversation_data)

    daily_labels = []
    daily_counts = []

    if not conversation_df.empty:

        conversation_df['created_at'] = pd.to_datetime(
           conversation_df['created_at']
        )

        conversation_df['date'] = (
         conversation_df['created_at'].dt.date
        )

        daily_summary = (
         conversation_df.groupby('date')
         .size()
         .reset_index(name='total')
         .sort_values('date')
        )

        daily_labels = [
         str(date) for date in daily_summary['date']
        ]

        daily_counts = [
         int(count) for count in daily_summary['total']
        ]

    # Frequently Asked Questions Analysis

    user_messages = ChatMessage.objects.filter(
     sender='user'
    ).values_list('message', flat=True)

    faq_df = pd.DataFrame(user_messages, columns=['message'])

    faq_labels = []
    faq_counts = []

    if not faq_df.empty:

     faq_df['message'] = (
        faq_df['message']
        .str.strip()
        .str.lower()
     )

     faq_summary = (
        faq_df.groupby('message')
        .size()
        .reset_index(name='total')
        .sort_values('total', ascending=False)
        .head(10)
     )

     faq_labels = faq_summary['message'].tolist()
     faq_counts = [
        int(count) for count in faq_summary['total']
     ]

    
    # Customer Activity Analysis

    customer_data = list(
     Customer.objects.annotate(
        total_conversations=Count('chat_sessions')
     ).filter(
        total_conversations__gt=0
     ).values(
        'name',
        'total_conversations'
     ).order_by(
        '-total_conversations'
     )[:10]
    )

    customer_df = pd.DataFrame(customer_data)

    customer_labels = []
    customer_counts = []

    if not customer_df.empty:

     customer_labels = customer_df['name'].tolist()

     customer_counts = [
        int(count)
        for count in customer_df['total_conversations']
     ]



    
    context= {
        'total_conversations': total_conversations,
        'total_customers': total_customers,
        'total_queries': total_queries,
        'total_ai_responses': total_ai_responses,
        'daily_labels': daily_labels,
        'daily_counts': daily_counts,
        'faq_labels': faq_labels,
        'faq_counts': faq_counts,
        'customer_labels': customer_labels,
        'customer_counts': customer_counts,
    }
    return render(
        request,
        'dashboard/analytics.html',
        context 
    )


@staff_member_required(login_url='login')
def export_analytics_csv(request):

    # Daily conversation report
    conversation_data = list(
        ChatSession.objects.values('created_at')
    )

    conversation_df = pd.DataFrame(conversation_data)

    if not conversation_df.empty:
        conversation_df['created_at'] = pd.to_datetime(
            conversation_df['created_at']
        )

        conversation_df['date'] = (
            conversation_df['created_at'].dt.date
        )

        daily_report = (
            conversation_df.groupby('date')
            .size()
            .reset_index(name='total_conversations')
        )
    else:
        daily_report = pd.DataFrame(
            columns=['date', 'total_conversations']
        )

    # FAQ report
    user_messages = ChatMessage.objects.filter(
        sender='user'
    ).values_list('message', flat=True)

    faq_df = pd.DataFrame(user_messages, columns=['message'])

    if not faq_df.empty:
        faq_df['message'] = (
            faq_df['message'].str.strip().str.lower()
        )

        faq_report = (
            faq_df.groupby('message')
            .size()
            .reset_index(name='total_queries')
            .sort_values('total_queries', ascending=False)
        )
    else:
        faq_report = pd.DataFrame(
            columns=['message', 'total_queries']
        )

    # Customer report
    customer_report = pd.DataFrame(
        Customer.objects.annotate(
            total_conversations=Count('chat_sessions')
        ).values(
            'name',
            'email',
            'total_conversations'
        )
    )

    # Create CSV response
    response = HttpResponse(
        content_type='text/csv'
    )

    response['Content-Disposition'] = (
        'attachment; filename="customer_support_analytics.csv"'
    )

    response.write("DAILY CONVERSATION REPORT\n")
    daily_report.to_csv(response, index=False)

    response.write("\nFAQ ANALYSIS REPORT\n")
    faq_report.to_csv(response, index=False)

    response.write("\nCUSTOMER ACTIVITY REPORT\n")
    customer_report.to_csv(response, index=False)

    return response
