from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, PromoCode


class CustomUserAdmin(UserAdmin):
    """User admin paneli"""
    list_display = (
        'username', 'full_name', 'email', 'phone', 
        'role', 'admin_type', 'is_active', 'created_by'
    )
    list_filter = (
        'role', 'admin_type', 'is_active', 'is_staff', 'is_superuser',
        'can_view', 'can_add', 'can_edit', 'can_delete', 'can_manage_users'
    )
    search_fields = ('username', 'first_name', 'last_name', 'email', 'phone')
    ordering = ('-date_joined',)
    
    fieldsets = (
        ('👤 Foydalanuvchi ma\'lumotlari', {
            'fields': ('username', 'password', 'first_name', 'last_name', 'email', 'phone', 'avatar', 'address')
        }),
        ('🎭 Rol va huquqlar', {
            'fields': ('role', 'admin_type', 'is_active', 'is_staff', 'is_superuser')
        }),
        ('🔐 Admin huquqlari (custom)', {
            'fields': ('can_view', 'can_add', 'can_edit', 'can_delete', 'can_manage_users'),
            'classes': ('collapse',)
        }),
        ('🔗 Bog\'lanishlar', {
            'fields': ('bogbon', 'boshliq', 'created_by'),
            'classes': ('collapse',)
        }),
        ('📅 Vaqt', {
            'fields': ('last_login', 'date_joined', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    add_fieldsets = (
        ('👤 Yangi foydalanuvchi', {
            'fields': ('username', 'password1', 'password2', 'first_name', 'last_name', 'email', 'phone')
        }),
        ('🎭 Rol va huquqlar', {
            'fields': ('role', 'admin_type', 'is_active', 'is_staff', 'is_superuser')
        }),
        ('🔐 Admin huquqlari (custom)', {
            'fields': ('can_view', 'can_add', 'can_edit', 'can_delete', 'can_manage_users')
        }),
    )


@admin.register(PromoCode)
class PromoCodeAdmin(admin.ModelAdmin):
    list_display = ('code_type', 'code', 'is_active', 'created_at')
    list_filter = ('code_type', 'is_active')
    search_fields = ('code',)
    ordering = ('code_type',)
    
    def has_add_permission(self, request):
        # Faqat 2 ta kod bo'lishi uchun
        if PromoCode.objects.count() >= 2:
            return False
        return super().has_add_permission(request)
    
    def has_delete_permission(self, request, obj=None):
        # Kodlarni o'chirishga ruxsat bermaslik
        return False


admin.site.register(User, CustomUserAdmin)