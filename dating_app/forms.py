from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm, PasswordResetForm, SetPasswordForm
from .models import CustomUser, UserPhoto, Interest, UserInterest
from django_countries.fields import CountryField
from django_countries.widgets import CountrySelectWidget
from .models import PhotoComment


class CustomUserCreationForm(UserCreationForm):
    birth_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    country = CountryField().formfield(widget=CountrySelectWidget())

    
    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'first_name', 'last_name', 'gender', 'birth_date', 
                  'country', 'city', 'bio', 'looking_for', 'profile_pic', 'password1', 'password2')
        widgets = {
            'country': CountrySelectWidget()  # Add this line
        }

class CustomUserChangeForm(UserChangeForm):
    birth_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    
    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'first_name', 'last_name', 'gender', 'birth_date', 
                  'country', 'city', 'bio', 'looking_for', 'profile_pic')
        widgets = {
            'country': CountrySelectWidget()  # Add this line
        }

class PhotoUploadForm(forms.ModelForm):
    class Meta:
        model = UserPhoto
        fields = ['photo']

class InterestForm(forms.ModelForm):
    interests = forms.ModelMultipleChoiceField(
        queryset=Interest.objects.all(),
        widget=forms.CheckboxSelectMultiple,
        required=False
    )
    
    class Meta:
        model = UserInterest
        fields = ['interests']
    
    def __init__(self, *args, **kwargs):
        # Remove 'user' from kwargs before calling parent's __init__
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        # Set initial interests for the user
        if self.user:
            self.fields['interests'].initial = [
                ui.interest for ui in UserInterest.objects.filter(user=self.user)
            ]
            
class CustomPasswordResetForm(PasswordResetForm):
    email = forms.EmailField(
        label="Email",
        max_length=254,
        widget=forms.EmailInput(attrs={'autocomplete': 'email', 'class': 'form-control'})
    )

class CustomSetPasswordForm(SetPasswordForm):
    new_password1 = forms.CharField(
        label="New password",
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password', 'class': 'form-control'}),
        strip=False,
    )
    new_password2 = forms.CharField(
        label="New password confirmation",
        strip=False,
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password', 'class': 'form-control'}),
    )

class MessageForm(forms.Form):
    content = forms.CharField(widget=forms.Textarea(attrs={
        'class': 'form-control',
        'rows': 3,
        'placeholder': 'Type your message here...'
    }))


# forms.py

class CommentForm(forms.ModelForm):
    class Meta:
        model = PhotoComment
        fields = ['text']
        widgets = {
            'text': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Add a comment...'
            })
        }