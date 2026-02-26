from django.shortcuts import render

# Create your views here.
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from .models import CustomUser, UserPhoto, Match, Message, Interest, UserInterest
from .forms import (CustomUserCreationForm, CustomUserChangeForm, PhotoUploadForm, 
                    InterestForm, CustomPasswordResetForm, CustomSetPasswordForm, MessageForm)
from django.contrib.auth.forms import PasswordChangeForm
from django.http import JsonResponse
import json
from datetime import date
from django.utils.timezone import now
from django.contrib.auth.views import PasswordResetConfirmView  # Add this import
from .forms import CommentForm
from .models import PhotoComment



def home(request):
    return render(request, 'dating_app/home.html')

def about(request):
    return render(request, 'dating_app/about.html')

def contact(request):
    return render(request, 'dating_app/contact.html')

def features(request):
    return render(request, 'dating_app/features.html')

def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful!')
            return redirect('edit_interests')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = CustomUserCreationForm()
    return render(request, 'dating_app/register.html', {'form': form})

@login_required
def edit_profile(request):
    if request.method == 'POST':
        form = CustomUserChangeForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile', username=request.user.username)
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = CustomUserChangeForm(instance=request.user)
    return render(request, 'dating_app/edit_profile.html', {'form': form})

@login_required
def profile(request, username):
    user = get_object_or_404(CustomUser, username=username)
    photos = user.photos.all()
    interests = user.interests.all()
    is_own_profile = request.user == user
    comment_form = CommentForm()  # Add this line
    
    context = {
        'profile_user': user,
        'photos': photos,
        'interests': interests,
        'is_own_profile': is_own_profile,
        'comment_form': comment_form,  # Add this line
    }
    return render(request, 'dating_app/profile.html', context)

@login_required
def upload_photo(request):
    if request.method == 'POST':
        form = PhotoUploadForm(request.POST, request.FILES)
        if form.is_valid():
            photo = form.save(commit=False)
            photo.user = request.user
            photo.save()
            messages.success(request, 'Photo uploaded successfully!')
            return redirect('profile', username=request.user.username)
    else:
        form = PhotoUploadForm()
    return render(request, 'dating_app/upload_photo.html', {'form': form})

@login_required
def like_photo(request, photo_id):
    photo = get_object_or_404(UserPhoto, id=photo_id)
    if request.user in photo.likes.all():
        photo.likes.remove(request.user)
        liked = False
    else:
        photo.likes.add(request.user)
        liked = True
    
    return JsonResponse({
        'liked': liked,
        'total_likes': photo.total_likes()
    })

@login_required
def add_comment(request, photo_id):
    photo = get_object_or_404(UserPhoto, id=photo_id)
    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.photo = photo
            comment.user = request.user
            comment.save()
            return redirect('profile', username=photo.user.username)
    return redirect('profile', username=photo.user.username)

@login_required
def edit_interests(request):
    if request.method == 'POST':
        form = InterestForm(request.POST, user=request.user)
        if form.is_valid():
            # Clear existing interests
            UserInterest.objects.filter(user=request.user).delete()
            # Add new interests
            for interest in form.cleaned_data['interests']:
                UserInterest.objects.create(user=request.user, interest=interest)
            messages.success(request, 'Interests updated successfully!')
            return redirect('profile', username=request.user.username)
    else:
        form = InterestForm(user=request.user)
    return render(request, 'dating_app/edit_interests.html', {'form': form})


@login_required
def browse(request):
    # Get current user's preferences
    current_user = request.user
    looking_for = current_user.looking_for
    
    # Filter users based on gender preference and exclude current user
    users = CustomUser.objects.exclude(id=current_user.id).filter(gender=looking_for)
    
    # Additional filters can be added here (age, location, etc.)
    
    paginator = Paginator(users, 10)  # Show 10 users per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'dating_app/browse.html', {'page_obj': page_obj})

@login_required
def like_user(request, username):
    liked_user = get_object_or_404(CustomUser, username=username)
    current_user = request.user
    
    # Check if the other user has already liked the current user
    existing_match = Match.objects.filter(
        Q(user1=liked_user, user2=current_user) | Q(user1=current_user, user2=liked_user)
    ).first()
    
    if existing_match:
        if existing_match.user1 == current_user:
            # Current user already liked this user
            messages.info(request, f'You already liked {liked_user.username}')
        else:
            # It's a match!
            existing_match.is_active = True
            existing_match.save()
            messages.success(request, f'It\'s a match! You and {liked_user.username} have liked each other.')
    else:
        # Create a new like
        Match.objects.create(user1=current_user, user2=liked_user, is_active=False)
        messages.success(request, f'You liked {liked_user.username}!')
    
    return redirect('browse')

@login_required
def matches(request):
    # Get active matches where both users have liked each other
    matches = Match.objects.filter(
        Q(user1=request.user) | Q(user2=request.user),
        is_active=True
    ).order_by('-matched_at')
    
    # Prepare match data for template
    match_data = []
    for match in matches:
        if match.user1 == request.user:
            other_user = match.user2
        else:
            other_user = match.user1
        
        # Get the last message if any
        last_message = match.messages.last()
        
        match_data.append({
            'match': match,
            'other_user': other_user,
            'last_message': last_message,
            'unread_count': match.messages.filter(is_read=False).exclude(sender=request.user).count()
        })
    
    return render(request, 'dating_app/matches.html', {'matches': match_data})

@login_required
def chat(request, match_id):
    match = get_object_or_404(Match, id=match_id, is_active=True)
    
    if request.user not in [match.user1, match.user2]:
        return redirect('matches')
    
    if match.user1 == request.user:
        other_user = match.user2
    else:
        other_user = match.user1
    
    # Mark messages as read
    Message.objects.filter(match=match, is_read=False).exclude(sender=request.user).update(is_read=True)
    
    messages_list = match.messages.all().order_by('sent_at')
    
    if request.method == 'POST':
        form = MessageForm(request.POST)
        if form.is_valid():
            message = Message.objects.create(
                match=match,
                sender=request.user,
                content=form.cleaned_data['content']
            )
            return redirect('chat', match_id=match_id)
    else:
        form = MessageForm()
    
    return render(request, 'dating_app/chat.html', {
        'match': match,
        'other_user': other_user,
        'messages': messages_list,
        'form': form
    })

@login_required
def change_password(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # Important!
            messages.success(request, 'Your password was successfully updated!')
            return redirect('profile', username=request.user.username)
        else:
            messages.error(request, 'Please correct the error below.')
    else:
        form = PasswordChangeForm(request.user)
    return render(request, 'dating_app/change_password.html', {'form': form})

def custom_password_reset(request):
    if request.method == 'POST':
        form = CustomPasswordResetForm(request.POST)
        if form.is_valid():
            form.save(
                request=request,
                email_template_name='registration/password_reset_email.html',
                subject_template_name='registration/password_reset_subject.txt'
            )
            messages.success(request, 'Password reset email has been sent.')
            return redirect('home')
    else:
        form = CustomPasswordResetForm()
    return render(request, 'dating_app/password_reset.html', {'form': form})

def custom_password_reset_confirm(request, uidb64, token):
    return PasswordResetConfirmView.as_view(
        template_name='dating_app/password_reset_confirm.html',
        form_class=CustomSetPasswordForm
    )(request, uidb64=uidb64, token=token)


def custom_logout(request):
    logout(request)
    return redirect('home')

