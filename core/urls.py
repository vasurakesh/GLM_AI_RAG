# core/urls.py
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path
from django.views.generic import RedirectView
from dashboard import views as dashboard_views
from documents import views as documents_views
from chat import views as chat_views
from api import views as api_views


urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Root redirect
    path('', RedirectView.as_view(url='/dashboard/', permanent=False)),
    
    # Authentication URLs
    path('login/', auth_views.LoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    
    # Application URLs
    path('dashboard/', dashboard_views.DashboardView.as_view(), name='dashboard'),

    path('upload/', documents_views.DocumentUploadView.as_view(), name='document_upload'),
    path('chat/', chat_views.ChatListView.as_view(), name='chat_list'),
    path('chat/new/', chat_views.CreateConversationView.as_view(), name='create_conversation'),
    path('chat/<uuid:pk>/', chat_views.ChatConversationView.as_view(), name='chat_conversation'),
    path('chat/<uuid:pk>/send/', chat_views.SendMessageView.as_view(), name='send_message'),

    path('api/health/', api_views.health_check, name='health_check'),


]