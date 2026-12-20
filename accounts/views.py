from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Q
from django.contrib.auth.hashers import make_password
from .models import User
from .models import Module, UserModulePermission

# ==================== HUQUQ TEKSHIRISH ====================

def is_admin_or_manager(user):
    """Foydalanuvchi admin yoki manager ekanligini tekshiradi"""
    # Agar superuser bo'lsa - ruxsat bor
    if user.is_superuser:
        return True
    # Agar staff va can_manage_users=True bo'lsa - ruxsat bor
    if user.is_staff and user.can_manage_users:
        return True
    return False


def is_editor_or_higher(user):
    """Foydalanuvchi editor yoki undan yuqori huquqli"""
    if user.is_superuser:
        return True
    if user.is_staff and (user.can_edit or user.can_manage_users):
        return True
    return False


# ==================== LOGIN / LOGOUT ====================

def login_view(request):
    """Login sahifasi"""
    if request.user.is_authenticated:
        return redirect('/')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            if user.is_active:
                login(request, user)
                messages.success(request, f"Xush kelibsiz, {user.username}!")
                
                # Next parametri bo'lsa o'sha sahifaga yo'naltirish
                next_url = request.GET.get('next')
                if next_url:
                    return redirect(next_url)
                return redirect('/')
            else:
                messages.error(request, "Sizning profilingiz noaktiv holatda!")
        else:
            messages.error(request, "Username yoki parol xato!")
    
    return render(request, 'accounts/login.html')


def logout_view(request):
    """Chiqish"""
    logout(request)
    messages.info(request, "Siz tizimdan chiqdingiz.")
    return redirect('accounts:login')


# ==================== PROFIL ====================

@login_required
def profile_view(request):
    return render(request, 'accounts/profile.html', {'user': request.user})


@login_required
def profile_edit_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        
        if not username:
            messages.error(request, "Username kiritilmagan!")
            return redirect('accounts:profile_edit')
        
        if User.objects.exclude(pk=request.user.pk).filter(username=username).exists():
            messages.error(request, "Bu username band!")
            return redirect('accounts:profile_edit')
        
        request.user.username = username
        request.user.first_name = first_name
        request.user.last_name = last_name
        request.user.email = email
        
        if password:
            if len(password) < 6:
                messages.error(request, "Parol kamida 6 belgidan iborat bo'lishi kerak!")
                return redirect('accounts:profile_edit')
            if password != confirm_password:
                messages.error(request, "Parollar mos kelmadi!")
                return redirect('accounts:profile_edit')
            request.user.password = make_password(password)
        
        request.user.save()
        messages.success(request, "Profil muvaffaqiyatli yangilandi!")
        return redirect('accounts:profile')
    
    return render(request, 'accounts/profile_edit.html', {'user': request.user})


# ==================== FOYDALANUVCHILAR RO'YXATI ====================

# accounts/views.py

# VAQTINCHALIK - HUQUQ TEKSHIRUVSIZ
def admin_user_list(request):
    """Foydalanuvchilar ro'yxati - VAQTINCHALIK HUQUQSIZ"""
    users = User.objects.all().order_by('-date_joined')
    
    q = request.GET.get('q', '')
    if q:
        users = users.filter(
            Q(username__icontains=q) |
            Q(first_name__icontains=q) |
            Q(last_name__icontains=q) |
            Q(email__icontains=q)
        )
    
    context = {
        'users': users,
        'total_users': users.count(),
        'super_count': users.filter(is_superuser=True).count(),
        'viewer_count': users.filter(admin_type='viewer').count(),
        'active_count': users.filter(is_active=True).count(),
        'qidiruv': q,
    }
    return render(request, 'accounts/admin_user_list.html', context)


# ==================== YANGI ADMIN QO'SHISH ====================
from .models import Module, UserModulePermission


@login_required
@user_passes_test(is_admin_or_manager)
def admin_user_create(request):
    modules = Module.objects.all()

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        is_active = request.POST.get('is_active', 'on') == 'on'

        if not username:
            messages.error(request, "Foydalanuvchi nomi kiritilmagan!")
            return redirect('accounts:admin_user_create')

        if User.objects.filter(username=username).exists():
            messages.error(request, f"'{username}' foydalanuvchi nomi band!")
            return redirect('accounts:admin_user_create')

        if not password or len(password) < 6:
            messages.error(request, "Parol kamida 6 belgidan iborat bo'lishi kerak!")
            return redirect('accounts:admin_user_create')

        if password != confirm_password:
            messages.error(request, "Parollar mos kelmadi!")
            return redirect('accounts:admin_user_create')

        # 1. Yangi user yaratamiz (superuser emas, oddiy admin)
        user = User.objects.create(
            username=username,
            password=make_password(password),
            first_name=first_name,
            last_name=last_name,
            email=email,
            is_staff=True,
            is_superuser=False,
            is_active=is_active,
            admin_type='custom',
            # Eski umumiy huquqlarni ishlatmaymiz - hammasi modul darajasida bo'ladi
            can_view=False,
            can_add=False,
            can_edit=False,
            can_delete=False,
            can_manage_users=False,
            created_by=request.user,
        )

        # 2. Har bir modul uchun checkbox holatini o'qib, UserModulePermission yaratamiz
        for module in modules:
            UserModulePermission.objects.create(
                user=user,
                module=module,
                can_view=request.POST.get(f'perm_{module.key}_view') == 'on',
                can_add=request.POST.get(f'perm_{module.key}_add') == 'on',
                can_edit=request.POST.get(f'perm_{module.key}_edit') == 'on',
                can_delete=request.POST.get(f'perm_{module.key}_delete') == 'on',
            )

        messages.success(request, f"✅ {username} admin sifatida yaratildi!")
        return redirect('accounts:admin_user_list')

    return render(request, 'accounts/admin_user_create.html', {'modules': modules})


