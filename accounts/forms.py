from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth import get_user_model
from .models import User

User = get_user_model()

PERM_FIELDS = ['can_view', 'can_add', 'can_edit', 'can_delete', 'can_manage_users']


class AdminUserCreateForm(UserCreationForm):
    can_view = forms.BooleanField(required=False, initial=True, label="Ko'ra oladi")
    can_add = forms.BooleanField(required=False, label="Qo'sha oladi")
    can_edit = forms.BooleanField(required=False, label="Tahrirlay oladi")
    can_delete = forms.BooleanField(required=False, label="O'chira oladi")
    can_manage_users = forms.BooleanField(required=False, label="Boshqa admin qo'sha oladi")

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'phone',
                   'password1', 'password2'] + PERM_FIELDS

    def save(self, commit=True, created_by=None):
        user = super().save(commit=False)
        # MUHIM: bu yerdan hech qachon superuser chiqmaydi
        user.is_superuser = False
        user.is_staff = True
        user.admin_type = 'custom'
        user.role = 'admin'
        for f in PERM_FIELDS:
            setattr(user, f, self.cleaned_data.get(f, False))
        if created_by:
            user.created_by = created_by
        if commit:
            user.save()
        return user


class AdminUserEditForm(forms.ModelForm):
    can_view = forms.BooleanField(required=False, label="Ko'ra oladi")
    can_add = forms.BooleanField(required=False, label="Qo'sha oladi")
    can_edit = forms.BooleanField(required=False, label="Tahrirlay oladi")
    can_delete = forms.BooleanField(required=False, label="O'chira oladi")
    can_manage_users = forms.BooleanField(required=False, label="Boshqa admin qo'sha oladi")

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'phone', 'is_active'] + PERM_FIELDS

class LoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Foydalanuvchi nomi'
        })
        self.fields['password'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Parol'
        })
        self.fields['username'].label = "Foydalanuvchi nomi"
        self.fields['password'].label = "Parol"


class ProfileEditForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
        }
        labels = {
            'username': 'Foydalanuvchi nomi',
            'email': 'Email manzil',
            'first_name': 'Ism',
            'last_name': 'Familiya',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget.attrs.update({'class': 'form-control'})