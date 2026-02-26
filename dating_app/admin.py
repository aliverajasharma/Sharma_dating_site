from django.contrib import admin

# Register your models here.
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, UserPhoto, Interest, UserInterest, Match, Message

class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'gender', 'age', 'country', 'city')
    list_filter = ('gender', 'country', 'looking_for')
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal info', {'fields': ('first_name', 'last_name', 'email', 'gender', 'birth_date', 'profile_pic')}),
        ('Location', {'fields': ('country', 'city')}),
        ('Preferences', {'fields': ('looking_for', 'bio')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'password1', 'password2', 'first_name', 'last_name', 'gender', 'birth_date'),
        }),
    )

class UserPhotoAdmin(admin.ModelAdmin):
    list_display = ('user', 'uploaded_at')
    list_filter = ('user',)
    readonly_fields = ('uploaded_at',)

class InterestAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)

class UserInterestAdmin(admin.ModelAdmin):
    list_display = ('user', 'interest')
    list_filter = ('interest', 'user')
    search_fields = ('user__username', 'interest__name')

class MatchAdmin(admin.ModelAdmin):
    list_display = ('user1', 'user2', 'matched_at', 'is_active')
    list_filter = ('is_active', 'matched_at')
    search_fields = ('user1__username', 'user2__username')

class MessageAdmin(admin.ModelAdmin):
    list_display = ('sender', 'match', 'sent_at', 'is_read')
    list_filter = ('is_read', 'sent_at')
    search_fields = ('sender__username', 'content')

admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(UserPhoto, UserPhotoAdmin)
admin.site.register(Interest, InterestAdmin)
admin.site.register(UserInterest, UserInterestAdmin)
admin.site.register(Match, MatchAdmin)
admin.site.register(Message, MessageAdmin)