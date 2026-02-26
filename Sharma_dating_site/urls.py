"""
URL configuration for Sharma_dating_site project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views
from dating_app import views
from django.contrib.auth.views import LogoutView
from django.contrib.auth.decorators import login_required
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('django.contrib.auth.urls')),
    path('accounts/login/', auth_views.LoginView.as_view(template_name='dating_app/login.html'), 
         name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),

    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('features/', views.features, name='features'),
    
    # Authentication
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='dating_app/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    
    # Profile
    path('profile/<str:username>/', views.profile, name='profile'),
    path('edit-profile/', views.edit_profile, name='edit_profile'),
    path('upload-photo/', views.upload_photo, name='upload_photo'),
    path('edit-interests/', views.edit_interests, name='edit_interests'),
    
    # Browse and matches
    path('browse/', views.browse, name='browse'),
    path('like/<str:username>/', views.like_user, name='like_user'),
    path('matches/', views.matches, name='matches'),
    path('chat/<int:match_id>/', views.chat, name='chat'),
    
    # Password management
    path('change-password/', views.change_password, name='change_password'),
    path('reset-password/', views.custom_password_reset, name='password_reset'),
    path('reset/<uidb64>/<token>/', views.custom_password_reset_confirm, name='password_reset_confirm'),
    path('like-photo/<int:photo_id>/', views.like_photo, name='like_photo'),
    path('add-comment/<int:photo_id>/', views.add_comment, name='add_comment'),

]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
