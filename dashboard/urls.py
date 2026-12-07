from django.contrib.auth import views as auth_views
from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard_home, name="dashboard_home"),
    path("conversations/", views.conversations_list, name="conversations_list"),
    path(
        "conversations/<uuid:session_id>/",
        views.conversation_detail,
        name="conversation_detail",
    ),
    path("customers/", views.customers_list, name="customers_list"),
    path("customers/<int:customer_id>/", views.customer_detail, name="customer_detail"),
    path("analytics/", views.analytics_dashboard, name="analytics_dashboard"),
    path("analytics/export/", views.export_analytics_csv, name="export_analytics_csv"),
    path(
        "login/",
        auth_views.LoginView.as_view(template_name="dashboard/login.html"),
        name="login",
    ),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
]
