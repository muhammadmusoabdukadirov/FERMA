# accounts/middleware.py
from django.shortcuts import redirect
from django.contrib import messages
from django.urls import resolve, Resolver404

# Bu URL nomlariga har doim kirish mumkin (huquq tekshirilmaydi)
EXEMPT_URL_NAMES = {
    'index',
    'login', 'logout', 'profile', 'profile_edit',
    'admin_user_list', 'admin_user_create', 'admin_user_edit',
    'admin_user_delete', 'admin_user_disable', 'admin_user_enable',
}

# Bu yo'llar umuman tekshirilmaydi (Django admin, static, media)
EXEMPT_PATH_PREFIXES = (
    '/admin/',      # Django o'zining admin paneli
    '/static/',
    '/media/',
)


class ModulePermissionMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Static/media/django-admin — tekshirmaymiz
        if request.path_info.startswith(EXEMPT_PATH_PREFIXES):
            return self.get_response(request)

        if request.user.is_authenticated and not request.user.is_superuser:
            try:
                match = resolve(request.path_info)
                url_name = match.url_name
            except Resolver404:
                url_name = None

            if url_name and url_name not in EXEMPT_URL_NAMES:
                from .permissions import has_permission
                if not has_permission(request.user, url_name):
                    messages.error(request, "❌ Sizda bu bo'limga kirish huquqi yo'q!")
                    return redirect('index')

        return self.get_response(request)