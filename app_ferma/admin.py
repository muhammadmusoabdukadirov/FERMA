from django.contrib import admin
from django.db.models import Sum, Avg
from .models import UzumNavi, Bogbon, OmborXona, UzumQabul, BogbonReyting, BoshliqChiqim, BoshliqChiqimStatistikasi

# ==================== UZUM NAVLARI ====================
@admin.register(UzumNavi)
class UzumNaviAdmin(admin.ModelAdmin):
    """Uzum navlari admin paneli"""
    list_display = ['nomi', 'mavsum']
    list_filter = ['mavsum']
    search_fields = ['nomi', 'tavsif']
    ordering = ['nomi']


# ==================== BOG'BONLAR ====================
@admin.register(Bogbon)
class BogbonAdmin(admin.ModelAdmin):
    """Bog'bonlar admin paneli"""
    
    list_display = [
        'id', 'toliq_ism', 'yosh', 'maydon_korinish', 
        'foiz_ulush', 'uzum_navlari_soni', 'aktiv', 'ishga_olingan_sana'
    ]
    list_filter = ['aktiv', 'maydon_birligi', 'uzum_navlari', 'ishga_olingan_sana']
    search_fields = ['ism', 'familiya', 'telefon', 'manzil']
    list_editable = ['foiz_ulush', 'aktiv']
    list_per_page = 20
    ordering = ['-id']  # 'yaratilgan_sana' o'rniga '-id' ishlatamiz
    
    fieldsets = (
        ('Shaxsiy ma\'lumotlar', {
            'fields': ('ism', 'familiya', 'yosh', 'telefon', 'manzil')
        }),
        ('Maydon ma\'lumotlari', {
            'fields': ('maydon_birligi', 'maydon_miqdori', 'foiz_ulush'),
        }),
        ('Uzum navlari', {
            'fields': ('uzum_navlari',),
        }),
        ('Holati', {
            'fields': ('aktiv', 'eslatma'),
            'classes': ('collapse',),
        }),
    )
    
    def toliq_ism(self, obj):
        return f"{obj.ism} {obj.familiya}"
    toliq_ism.short_description = "Bog'bon"
    toliq_ism.admin_order_field = 'ism'
    
    def maydon_korinish(self, obj):
        return f"{obj.maydon_miqdori} {obj.get_maydon_birligi_display()}"
    maydon_korinish.short_description = "Maydon"
    
    def uzum_navlari_soni(self, obj):
        count = obj.uzum_navlari.count()
        if count == 0:
            return "❌ Yo'q"
        return f"✅ {count} ta"
    uzum_navlari_soni.short_description = "Navlar soni"
    
    actions = ['aktiv_qilish', 'noaktiv_qilish']
    
    def aktiv_qilish(self, request, queryset):
        updated = queryset.update(aktiv=True)
        self.message_user(request, f"{updated} ta bog'bon aktiv qilindi.")
    aktiv_qilish.short_description = "Tanlangan bog'bonlarni aktiv qilish"
    
    def noaktiv_qilish(self, request, queryset):
        updated = queryset.update(aktiv=False)
        self.message_user(request, f"{updated} ta bog'bon noaktiv qilindi.")
    noaktiv_qilish.short_description = "Tanlangan bog'bonlarni noaktiv qilish"


# ==================== OMBOR XONALARI ====================
@admin.register(OmborXona)
class OmborXonaAdmin(admin.ModelAdmin):
    """Omborxona xonalari admin paneli"""
    list_display = ['xona_raqami', 'sigim_tonna', 'band_tonna', 'bosh_joy', 'aktiv']
    list_filter = ['aktiv']
    list_editable = ['aktiv']
    search_fields = ['xona_raqami']
    ordering = ['xona_raqami']
    
    def bosh_joy(self, obj):
        return f"{obj.bosh_joy:.2f} t"
    bosh_joy.short_description = "Bo'sh joy"
    
    actions = ['omborni_tozalash']
    
    def omborni_tozalash(self, request, queryset):
        for xona in queryset:
            xona.band_tonna = 0
            xona.save()
        self.message_user(request, f"{queryset.count()} ta omborxona tozalandi.")
    omborni_tozalash.short_description = "Tanlangan omborlarni tozalash"


