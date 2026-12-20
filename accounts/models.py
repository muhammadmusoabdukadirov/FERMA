from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone


class User(AbstractUser):
    """Maxsus User modeli - Admin huquqlarini boshqarish uchun"""
    
    # ===== ASOSIY MAYDONLAR =====
    phone = models.CharField(max_length=15, blank=True, null=True, verbose_name="Telefon raqam")
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True, verbose_name="Profil rasmi")
    address = models.TextField(blank=True, null=True, verbose_name="Manzil")
    
    # ===== ROLE =====
    ROLE_CHOICES = (
        ('admin', '👑 Admin'),
        ('boshliq', '⭐ Boshliq'),
        ('bogbon', '🌱 Bog\'bon'),
        ('oddiy', '👁️ Oddiy kuzatuvchi'),
    )
    role = models.CharField(max_length=20, default='oddiy', choices=ROLE_CHOICES, verbose_name="Rol")
    
    # ===== ADMIN HUQUQLARI =====
    can_view = models.BooleanField(default=True, verbose_name="Ko'ra oladimi?")
    can_add = models.BooleanField(default=False, verbose_name="Qo'sha oladimi?")
    can_edit = models.BooleanField(default=False, verbose_name="Tahrirlay oladimi?")
    can_delete = models.BooleanField(default=False, verbose_name="O'chira oladimi?")
    can_manage_users = models.BooleanField(default=False, verbose_name="Foydalanuvchilarni boshqara oladimi?")
    
    # ===== ADMIN TURI =====
    ADMIN_TYPE_CHOICES = (
        ('super', '👑 Super Admin (Hamma huquq)'),
        ('viewer', '👁️ Faqat ko\'ruvchi'),
        ('editor', '✏️ Tahrirlovchi'),
        ('manager', '📊 Menejer'),
        ('custom', '🎛️ Maxsus'),
    )
    admin_type = models.CharField(
        max_length=20,
        choices=ADMIN_TYPE_CHOICES,
        default='viewer',
        verbose_name="Admin turi"
    )
    
    # ===== QO'SHIMCHA =====
    created_by = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_users',
        verbose_name="Kim tomonidan yaratilgan"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Yaratilgan sana"
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Yangilangan sana"
    )
    
    # ===== BOG'BON UCHUN =====
    bogbon = models.OneToOneField(
        'app_ferma.Bogbon',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='user',
        verbose_name="Bog'bon profili"
    )
    
    # ===== BOSHLIQ UCHUN =====
    boshliq = models.OneToOneField(
        'app_ferma.Boshliq',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='user',
        verbose_name="Boshliq profili"
    )
    
    class Meta:
        verbose_name = "Foydalanuvchi"
        verbose_name_plural = "Foydalanuvchilar"
        ordering = ['-date_joined']
    
    def __str__(self):
        return self.username
    
    @property
    def full_name(self):
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.username
    
    @property
    def is_super_admin(self):
        return self.is_superuser or self.admin_type == 'super'
    
    def has_permission(self, action):
        """Foydalanuvchining ma'lum bir amalni bajarish huquqini tekshiradi"""
        if self.is_super_admin:
            return True
        permissions = {
            'view': self.can_view,
            'add': self.can_add,
            'edit': self.can_edit,
            'delete': self.can_delete,
            'manage_users': self.can_manage_users,
        }
        return permissions.get(action, False)
    
    def get_role_display(self):
        roles = {
            'admin': '👑 Admin',
            'boshliq': '⭐ Boshliq',
            'bogbon': '🌱 Bog\'bon',
            'oddiy': '👁️ Kuzatuvchi',
        }
        return roles.get(self.role, '❓ Noma\'lum')
    
    def get_admin_type_display(self):
        types = {
            'super': '👑 Super Admin',
            'viewer': '👁️ Faqat ko\'ruvchi',
            'editor': '✏️ Tahrirlovchi',
            'manager': '📊 Menejer',
            'custom': '🎛️ Maxsus',
        }
        return types.get(self.admin_type, '❓ Noma\'lum')
    
    def save(self, *args, **kwargs):
        # Admin turiga qarab huquqlarni avtomatik o'rnatish
        if self.admin_type == 'super':
            self.is_superuser = True
            self.is_staff = True
            self.can_view = True
            self.can_add = True
            self.can_edit = True
            self.can_delete = True
            self.can_manage_users = True
        elif self.admin_type == 'viewer':
            self.is_superuser = False
            self.is_staff = True
            self.can_view = True
            self.can_add = False
            self.can_edit = False
            self.can_delete = False
            self.can_manage_users = False
        elif self.admin_type == 'editor':
            self.is_superuser = False
            self.is_staff = True
            self.can_view = True
            self.can_add = True
            self.can_edit = True
            self.can_delete = False
            self.can_manage_users = False
        elif self.admin_type == 'manager':
            self.is_superuser = False
            self.is_staff = True
            self.can_view = True
            self.can_add = True
            self.can_edit = True
            self.can_delete = True
            self.can_manage_users = False
        # custom da huquqlar oldindan belgilangan bo'ladi
        
        super().save(*args, **kwargs)

class PromoCode(models.Model):
    """FAQAT 2 TA KOD: Bog'bon va Boshliq uchun"""
    CODE_TYPE_CHOICES = (
        ('bogbon', 'Bog\'bon'),
        ('boshliq', 'Boshliq'),
    )
    code_type = models.CharField(max_length=20, choices=CODE_TYPE_CHOICES, unique=True)
    code = models.CharField(max_length=50, unique=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.get_code_type_display()}: {self.code}"
    
    @classmethod
    def get_code(cls, code_type):
        try:
            return cls.objects.get(code_type=code_type, is_active=True).code
        except:
            return None
    
    @classmethod
    def check_code(cls, code, code_type):
        try:
            promo = cls.objects.get(code_type=code_type, is_active=True)
            return promo.code == code
        except:
            return False
    
    @classmethod
    def update_codes(cls, bogbon_code, boshliq_code):
        cls.objects.all().delete()
        cls.objects.create(code_type='bogbon', code=bogbon_code)
        cls.objects.create(code_type='boshliq', code=boshliq_code)


class Module(models.Model):
    """Saytdagi har bir bo'lim (Bog'bonlar, Omborxona va h.k.)"""
    key = models.CharField(max_length=50, unique=True)   # kod ichida ishlatiladi: 'bogbon'
    name = models.CharField(max_length=100)               # ko'rinadigan nomi: "Bog'bonlar"
    order = models.IntegerField(default=0)                 # qaysi tartibda chiqishi

    class Meta:
        ordering = ['order']

    def __str__(self):
        return self.name


class UserModulePermission(models.Model):
    """Har bir user uchun har bir moduldagi huquqlar"""
    user = models.ForeignKey('User', on_delete=models.CASCADE, related_name='module_perms')
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name='user_perms')

    can_view = models.BooleanField(default=False)
    can_add = models.BooleanField(default=False)
    can_edit = models.BooleanField(default=False)
    can_delete = models.BooleanField(default=False)

    class Meta:
        unique_together = ('user', 'module')

    def __str__(self):
        return f"{self.user.username} → {self.module.name}"
