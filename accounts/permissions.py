# accounts/permissions.py

# Har bir URL nomi qaysi modulga va qaysi amalga tegishli
URL_PERMISSION_MAP = {
    # BOG'BONLAR
    'bogbonlar_royxati': ('bogbon', 'view'),
    'bogbon_qoshish': ('bogbon', 'add'),
    'bogbon_tahrirlash': ('bogbon', 'edit'),
    'bogbon_ochirish': ('bogbon', 'delete'),
    'bogbon_hisobot': ('bogbon', 'view'),
    'bogbon_uzum_qoshish': ('bogbon', 'add'),
    'bogbon_uzumlarim': ('bogbon', 'view'),
    'bogbon_uzum_tahrirlash': ('bogbon', 'edit'),
    'bogbon_uzum_ochirish': ('bogbon', 'delete'),
    'bogbon_chiqim_statistika': ('bogbon', 'view'),

    # REYTING
    'reyting_royxati': ('reyting', 'view'),
    'reyting_leaderboard': ('reyting', 'view'),

    # UZUM QABULLARI
    'uzum_qabullari': ('uzum_qabul', 'view'),
    'uzum_qabul_form': ('uzum_qabul', 'add'),
    'uzum_qabul_tahrirlash': ('uzum_qabul', 'edit'),
    'uzum_qabul_ochirish': ('uzum_qabul', 'delete'),

    # OMBORXONA
    'omborxona_holati': ('omborxona', 'view'),
    'omborxona_sotuv': ('omborxona', 'add'),
    'sotuv_amalga_oshirish': ('omborxona', 'add'),
    'sotuv_tahrirlash': ('omborxona', 'edit'),
    'sotuv_ochirish': ('omborxona', 'delete'),
    'api_add_omborxona': ('omborxona', 'add'),
    'api_edit_omborxona': ('omborxona', 'edit'),
    'api_delete_omborxona': ('omborxona', 'delete'),
    'api_omborxona_uzumlar': ('omborxona', 'view'),
    'api_omborxona_uzumlar_jamlangan': ('omborxona', 'view'),
    'api_boshqa_xonalar': ('omborxona', 'view'),
    'api_uzumlarni_kochir': ('omborxona', 'edit'),

    # NAVLAR
    'navlar_royxati': ('navlar', 'view'),
    'api_add_uzum_navi': ('navlar', 'add'),
    'api_edit_uzum_navi': ('navlar', 'edit'),
    'api_delete_uzum_navi': ('navlar', 'delete'),

    # DORILAR
    'dori_royxati': ('dori', 'view'),
    'dori_qoshish': ('dori', 'add'),
    'dori_tahrirlash': ('dori', 'edit'),
    'dori_ochirish': ('dori', 'delete'),
    'dori_sotish': ('dori', 'edit'),

    # TRANSPORT
    'transport_royxati': ('transport', 'view'),
    'transport_qoshish': ('transport', 'add'),
    'transport_tahrirlash': ('transport', 'edit'),
    'transport_ochirish': ('transport', 'delete'),

    # MEDIA
    'media_index': ('media', 'view'),
    'rasm_royxati': ('media', 'view'),
    'rasm_qoshish': ('media', 'add'),
    'rasm_tahrirlash': ('media', 'edit'),
    'rasm_ochirish': ('media', 'delete'),
    'rasm_comments': ('media', 'view'),
    'rasm_like_toggle': ('media', 'view'),
    'rasm_like_status': ('media', 'view'),
    'video_royxati': ('media', 'view'),
    'video_qoshish': ('media', 'add'),
    'video_tahrirlash': ('media', 'edit'),
    'video_ochirish': ('media', 'delete'),
    'video_comments': ('media', 'view'),
    'video_like_toggle': ('media', 'view'),
    'video_like_status': ('media', 'view'),

    # YUK OMBORI
    'yuk_ombori': ('yuk', 'view'),
    'yuk_tarix': ('yuk', 'view'),
    'yuk_haridlar': ('yuk', 'view'),
    'yuk_qoshish': ('yuk', 'add'),
    'yuk_tahrirlash': ('yuk', 'edit'),
    'yuk_ochirish': ('yuk', 'delete'),
    'sotuv_tahrirlash': ('yuk', 'edit'),
    'sotuv_ochirish': ('yuk', 'delete'),
    'yillar_tarixi': ('yuk', 'view'),
    'yil_tafsilotlari': ('yuk', 'view'),
    'yangi_yil': ('yuk', 'add'),

    # KARZINKA / YASHIK
    'karzinka_ombori': ('karzinka', 'view'),
    'karzinka_qoshish': ('karzinka', 'add'),
    'karzinka_berilgan_yuklar': ('karzinka', 'view'),
    'karzinka_tarix': ('karzinka', 'view'),
    'karzinka_tahrirlash': ('karzinka', 'edit'),
    'karzinka_ochirish': ('karzinka', 'delete'),
    'karzinka_qaytarish': ('karzinka', 'edit'),
    'karzinka_sotuv_tahrirlash': ('karzinka', 'edit'),
    'karzinka_sotuv_ochirish': ('karzinka', 'delete'),
    'api_karzinka_tur_add': ('karzinka', 'add'),
    'api_karzinka_tur_edit': ('karzinka', 'edit'),
    'api_karzinka_tur_delete': ('karzinka', 'delete'),

    # CHIQIMLAR
    'chiqim_royxati': ('chiqim', 'view'),
    'chiqim_qoshish': ('chiqim', 'add'),
    'chiqim_tahrirlash': ('chiqim', 'edit'),
    'chiqim_ochirish': ('chiqim', 'delete'),
    'chiqim_qaytarish': ('chiqim', 'edit'),

    # BOSHLIQLAR
    'boshliqlar_royxati': ('boshliq', 'view'),
    'boshliq_chiqimlar': ('boshliq', 'view'),
    'boshliq_chiqim_qoshish': ('boshliq', 'add'),
    'boshliq_uzumlar': ('boshliq', 'view'),
    'api_add_boshliq': ('boshliq', 'add'),
    'api_edit_boshliq': ('boshliq', 'edit'),
    'api_delete_boshliq': ('boshliq', 'delete'),
    'api_get_boshliqlar': ('boshliq', 'view'),
}


def has_permission(user, url_name):
    """User shu URLga kirishga haqlimi?"""
    if user.is_superuser:
        return True

    mapping = URL_PERMISSION_MAP.get(url_name)
    if mapping is None:
        # Xaritada yo'q URL (masalan index, login) — bloklanmaydi,
        # chunki middleware'da bular allaqachon EXEMPT ro'yxatida
        return True

    module_key, action = mapping

    from .models import UserModulePermission
    try:
        perm = UserModulePermission.objects.get(
            user=user, module__key=module_key
        )
    except UserModulePermission.DoesNotExist:
        return False

    field_map = {
        'view': perm.can_view,
        'add': perm.can_add,
        'edit': perm.can_edit,
        'delete': perm.can_delete,
    }
    return field_map.get(action, False)