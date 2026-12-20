from django.urls import path
from django.contrib.admin.views.decorators import staff_member_required
from . import views

urlpatterns = [
    # ==================== BOSH SAHIFA ====================
    path('', views.bosh_ferma, name='index'),

    # ==================== BOG'BONLAR ====================
    path('bogbonlar/', views.bogbonlar_royxati, name='bogbonlar_royxati'),
    path('bogbon/qoshish/', views.bogbon_qoshish, name='bogbon_qoshish'),
    path('bogbon/<int:pk>/tahrirlash/', views.bogbon_tahrirlash, name='bogbon_tahrirlash'),
    path('bogbon/<int:pk>/ochirish/', views.bogbon_ochirish, name='bogbon_ochirish'),

    # ==================== REYTING ====================
    path('reyting/', views.reyting_royxati, name='reyting_royxati'),
    path('reyting/leaderboard/', views.reyting_leaderboard, name='reyting_leaderboard'),

    # ==================== UZUM QABULLARI ====================
    path('uzum/qabullari/', views.uzum_qabullari, name='uzum_qabullari'),
    path('uzum/qabul/', views.uzum_qabul_qilish, name='uzum_qabul_form'),
    path('uzum/qabul/<int:pk>/tahrirlash/', views.qabul_tahrirlash, name='uzum_qabul_tahrirlash'),
    path('uzum/qabul/<int:pk>/ochirish/', views.qabul_ochirish, name='uzum_qabul_ochirish'),

    # ==================== OMBORXONA ====================
    path('omborxona/', views.omborxona_holati, name='omborxona_holati'),
    path('omborxona/sotuv/', views.omborxona_sotuv, name='omborxona_sotuv'),
    path('sotuv/amalga-oshirish/', views.sotuv_amalga_oshirish, name='sotuv_amalga_oshirish'),

    # ==================== NAVLAR ====================
    path('navlar/', views.navlar_royxati, name='navlar_royxati'),

    # ==================== BOG'BON HISOBOT ====================
    path('bogbon/<int:pk>/hisobot/', views.bogbon_hisobot, name='bogbon_hisobot'),

    # ==================== BOG'BON UZUM ====================
    path('bogbon/uzum/qoshish/', views.bogbon_uzum_qoshish, name='bogbon_uzum_qoshish'),
    path('bogbon/uzumlarim/', views.bogbon_uzumlarim, name='bogbon_uzumlarim'),
    path('bogbon/uzum/<int:pk>/tahrirlash/', views.bogbon_uzum_tahrirlash, name='bogbon_uzum_tahrirlash'),
    path('bogbon/uzum/<int:pk>/ochirish/', views.bogbon_uzum_ochirish, name='bogbon_uzum_ochirish'),

    # ==================== BOSHLIQ UCHUN ====================
    path('boshliq/uzumlar/', views.boshliq_hamma_uzumlar, name='boshliq_uzumlar'),

    # ==================== DORILAR ====================
    path('dorilar/', views.dori_royxati, name='dori_royxati'),
    path('dori/qoshish/', views.dori_qoshish, name='dori_qoshish'),
    path('dori/<int:pk>/tahrirlash/', views.dori_tahrirlash, name='dori_tahrirlash'),
    path('dori/<int:pk>/ochirish/', views.dori_ochirish, name='dori_ochirish'),
    path('dori/<int:pk>/sotish/', views.dori_sotish, name='dori_sotish'),

    # ==================== TRANSPORT ====================
    path('transport/', views.transport_royxati, name='transport_royxati'),
    path('transport/qoshish/', views.transport_qoshish, name='transport_qoshish'),
    path('transport/<int:pk>/tahrirlash/', views.transport_tahrirlash, name='transport_tahrirlash'),
    path('transport/<int:pk>/ochirish/', views.transport_ochirish, name='transport_ochirish'),

    # ==================== MEDIA GALEREYA ====================
    path('media/', views.media_index, name='media_index'),
    path('media/rasmlar/', views.rasm_royxati, name='rasm_royxati'),
    path('media/rasm/qoshish/', views.rasm_qoshish, name='rasm_qoshish'),
    path('media/rasm/<int:pk>/tahrirlash/', views.rasm_tahrirlash, name='rasm_tahrirlash'),
    path('media/rasm/<int:pk>/ochirish/', views.rasm_ochirish, name='rasm_ochirish'),
    path('media/rasm/<int:pk>/comments/', views.rasm_comments, name='rasm_comments'),
    path('media/rasm/<int:pk>/like-toggle/', views.rasm_like_toggle, name='rasm_like_toggle'),
    path('media/rasm/<int:pk>/like-status/', views.rasm_user_like_status, name='rasm_like_status'),

    path('media/videolar/', views.video_royxati, name='video_royxati'),
    path('media/video/qoshish/', views.video_qoshish, name='video_qoshish'),
    path('media/video/<int:pk>/tahrirlash/', views.video_tahrirlash, name='video_tahrirlash'),
    path('media/video/<int:pk>/ochirish/', views.video_ochirish, name='video_ochirish'),
    path('media/video/<int:pk>/comments/', views.video_comments, name='video_comments'),
    path('media/video/<int:pk>/like-toggle/', views.video_like_toggle, name='video_like_toggle'),
    path('media/video/<int:pk>/like-status/', views.video_user_like_status, name='video_like_status'),

    # ==================== YUK OMBORI ====================
    path('yuk/', views.yuk_ombori, name='yuk_ombori'),
    path('yuk/tarix/', views.yuk_tarix, name='yuk_tarix'),
    path('yuk/haridlar/', views.yuk_haridlar, name='yuk_haridlar'),
    path('yuk/qoshish/', views.yuk_qoshish, name='yuk_qoshish'),
    path('yuk/tahrirlash/<int:pk>/', views.yuk_tahrirlash, name='yuk_tahrirlash'),
    path('yuk/ochirish/<int:pk>/', views.yuk_ochirish, name='yuk_ochirish'),
    path('sotuv/tahrirlash/<int:pk>/', views.sotuv_tahrirlash, name='sotuv_tahrirlash'),
    path('sotuv/ochirish/<int:pk>/', views.sotuv_ochirish, name='sotuv_ochirish'),
    path('yuk/yillar/', views.yillar_tarixi, name='yillar_tarixi'),
    path('yuk/yil/<int:yil>/', views.yil_tafsilotlari, name='yil_tafsilotlari'),
    path('yuk/yangi-yil/', views.yangi_yil_yaratish, name='yangi_yil'),

    # ==================== API - OMBORXONA ====================
    path('api/omborxona/add/', views.api_add_omborxona, name='api_add_omborxona'),
    path('api/omborxona/<int:pk>/edit/', views.api_edit_omborxona, name='api_edit_omborxona'),
    path('api/omborxona/<int:pk>/delete/', views.api_delete_omborxona, name='api_delete_omborxona'),
    path('api/omborxona/<int:pk>/uzumlar/', views.api_omborxona_uzumlar, name='api_omborxona_uzumlar'),
    path('api/omborxona/<int:pk>/uzumlar-jamlangan/', views.api_omborxona_uzumlar_jamlangan, name='api_omborxona_uzumlar_jamlangan'),
    path('api/omborxona/boshqa-xonalar/', views.api_boshqa_xonalar, name='api_boshqa_xonalar'),
    path('api/omborxona/uzumlarni-kochir/', views.api_uzumlarni_kochir, name='api_uzumlarni_kochir'),

    # ==================== API - UZUM NAVLARI ====================
    path('api/uzum_navi/add/', views.api_add_uzum_navi, name='api_add_uzum_navi'),
    path('api/uzum_navi/<int:pk>/edit/', views.api_edit_uzum_navi, name='api_edit_uzum_navi'),
    path('api/uzum_navi/<int:pk>/delete/', views.api_delete_uzum_navi, name='api_delete_uzum_navi'),

    # ==================== API - BOSHLIQ ====================
    path('api/boshliq/add/', views.api_add_boshliq, name='api_add_boshliq'),
    path('api/boshliq/<int:boshliq_id>/edit/', views.api_edit_boshliq, name='api_edit_boshliq'),
    path('api/boshliq/<int:boshliq_id>/delete/', views.api_delete_boshliq, name='api_delete_boshliq'),
    path('api/boshliqlar/', views.api_get_boshliqlar, name='api_get_boshliqlar'),

    # ==================== BOSHLIQLAR ====================
    path('boshliqlar/', views.boshliqlar_royxati, name='boshliqlar_royxati'),
    path('boshliq/<int:boshliq_id>/chiqimlar/', views.boshliq_chiqimlar, name='boshliq_chiqimlar'),
    path('boshliq/<int:boshliq_id>/chiqim/qoshish/', views.boshliq_chiqim_qoshish, name='boshliq_chiqim_qoshish'),

    # ==================== CHIQIMLAR ====================
    path('chiqimlar/', views.chiqim_royxati, name='chiqim_royxati'),
    path('chiqim/qoshish/', views.chiqim_qoshish, name='chiqim_qoshish'),
    path('chiqim/<int:chiqim_id>/tahrirlash/', views.chiqim_tahrirlash, name='chiqim_tahrirlash'),
    path('chiqim/<int:chiqim_id>/ochirish/', views.chiqim_ochirish, name='chiqim_ochirish'),
    path('chiqim/<int:chiqim_id>/qaytarish/', views.chiqim_qaytarish, name='chiqim_qaytarish'),
    
    # ==================== BOG`BON OPSHI CHIQIMLAR ====================
    path('bogbon/chiqim-statistika/', views.bogbon_chiqim_statistika, name='bogbon_chiqim_statistika'),
    
    # ==================== KARZINKA / YASHIK ====================
    path('karzinka/', views.karzinka_ombori, name='karzinka_ombori'),
    path('karzinka/qoshish/', views.karzinka_qoshish, name='karzinka_qoshish'),
    path('karzinka/berilgan-yuklar/', views.karzinka_berilgan_yuklar, name='karzinka_berilgan_yuklar'),  # YANGI QO'SHILDI!
    path('karzinka/tarix/', views.karzinka_tarix, name='karzinka_tarix'),
    path('karzinka/tahrirlash/<int:pk>/', views.karzinka_tahrirlash, name='karzinka_tahrirlash'),
    path('karzinka/ochirish/<int:pk>/', views.karzinka_ochirish, name='karzinka_ochirish'),
    path('karzinka/qaytarish/<int:sotuv_id>/', views.karzinka_qaytarish, name='karzinka_qaytarish'),
    path('karzinka/sotuv-tahrirlash/<int:pk>/', views.karzinka_sotuv_tahrirlash, name='karzinka_sotuv_tahrirlash'),
    path('karzinka/sotuv-ochirish/<int:pk>/', views.karzinka_sotuv_ochirish, name='karzinka_sotuv_ochirish'),

    # ==================== API - KARZINKA / YASHIK ====================
    path('api/karzinka/tur/add/', views.api_karzinka_tur_add, name='api_karzinka_tur_add'),
    path('api/karzinka/tur/<int:pk>/edit/', views.api_karzinka_tur_edit, name='api_karzinka_tur_edit'),
    path('api/karzinka/tur/<int:pk>/delete/', views.api_karzinka_tur_delete, name='api_karzinka_tur_delete'),
]