from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model
from django.core.validators import RegexValidator

User = get_user_model()

class SimpleSignUpForm(UserCreationForm):
    username = forms.CharField(
        max_length=150,
        required=True,
        help_text="Letters, numbers, and underscores only.",
        validators=[
            RegexValidator(
                regex=r'^[a-zA-Z0-9_]+$',
                message="Username can only contain letters, numbers, and underscores.",
                code='invalid_username'
            )
        ]
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username",)