@login_required
@user_passes_test(is_editor_or_higher)
def admin_user_edit(request, pk):
    user = get_object_or_404(User, pk=pk)
    modules = Module.objects.all()

    if user.is_superuser and not request.user.is_superuser:
        messages.error(request, "Superuserni faqat superuser tahrirlay oladi!")
        return redirect('accounts:admin_user_list')

    # Mavjud huquqlarni olish
    existing_perms = {
        perm.module.key: perm
        for perm in UserModulePermission.objects.filter(user=user)
    }

    if request.method == 'POST':
        username = request.POST.get('username')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        is_active = request.POST.get('is_active') == 'on'

        if not username:
            messages.error(request, "Foydalanuvchi nomi kiritilmagan!")
            return redirect('accounts:admin_user_edit', pk=pk)

        if User.objects.exclude(pk=pk).filter(username=username).exists():
            messages.error(request, "Bu foydalanuvchi nomi band!")
            return redirect('accounts:admin_user_edit', pk=pk)

        user.username = username
        user.first_name = first_name
        user.last_name = last_name
        user.email = email
        user.is_active = is_active

        if password:
            if len(password) < 6:
                messages.error(request, "Parol kamida 6 belgidan iborat bo'lishi kerak!")
                return redirect('accounts:admin_user_edit', pk=pk)
            if password != confirm_password:
                messages.error(request, "Parollar mos kelmadi!")
                return redirect('accounts:admin_user_edit', pk=pk)
            user.password = make_password(password)

        user.save()

        # Modul huquqlarini yangilash
        for module in modules:
            UserModulePermission.objects.update_or_create(
                user=user,
                module=module,
                defaults={
                    'can_view': request.POST.get(f'perm_{module.key}_view') == 'on',
                    'can_add': request.POST.get(f'perm_{module.key}_add') == 'on',
                    'can_edit': request.POST.get(f'perm_{module.key}_edit') == 'on',
                    'can_delete': request.POST.get(f'perm_{module.key}_delete') == 'on',
                }
            )

        messages.success(request, f"✅ {username} muvaffaqiyatli yangilandi!")
        return redirect('accounts:admin_user_list')

    return render(request, 'accounts/admin_user_edit.html', {
        'edit_user': user,
        'modules': modules,
        'existing_perms': existing_perms,
    })
# ==================== ADMIN O'CHIRISH ====================

@login_required
@user_passes_test(is_admin_or_manager)
def admin_user_delete(request, pk):
    user = get_object_or_404(User, pk=pk)
    
    # O'zini o'chirishni taqiqlash
    if user == request.user:
        messages.error(request, "❌ O'zingizni o'chira olmaysiz!")
        return redirect('accounts:admin_user_list')
    
    # Superuserni o'chirishni taqiqlash
    if user.is_superuser:
        messages.error(request, "❌ Superuserni o'chirib bo'lmaydi!")
        return redirect('accounts:admin_user_list')
    
    if request.method == 'POST':
        username = user.username
        # Avval bog'liq huquqlarni o'chiramiz
        UserModulePermission.objects.filter(user=user).delete()
        user.delete()
        messages.warning(request, f"✅ {username} foydalanuvchisi o'chirildi!")
        return redirect('accounts:admin_user_list')
    
    return render(request, 'accounts/admin_user_delete.html', {'delete_user': user})
# ==================== ADMINNI NOAKTIV QILISH ====================

@login_required
@user_passes_test(is_admin_or_manager)
def admin_user_disable(request, pk):
    user = get_object_or_404(User, pk=pk)
    
    if user.is_superuser and not request.user.is_superuser:
        messages.error(request, "Superuserni faqat superuser noaktiv qila oladi!")
        return redirect('accounts:admin_user_list')
    
    if user == request.user:
        messages.error(request, "O'zingizni noaktiv qila olmaysiz!")
        return redirect('accounts:admin_user_list')
    
    user.is_active = False
    user.save()
    messages.warning(request, f"⚠️ {user.username} noaktiv qilindi!")
    return redirect('accounts:admin_user_list')


# ==================== ADMINNI AKTIV QILISH ====================

@login_required
@user_passes_test(is_admin_or_manager)
def admin_user_enable(request, pk):
    user = get_object_or_404(User, pk=pk)
    user.is_active = True
    user.save()
    messages.success(request, f"✅ {user.username} qayta aktiv qilindi!")
    return redirect('accounts:admin_user_list')