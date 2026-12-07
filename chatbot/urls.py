from django.urls import path 
from . import views

urlpatterns = [
    path('',views.home, name= 'home'),
    path('send-message/', views.send_message, name='send_message'),
    path('get-chat-history/', views.get_chat_history, name='get_chat_history'),


]