# ==================== UZUM QABULLARI ====================
@admin.register(UzumQabul)
class UzumQabulAdmin(admin.ModelAdmin):
    """Uzum qabul qilish admin paneli"""
    list_display = [
        'id', 'bogbon', 'uzum_navi', 'miqdor_tonna', 'sifat_yulduz', 
        'ombor_xona', 'qabul_sana', 'umumiy_summa'
    ]
    list_filter = ['qabul_sana', 'sifat', 'uzum_navi', 'ombor_xona']
    search_fields = ['bogbon__ism', 'bogbon__familiya', 'uzum_navi__nomi']
    list_per_page = 20
    ordering = ['-qabul_sana']
    date_hierarchy = 'qabul_sana'
    
    fieldsets = (
        ('Asosiy ma\'lumotlar', {
            'fields': ('bogbon', 'uzum_navi', 'ombor_xona')
        }),
        ('Miqdor va sifat', {
            'fields': ('miqdor_tonna', 'sifat', 'narx_kg')
        }),
        ('Qo\'shimcha', {
            'fields': ('eslatma',),
            'classes': ('collapse',)
        }),
    )
    
    def sifat_yulduz(self, obj):
        stars = '⭐' * obj.sifat
        return f"{stars} ({obj.sifat})"
    sifat_yulduz.short_description = "Sifat"
    
    def umumiy_summa(self, obj):
        return f"{obj.umumiy_summa:,.0f} so'm"
    umumiy_summa.short_description = "Umumiy summa"
    
    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        reyting, _ = BogbonReyting.objects.get_or_create(bogbon=obj.bogbon)
        reyting.yangilash()
    
    def delete_model(self, request, obj):
        reyting, _ = BogbonReyting.objects.get_or_create(bogbon=obj.bogbon)
        obj.delete()
        reyting.yangilash()


# ==================== BOG'BON REYTINGI ====================
@admin.register(BogbonReyting)
class BogbonReytingAdmin(admin.ModelAdmin):
    """Bog'bonlar reytingi admin paneli"""
    list_display = [
        'bogbon', 'umumiy_tonna', 'ortalama_sifat', 'reyting_ball', 
        'oylik_tonna', 'umumiy_summa', 'yangilangan_sana'
    ]
    list_filter = ['yangilangan_sana']
    search_fields = ['bogbon__ism', 'bogbon__familiya']
    ordering = ['-reyting_ball']
    readonly_fields = ['umumiy_tonna', 'umumiy_summa', 'oylik_tonna', 'reyting_ball', 'ortalama_sifat']
    
    fieldsets = (
        ('Bog\'bon', {
            'fields': ('bogbon',)
        }),
        ('Statistika', {
            'fields': ('umumiy_tonna', 'umumiy_summa', 'oylik_tonna')
        }),
        ('Reyting', {
            'fields': ('ortalama_sifat', 'reyting_ball')
        }),
        ('Ma\'lumot', {
            'fields': ('yangilangan_sana',)
        }),
    )
    
    def umumiy_summa(self, obj):
        return f"{obj.umumiy_summa:,.0f} so'm"
    umumiy_summa.short_description = "Jami daromad"
    
    actions = ['reytingni_yangilash']
    
    def reytingni_yangilash(self, request, queryset):
        for reyting in queryset:
            reyting.yangilash()
        self.message_user(request, f"{queryset.count()} ta reyting yangilandi.")
    reytingni_yangilash.short_description = "Tanlangan reytinglarni yangilash"


# ==================== ADMIN PANEL SOZLAMALARI ====================
admin.site.site_header = "Boymatovlar Fermasi | Admin panel"
admin.site.site_title = "Ferma admin paneli"
admin.site.index_title = "Boshqaruv paneli"



@admin.register(BoshliqChiqim)
class BoshliqChiqimAdmin(admin.ModelAdmin):
    list_display = ('id', 'boshliq', 'user', 'kimga', 'summa', 'valyuta', 'qarz', 'qaytarilgan', 'chiqim_sana')
    list_filter = ('qarz', 'qaytarilgan', 'valyuta', 'boshliq', 'user')
    search_fields = ('kimga', 'nima_uchun', 'user__username', 'user__first_name', 'user__last_name')
    readonly_fields = ('chiqim_sana', 'qaytarilgan_sana')

@admin.register(BoshliqChiqimStatistikasi)
class BoshliqChiqimStatistikasiAdmin(admin.ModelAdmin):
    list_display = ('boshliq', 'jami_chiqim_uzs', 'jami_chiqim_usd', 'jami_qarz_uzs', 'jami_qarz_usd')