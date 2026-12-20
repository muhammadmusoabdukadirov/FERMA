from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal
from django.conf import settings
from django.db.models import F, Sum
from datetime import datetime


# ==================== 1. UZUM NAVLARI ====================
class UzumNavi(models.Model):
    nomi = models.CharField(max_length=100, unique=True, verbose_name="Uzum nomi")
    tavsif = models.TextField(blank=True, null=True, verbose_name="Tavsif")
    mavsum = models.CharField(max_length=50, blank=True, verbose_name="Mavsumi")
    
    class Meta:
        verbose_name = "Uzum navi"
        verbose_name_plural = "Uzum navlari"
        ordering = ['nomi']
    
    def __str__(self):
        return self.nomi


# ==================== 2. BOSHLIQLAR ====================
class Boshliq(models.Model):
    ism = models.CharField(max_length=100, verbose_name="Ism")
    familiya = models.CharField(max_length=100, blank=True, null=True, verbose_name="Familiya")
    telefon = models.CharField(max_length=20, blank=True, null=True, verbose_name="Telefon raqam")
    izoh = models.TextField(blank=True, null=True, verbose_name="Izoh")
    
    class Meta:
        verbose_name = "Boshliq"
        verbose_name_plural = "Boshliqlar"
        ordering = ['ism']
    
    def __str__(self):
        if self.familiya:
            return f"{self.ism} {self.familiya}"
        return self.ism


# ==================== 3. BOG'BONLAR ====================
class Bogbon(models.Model):
    parent_bogbon = models.ForeignKey(
        'self', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='children',
        verbose_name="Kim tomonidan qo'shilgan"
    )
    can_invite = models.BooleanField(default=True, verbose_name="Yangi bog'bon qo'sha oladimi?")
    
    boshliq = models.ForeignKey(
        'Boshliq',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='bogbonlar',
        verbose_name="Boshliq"
    )
    
    ism = models.CharField(max_length=100, verbose_name="Ism")
    familiya = models.CharField(max_length=100, verbose_name="Familiya")
    yosh = models.PositiveIntegerField(
        verbose_name="Yoshi",
        validators=[MinValueValidator(18), MaxValueValidator(100)]
    )
    telefon = models.CharField(max_length=20, blank=True, null=True, verbose_name="Telefon raqam")
    manzil = models.TextField(blank=True, null=True, verbose_name="Manzil")
    
    MAYDON_BIRLIK_CHOICES = [
        ('sotix', 'Sotix'),
        ('gektar', 'Gektar'),
    ]
    
    maydon_birligi = models.CharField(
        max_length=10,
        choices=MAYDON_BIRLIK_CHOICES,
        default='gektar',
        verbose_name="Maydon birligi"
    )
    
    maydon_miqdori = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00'),
        validators=[MinValueValidator(Decimal('0.01'))],
        verbose_name="Maydon miqdori"
    )
    
    foiz_ulush = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal('25.00'),
        validators=[MinValueValidator(Decimal('0')), MaxValueValidator(Decimal('100'))],
        verbose_name="Foiz ulushi (%)"
    )
    
    uzum_navlari = models.ManyToManyField(
        'UzumNavi',
        related_name='bogbonlar',
        blank=True,
        verbose_name="Qaraydigan uzum navlari"
    )
    
    ishga_olingan_sana = models.DateField(auto_now_add=True, verbose_name="Ishga olingan sana")
    aktiv = models.BooleanField(default=True, verbose_name="Aktiv")
    eslatma = models.TextField(blank=True, null=True, verbose_name="Eslatma")
    
    class Meta:
        verbose_name = "Bog'bon"
        verbose_name_plural = "Bog'bonlar"
        ordering = ['-id']
    
    def __str__(self):
        return f"{self.ism} {self.familiya}"
    
    @property
    def toliq_ism(self):
        return f"{self.ism} {self.familiya}"
    
    @property
    def maydon_gektarda(self):
        if self.maydon_birligi == 'sotix':
            return self.maydon_miqdori / 100
        return self.maydon_miqdori


# ==================== 4. OMBORXONA ====================
class OmborXona(models.Model):
    xona_raqami = models.PositiveIntegerField(unique=True, verbose_name="Xona raqami")
    sigim_kg = models.DecimalField(
        max_digits=12, 
        decimal_places=2, 
        default=Decimal('150000.00'),
        verbose_name="Sig'imi (kg)"
    )
    band_kg = models.DecimalField(
        max_digits=12, 
        decimal_places=2, 
        default=Decimal('0.00'),
        verbose_name="Band qilingan (kg)"
    )
    aktiv = models.BooleanField(default=True, verbose_name="Aktiv")
    
    class Meta:
        verbose_name = "Ombor xonasi"
        verbose_name_plural = "Ombor xonalari"
        ordering = ['xona_raqami']
    
    def __str__(self):
        return f"{self.xona_raqami}-xona ({self.band_kg:,.0f}/{self.sigim_kg:,.0f} kg)"
    
    @property
    def bosh_joy_kg(self):
        return self.sigim_kg - self.band_kg
    
    @property
    def sigim_tonna(self):
        return self.sigim_kg / 1000
    
    @property
    def band_tonna(self):
        return self.band_kg / 1000
    
    @property
    def bosh_joy(self):
        return self.bosh_joy_kg / 1000


# ==================== 5. UZUM QABUL ====================

class UzumQabul(models.Model):
    SIFAT_CHOICES = [
        (1, '⭐ - Qoniqarsiz'),
        (2, '⭐⭐ - O\'rtacha'),
        (3, '⭐⭐⭐ - Yaxshi'),
        (4, '⭐⭐⭐⭐ - Juda yaxshi'),
        (5, '⭐⭐⭐⭐⭐ - A\'lo'),
    ]
    
    QADOQ_CHOICES = [
        ('yashik', '📦 Yashik'),
        ('karzinka', '🧺 Karzinka'),
    ]
    
    bogbon = models.ForeignKey('Bogbon', on_delete=models.CASCADE, related_name='uzum_qabullari', verbose_name="Bog'bon")
    uzum_navi = models.ForeignKey('UzumNavi', on_delete=models.CASCADE, verbose_name="Uzum navi")
    ombor_xona = models.ForeignKey('OmborXona', on_delete=models.SET_NULL, null=True, blank=True, related_name='uzumlar', verbose_name="Saqlangan xona")
    boshliq = models.ForeignKey('Boshliq', on_delete=models.SET_NULL, null=True, blank=True, related_name='qabullar', verbose_name="Boshliq")
    
    miqdor_kg = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'), validators=[MinValueValidator(Decimal('0.01'))], verbose_name="Miqdori (kg)")
    qadoq_turi = models.CharField(max_length=20, choices=QADOQ_CHOICES, default='yashik', verbose_name="Qadoq turi")
    qadoq_soni = models.PositiveIntegerField(default=1, verbose_name="Qadoq soni")
    sifat = models.PositiveSmallIntegerField(choices=SIFAT_CHOICES, default=3, verbose_name="Sifat darajasi")
    qabul_sana = models.DateTimeField(auto_now_add=True, verbose_name="Qabul qilingan sana")
    eslatma = models.TextField(blank=True, null=True, verbose_name="Eslatma")
    
    class Meta:
        verbose_name = "Uzum qabul"
        verbose_name_plural = "Uzum qabullari"
        ordering = ['-qabul_sana']

    def __str__(self):
        qadoq_nomi = dict(self.QADOQ_CHOICES).get(self.qadoq_turi, '')
        return f"{self.bogbon.toliq_ism} - {self.uzum_navi.nomi} - {self.miqdor_kg} kg ({qadoq_nomi})"

    @property
    def miqdor_tonna(self):
        return self.miqdor_kg / 1000
    
    @property
    def umumiy_summa(self):
        """Umumiy summa (barcha sotuvlar bo'yicha)"""
        total = Decimal('0')
        for sotuv in self.sotuvlar.all():
            total += sotuv.umumiy_summa
        return total
    
    @property
    def bogbon_ulushi(self):
        """Bog'bon ulushi (barcha sotuvlar bo'yicha)"""
        total = Decimal('0')
        for sotuv in self.sotuvlar.all():
            total += sotuv.bogbon_ulushi
        return total
    
    @property
    def qolgan_miqdor_kg(self):
        from decimal import Decimal
        sotilgan = self.sotuvlar.aggregate(jami=Sum('sotilgan_miqdor_kg'))['jami'] or Decimal('0')
        qolgan = self.miqdor_kg - sotilgan
        return qolgan if qolgan > Decimal('0') else Decimal('0')
    
    @property
    def qolgan_miqdor_tonna(self):
        return self.qolgan_miqdor_kg / 1000

    def save(self, *args, **kwargs):
        if self.pk:
            try:
                old = UzumQabul.objects.get(pk=self.pk)
                eski_miqdor_kg = old.miqdor_kg
                eski_xona = old.ombor_xona
            except UzumQabul.DoesNotExist:
                eski_miqdor_kg = Decimal('0')
                eski_xona = None
        else:
            eski_miqdor_kg = Decimal('0')
            eski_xona = None

        super().save(*args, **kwargs)

        # Omborxona band_kg ni yangilash
        if eski_xona != self.ombor_xona:
            if eski_xona:
                self._qayta_hisobla_omborxona(eski_xona.pk)
            if self.ombor_xona:
                self._qayta_hisobla_omborxona(self.ombor_xona.pk)
        elif self.ombor_xona and eski_miqdor_kg != self.miqdor_kg:
            self._qayta_hisobla_omborxona(self.ombor_xona.pk)

        try:
            reyting, _ = BogbonReyting.objects.get_or_create(bogbon=self.bogbon)
            reyting.yangilash()
        except:
            pass

    def delete(self, *args, **kwargs):
        bogbon = self.bogbon
        ombor_xona_pk = self.ombor_xona.pk if self.ombor_xona else None
        
        # Sotuvlarni o'chirish
        self.sotuvlar.all().delete()
        super().delete(*args, **kwargs)
        
        if ombor_xona_pk:
            self._qayta_hisobla_omborxona(ombor_xona_pk)
        
        try:
            reyting, _ = BogbonReyting.objects.get_or_create(bogbon=bogbon)
            reyting.yangilash()
        except:
            pass

    @staticmethod
    def _qayta_hisobla_omborxona(xona_id):
        """
        Xonadagi band_kg ni har bir qabulning QOLGAN miqdori asosida hisoblaydi
        (miqdor_kg - sotilgan), chunki miqdor_kg endi doim boshlang'ich qiymat.
        """
        from decimal import Decimal
        from django.db.models import Sum

        qabullar = UzumQabul.objects.filter(ombor_xona_id=xona_id)
        jami_band = Decimal('0')
        for q in qabullar:
            sotilgan = q.sotuvlar.aggregate(jami=Sum('sotilgan_miqdor_kg'))['jami'] or Decimal('0')
            qolgan = q.miqdor_kg - sotilgan
            if qolgan > Decimal('0'):
                jami_band += qolgan

        OmborXona.objects.filter(pk=xona_id).update(band_kg=jami_band)

    def split_qabul(self, yangi_ombor_xona, ajratiladigan_kg):
        from decimal import Decimal
        
        if ajratiladigan_kg <= 0:
            raise ValueError("Ajratiladigan miqdor 0 dan katta bo'lishi kerak!")
        
        if ajratiladigan_kg >= self.miqdor_kg:
            raise ValueError("Ajratiladigan miqdor jami miqdordan kichik bo'lishi kerak!")
        
        yangi_qabul = UzumQabul.objects.create(
            bogbon=self.bogbon,
            uzum_navi=self.uzum_navi,
            ombor_xona=yangi_ombor_xona,
            miqdor_kg=ajratiladigan_kg,
            sifat=self.sifat,
            qadoq_turi=self.qadoq_turi,
            qadoq_soni=1,
            eslatma=f"{self.eslatma or ''} (Ko'chirilgan: {ajratiladigan_kg} kg)" if self.eslatma else f"Ko'chirilgan: {ajratiladigan_kg} kg",
            boshliq=self.boshliq
        )
        
        self.miqdor_kg = self.miqdor_kg - ajratiladigan_kg
        self.save()
        
        return yangi_qabul

# ==================== 6. BOG'BON REYTINGI ====================

class BogbonReyting(models.Model):
    bogbon = models.OneToOneField('Bogbon', on_delete=models.CASCADE, related_name='reyting', verbose_name="Bog'bon")
    
    umumiy_tonna = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'), verbose_name="Jami yetishtirilgan (tonna)")
    umumiy_summa = models.DecimalField(max_digits=15, decimal_places=2, default=Decimal('0.00'), verbose_name="Jami daromad (so'm)")
    oylik_tonna = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'), verbose_name="Bu oylik (tonna)")
    reyting_ball = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'), verbose_name="Reyting balli")
    ortalama_sifat = models.DecimalField(max_digits=3, decimal_places=2, default=Decimal('0.00'), verbose_name="O'rtacha sifat")
    yangilangan_sana = models.DateTimeField(auto_now=True, verbose_name="Yangilangan sana")
    
    class Meta:
        verbose_name = "Bog'bon reytingi"
        verbose_name_plural = "Bog'bon reytinglari"
        ordering = ['-reyting_ball']
    
    def __str__(self):
        return f"{self.bogbon.toliq_ism} - {self.reyting_ball} ball"
    
    def yangilash(self):
        from decimal import Decimal
        from django.db.models import Sum, Avg
        from django.utils import timezone
        
        qabullar = self.bogbon.uzum_qabullari.all()
        sotuvlar = self.bogbon.sotuvlar.all()
        
        # Umumiy tonna
        umumiy_kg = qabullar.aggregate(Sum('miqdor_kg'))['miqdor_kg__sum'] or Decimal('0')
        self.umumiy_tonna = umumiy_kg / 1000
        
        # O'rtacha sifat
        self.ortalama_sifat = qabullar.aggregate(Avg('sifat'))['sifat__avg'] or Decimal('0')
        
        # Reyting ball
        total_ball = Decimal('0')
        for sotuv in sotuvlar:
            try:
                if sotuv.narx_kg and sotuv.sotilgan_miqdor_kg:
                    kg_ball = sotuv.narx_kg / Decimal('100000')
                    total_ball += sotuv.sotilgan_miqdor_kg * kg_ball
            except:
                pass
        
        self.reyting_ball = total_ball
        
        # Jami daromad (bog'bon ulushi bo'yicha)
        total_summa = Decimal('0')
        for sotuv in sotuvlar:
            total_summa += sotuv.bogbon_ulushi
        self.umumiy_summa = total_summa
        
        # Oylik tonna
        now = timezone.now()
        oylik_qabullar = qabullar.filter(qabul_sana__year=now.year, qabul_sana__month=now.month)
        oylik_kg = oylik_qabullar.aggregate(Sum('miqdor_kg'))['miqdor_kg__sum'] or Decimal('0')
        self.oylik_tonna = oylik_kg / 1000
        
        self.save()

# ==================== 7. UZUM SOTUV ====================
class UzumSotuv(models.Model):
    QADOQ_CHOICES = [
        ('yashik', '📦 Yashik'),
        ('karzinka', '🧺 Karzinka'),
    ]
    
    uzum_qabul = models.ForeignKey('UzumQabul', on_delete=models.CASCADE, related_name='sotuvlar', verbose_name="Asosiy qabul")
    bogbon = models.ForeignKey(Bogbon, on_delete=models.CASCADE, related_name='sotuvlar', verbose_name="Bog'bon")
    uzum_navi = models.ForeignKey(UzumNavi, on_delete=models.CASCADE, verbose_name="Uzum navi")
    mijoz_ismi = models.CharField(max_length=200, verbose_name="Haridor (mijoz) ismi")
    mijoz_telefon = models.CharField(max_length=50, blank=True, null=True, verbose_name="Telefon raqam")
    sotilgan_miqdor_kg = models.DecimalField(
        max_digits=12, 
        decimal_places=2, 
        validators=[MinValueValidator(Decimal('0.01'))], 
        verbose_name="Sotilgan miqdor (kg)"
    )
    narx_kg = models.DecimalField(
        max_digits=15, 
        decimal_places=2, 
        default=Decimal('0.00'), 
        validators=[MinValueValidator(Decimal('0'))], 
        verbose_name="Sotilgan narx (so'm/kg)"
    )
    qadoq_turi = models.CharField(max_length=20, choices=QADOQ_CHOICES, default='yashik', verbose_name="Qadoq turi")
    qadoq_soni = models.PositiveIntegerField(default=1, verbose_name="Qadoq soni")
    sotuv_sana = models.DateTimeField(auto_now_add=True, verbose_name="Sotilgan sana")
    eslatma = models.TextField(blank=True, null=True, verbose_name="Eslatma")
    
    class Meta:
        verbose_name = "Uzum sotuvi"
        verbose_name_plural = "Uzum sotuvlari"
        ordering = ['-sotuv_sana']

    def __str__(self):
        return f"{self.uzum_navi.nomi} - {self.sotilgan_miqdor_kg} kg - {self.mijoz_ismi}"

    @property
    def umumiy_summa(self):
        return self.sotilgan_miqdor_kg * self.narx_kg

    @property
    def bogbon_ulushi(self):
        return self.umumiy_summa * (self.bogbon.foiz_ulush / 100)

    @classmethod
    def jami_sotuv_summa(cls):
        """Barcha sotuvlardan tushgan umumiy summa"""
        from decimal import Decimal
        jami = Decimal('0')
        for sotuv in cls.objects.all():
            jami += sotuv.umumiy_summa
        return jami
    
    def save(self, *args, **kwargs):
        from decimal import Decimal
        from django.db.models import F, Sum
        
        qabul = self.uzum_qabul
        
        # Eski qiymat (agar tahrirlanayotgan bo'lsa)
        eski_miqdor = Decimal('0')
        if self.pk:
            try:
                old = UzumSotuv.objects.get(pk=self.pk)
                eski_miqdor = old.sotilgan_miqdor_kg
            except UzumSotuv.DoesNotExist:
                pass
        
        # Jami sotilgan (agar tahrirlansa, eski sotuvni chiqarib hisoblaymiz)
        jami_sotilgan = qabul.sotuvlar.exclude(pk=self.pk if self.pk else None).aggregate(
            jami=Sum('sotilgan_miqdor_kg')
        )['jami'] or Decimal('0')
        
        qolgan_kg = qabul.miqdor_kg - jami_sotilgan
        
        # Tekshirish
        if self.sotilgan_miqdor_kg > qolgan_kg + eski_miqdor:
            raise ValueError(
                f"Yetarlicha uzum yo'q! Qabulda {qolgan_kg + eski_miqdor:.2f} kg bor, "
                f"{self.sotilgan_miqdor_kg:.2f} kg sotilmoqda."
            )
        
        # Sotuvni saqlash
        super().save(*args, **kwargs)
        
        # Qabul va omborxonani yangilash - FAQAT 1 MARTA
        self._yangilash_qabul_va_omborxona()

    def delete(self, *args, **kwargs):
        from decimal import Decimal
        
        qabul = self.uzum_qabul
        eski_xona_pk = qabul.ombor_xona.pk if qabul.ombor_xona else None
        
        super().delete(*args, **kwargs)
        
        qabul.refresh_from_db()
        
        # Agar sotuv o'chirilgach qabul yana "band" bo'lib qolsa (ombor_xona bo'sh bo'lib qolgan bo'lishi mumkin),
        # uni xonaga qaytarish shart emas — chunki miqdor_kg endi hech qachon o'zgarmagan,
        # faqat ombor_xona None qilingan bo'lishi mumkin edi tugagach.
        if eski_xona_pk:
            self._qayta_hisobla_omborxona(eski_xona_pk)
        elif qabul.ombor_xona is None:
            # Agar bu qabul avval "tugagan" deb xonadan chiqarilgan bo'lsa,
            # sotuv o'chirilgach yana joy band qilinishi kerak bo'lishi mumkin -
            # buni qo'lda ombor_xona biriktirib qo'yish administratordan talab qilinadi.
            pass
        
        try:
            reyting, _ = BogbonReyting.objects.get_or_create(bogbon=self.bogbon)
            reyting.yangilash()
        except:
            pass

    def _yangilash_qabul_va_omborxona(self):
        """
        MUHIM: bu yerda endi UzumQabul.miqdor_kg HECH QACHON o'zgartirilmaydi!
        miqdor_kg doim boshlang'ich (qabul qilingan) qiymat bo'lib qoladi.
        Faqat: agar qolgan miqdor tugasa - ombor_xona None qilinadi (joy bo'shatiladi).
        """
        from decimal import Decimal
        from django.db.models import Sum
        
        qabul = self.uzum_qabul
        qabul.refresh_from_db()
        
        jami_sotilgan = qabul.sotuvlar.aggregate(
            jami=Sum('sotilgan_miqdor_kg')
        )['jami'] or Decimal('0')
        
        qolgan_miqdor = qabul.miqdor_kg - jami_sotilgan
        xona_id = qabul.ombor_xona.pk if qabul.ombor_xona else None
        
        if qolgan_miqdor <= Decimal('0.01'):
            # Faqat xonadan chiqaramiz — miqdor_kg ga TEGMAYMIZ
            UzumQabul.objects.filter(pk=qabul.pk).update(ombor_xona=None)
        
        if xona_id:
            self._qayta_hisobla_omborxona(xona_id)

    @staticmethod
    def _qayta_hisobla_omborxona(xona_id):
        """
        Xonadagi band_kg ni har bir qabulning QOLGAN miqdori asosida hisoblaydi.
        """
        from decimal import Decimal
        from django.db.models import Sum
        
        qabullar = UzumQabul.objects.filter(ombor_xona_id=xona_id)
        jami_band = Decimal('0')
        for q in qabullar:
            sotilgan = q.sotuvlar.aggregate(jami=Sum('sotilgan_miqdor_kg'))['jami'] or Decimal('0')
            qolgan = q.miqdor_kg - sotilgan
            if qolgan > Decimal('0'):
                jami_band += qolgan

        OmborXona.objects.filter(pk=xona_id).update(band_kg=jami_band)

# ==================== 8. DORI ====================
class Dori(models.Model):
    barcode = models.CharField(max_length=20, unique=True, blank=True, null=True, verbose_name="Shtrix-kod")
    nomi = models.CharField(max_length=200, unique=True, verbose_name="Dori nomi")
    rasm = models.ImageField(upload_to='dorilar/', blank=True, null=True, verbose_name="Dorining rasmi")
    
    narx = models.DecimalField(max_digits=15, decimal_places=2, default=Decimal('0.00'), verbose_name="Narxi (so'm)")
    narx_birligi = models.CharField(
        max_length=10, 
        choices=[('dona', 'Dona'), ('kg', 'Kilogramm'), ('gram', 'Gram'), ('litr', 'Litr')], 
        default='dona', 
        verbose_name="Narx birligi"
    )
    
    tavsif = models.TextField(blank=True, null=True, verbose_name="Qisqacha ma'lumot")
    qoshilgan_yili = models.DateTimeField(auto_now_add=True, null=True, blank=True, verbose_name="Qo'shilgan yili")
    mavjud = models.BooleanField(default=True, verbose_name="Mavjudligi")
    
    qoshimcha = models.TextField(blank=True, null=True, verbose_name="Qo'shimcha ma'lumot")
    yaratilgan_sana = models.DateTimeField(auto_now_add=True, verbose_name="Yaratilgan sana")
    
    class Meta:
        verbose_name = "Dori"
        verbose_name_plural = "Dorilar"
        ordering = ['nomi']
    
    def __str__(self):
        return f"{self.nomi} - {self.narx} so'm/{self.get_narx_birligi_display()}"


# ==================== 9. DORI SOTUV ====================
class DoriSotuv(models.Model):
    dori = models.ForeignKey(Dori, on_delete=models.CASCADE, related_name='sotuvlar', verbose_name="Dori")
    mijoz_ismi = models.CharField(max_length=200, verbose_name="Mijoz ismi")
    mijoz_telefon = models.CharField(max_length=50, blank=True, null=True, verbose_name="Telefon raqam")
    
    miqdor = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))], verbose_name="Miqdori")
    birlik = models.CharField(
        max_length=10,
        choices=[('dona', 'Dona'), ('kg', 'Kilogramm'), ('gram', 'Gram'), ('litr', 'Litr')],
        default='dona',
        verbose_name="Birlik"
    )
    
    narx = models.DecimalField(max_digits=15, decimal_places=2, default=Decimal('0.00'), verbose_name="Sotilgan narx")
    umumiy_summa = models.DecimalField(max_digits=15, decimal_places=2, default=Decimal('0.00'), verbose_name="Umumiy summa")
    
    sotuv_sana = models.DateTimeField(auto_now_add=True, verbose_name="Sotilgan sana")
    eslatma = models.TextField(blank=True, null=True, verbose_name="Eslatma")
    
    class Meta:
        verbose_name = "Dori sotuvi"
        verbose_name_plural = "Dori sotuvlari"
        ordering = ['-sotuv_sana']
    
    def __str__(self):
        return f"{self.dori.nomi} - {self.miqdor} {self.birlik} - {self.mijoz_ismi}"
    
    def save(self, *args, **kwargs):
        self.umumiy_summa = self.miqdor * self.narx
        super().save(*args, **kwargs)


# ==================== 10. TRANSPORT ====================
class Transport(models.Model):
    TUR_CHOICES = [
        ('traktor', 'Traktor'),
        ('moshina', 'Moshina'),
        ('kombayn', 'Kombayn'),
        ('pritsep', 'Pritsep'),
        ('boshqa', 'Boshqa'),
    ]
    
    turi = models.CharField(max_length=20, choices=TUR_CHOICES, default='traktor', verbose_name="Texnika turi")
    nomi = models.CharField(max_length=200, verbose_name="Texnika nomi")
    model = models.CharField(max_length=100, blank=True, null=True, verbose_name="Model")
    yili = models.PositiveIntegerField(
        validators=[MinValueValidator(1900), MaxValueValidator(2026)],
        null=True, blank=True,
        verbose_name="Ishlab chiqarilgan yili"
    )
    rasm = models.ImageField(upload_to='transport/', blank=True, null=True, verbose_name="Rasmi")
    malumot = models.TextField(blank=True, null=True, verbose_name="Qo'shimcha ma'lumot")
    
    sotib_olingan_sana = models.DateField(null=True, blank=True, verbose_name="Sotib olingan sana")
    narx = models.DecimalField(max_digits=15, decimal_places=2, default=Decimal('0.00'), verbose_name="Sotib olish narxi (so'm)")
    
    aktiv = models.BooleanField(default=True, verbose_name="Aktiv / Ishda")
    yaratilgan_sana = models.DateTimeField(auto_now_add=True, verbose_name="Yaratilgan sana")
    
    class Meta:
        verbose_name = "Transport"
        verbose_name_plural = "Transportlar"
        ordering = ['-yaratilgan_sana']
    
    def __str__(self):
        return f"{self.get_turi_display()} - {self.nomi} ({self.model})" if self.model else f"{self.get_turi_display()} - {self.nomi}"


# ==================== 11. MEDIA ====================
class MediaRasm(models.Model):
    nomi = models.CharField(max_length=200, verbose_name="Rasm nomi")
    rasm = models.ImageField(upload_to='media/rasmlar/', verbose_name="Rasm")
    tavsif = models.TextField(blank=True, null=True, verbose_name="Tavsif")
    
    yuklangan_sana = models.DateTimeField(auto_now_add=True, verbose_name="Yuklangan sana")
    yuklovchi = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Yuklovchi")
    
    likes = models.PositiveIntegerField(default=0, verbose_name="Likes")
    dislikes = models.PositiveIntegerField(default=0, verbose_name="Dislikes")
    
    class Meta:
        verbose_name = "Rasm"
        verbose_name_plural = "Rasmlar"
        ordering = ['-yuklangan_sana']
    
    def __str__(self):
        return self.nomi


class MediaVideo(models.Model):
    nomi = models.CharField(max_length=200, verbose_name="Video nomi")
    video = models.FileField(upload_to='media/videolar/', verbose_name="Video fayl")
    tavsif = models.TextField(blank=True, null=True, verbose_name="Tavsif")
    
    yuklangan_sana = models.DateTimeField(auto_now_add=True, verbose_name="Yuklangan sana")
    yuklovchi = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Yuklovchi")
    
    likes = models.PositiveIntegerField(default=0, verbose_name="Likes")
    dislikes = models.PositiveIntegerField(default=0, verbose_name="Dislikes")
    
    class Meta:
        verbose_name = "Video"
        verbose_name_plural = "Videolar"
        ordering = ['-yuklangan_sana']
    
    def __str__(self):
        return self.nomi


class RasmComment(models.Model):
    rasm = models.ForeignKey(MediaRasm, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    text = models.TextField(verbose_name="Izoh")
    yaratilgan_sana = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-yaratilgan_sana']
    
    def __str__(self):
        return f"{self.user.username} - {self.rasm.nomi}"


class VideoComment(models.Model):
    video = models.ForeignKey(MediaVideo, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    text = models.TextField(verbose_name="Izoh")
    yaratilgan_sana = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-yaratilgan_sana']
    
    def __str__(self):
        return f"{self.user.username} - {self.video.nomi}"


class RasmLike(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    rasm = models.ForeignKey(MediaRasm, on_delete=models.CASCADE, related_name='likes_users')
    like = models.BooleanField(default=True)
    yaratilgan_sana = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('user', 'rasm')


class VideoLike(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    video = models.ForeignKey(MediaVideo, on_delete=models.CASCADE, related_name='likes_users')
    like = models.BooleanField(default=True)
    yaratilgan_sana = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('user', 'video')


# ==================== 12. PAMPERS (YUK) OMBORI ====================
class YukOmbori(models.Model):
    kelgan_sana = models.DateTimeField(auto_now_add=True)
    kelgan_miqdor = models.PositiveIntegerField()
    kim_olib_keldi = models.CharField(max_length=200)
    telefon = models.CharField(max_length=20, blank=True, null=True)
    izoh = models.TextField(blank=True, null=True)
    sotilgan_miqdor = models.PositiveIntegerField(default=0)
    qolgan_miqdor = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['-kelgan_sana']
        verbose_name = "Yuk ombori"
        verbose_name_plural = "Yuk omborlari"
    
    def __str__(self):
        return f"{self.kim_olib_keldi} - {self.kelgan_miqdor} dona"
    
    def save(self, *args, **kwargs):
        self.qolgan_miqdor = self.kelgan_miqdor - self.sotilgan_miqdor
        if self.qolgan_miqdor < 0:
            self.qolgan_miqdor = 0
        super().save(*args, **kwargs)


class YukSotuv(models.Model):
    VALYUTA_CHOICES = [
        ('uzs', "So'm (UZS)"),
        ('usd', "Dollar (USD)"),
    ]
    
    yuk = models.ForeignKey(YukOmbori, on_delete=models.CASCADE, related_name='sotuvlar')
    mijoz_ismi = models.CharField(max_length=200)
    mijoz_telefon = models.CharField(max_length=20, blank=True, null=True)
    sotilgan_miqdor = models.PositiveIntegerField()
    narx = models.DecimalField(max_digits=15, decimal_places=2, default=0, blank=True, null=True)
    valyuta = models.CharField(max_length=3, choices=VALYUTA_CHOICES, default='uzs')
    umumiy_summa = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    sotuv_sana = models.DateTimeField(auto_now_add=True)
    izoh = models.TextField(blank=True, null=True)
    
    class Meta:
        ordering = ['-sotuv_sana']
        verbose_name = "Yuk sotuvi"
        verbose_name_plural = "Yuk sotuvlari"
    
    def __str__(self):
        return f"{self.mijoz_ismi} - {self.sotilgan_miqdor} dona"
    
    def save(self, *args, **kwargs):
        if self.narx and self.narx > 0:
            self.umumiy_summa = self.sotilgan_miqdor * self.narx
        else:
            self.umumiy_summa = 0
        
        yuk = self.yuk
        yuk.sotilgan_miqdor += self.sotilgan_miqdor
        yuk.qolgan_miqdor = yuk.kelgan_miqdor - yuk.sotilgan_miqdor
        if yuk.qolgan_miqdor < 0:
            yuk.qolgan_miqdor = 0
        yuk.save()
        
        super().save(*args, **kwargs)


# ==================== 13. YIL STATISTIKASI ====================
class YilStatistikasi(models.Model):
    yil = models.PositiveIntegerField(unique=True, verbose_name="Yil")
    
    jami_kelgan = models.PositiveIntegerField(default=0, verbose_name="Jami kelgan")
    jami_sotilgan = models.PositiveIntegerField(default=0, verbose_name="Jami sotilgan")
    jami_qolgan = models.PositiveIntegerField(default=0, verbose_name="Jami qolgan")
    jami_summa_uzs = models.DecimalField(max_digits=15, decimal_places=2, default=0, verbose_name="Jami summa (UZS)")
    jami_summa_usd = models.DecimalField(max_digits=15, decimal_places=2, default=0, verbose_name="Jami summa (USD)")
    
    yaratilgan_sana = models.DateTimeField(auto_now_add=True, verbose_name="Yaratilgan sana")
    yangilangan_sana = models.DateTimeField(auto_now=True, verbose_name="Yangilangan sana")
    yopilgan_sana = models.DateTimeField(null=True, blank=True, verbose_name="Yopilgan sana")
    
    is_active = models.BooleanField(default=True, verbose_name="Faolmi?")
    izoh = models.TextField(blank=True, null=True, verbose_name="Izoh")
    
    class Meta:
        verbose_name = "Yil statistikasi"
        verbose_name_plural = "Yil statistikalari"
        ordering = ['-yil']
    
    def __str__(self):
        return f"{self.yil} - yil"
    
    def yangilash(self):
        from django.db.models import Sum
        from datetime import datetime
        
        yuklar = YukOmbori.objects.filter(kelgan_sana__year=self.yil)
        sotuvlar = YukSotuv.objects.filter(sotuv_sana__year=self.yil)
        
        self.jami_kelgan = yuklar.aggregate(Sum('kelgan_miqdor'))['kelgan_miqdor__sum'] or 0
        self.jami_sotilgan = sotuvlar.aggregate(Sum('sotilgan_miqdor'))['sotilgan_miqdor__sum'] or 0
        self.jami_qolgan = self.jami_kelgan - self.jami_sotilgan
        
        uzs_sotuvlar = sotuvlar.filter(valyuta='uzs')
        self.jami_summa_uzs = uzs_sotuvlar.aggregate(Sum('umumiy_summa'))['umumiy_summa__sum'] or 0
        
        usd_sotuvlar = sotuvlar.filter(valyuta='usd')
        self.jami_summa_usd = usd_sotuvlar.aggregate(Sum('umumiy_summa'))['umumiy_summa__sum'] or 0
        
        self.save()
    
    @classmethod
    def get_or_create_year(cls, year):
        obj, created = cls.objects.get_or_create(yil=year)
        if created:
            obj.save()
        return obj
    
    @classmethod
    def get_current_year(cls):
        from django.utils import timezone
        current_year = timezone.now().year
        return cls.get_or_create_year(current_year)
    

# ==================== BOSHLIQ CHIQIMLARI ====================
class BoshliqChiqim(models.Model):
    VALYUTA_CHOICES = [
        ('uzs', "So'm (UZS)"),
        ('usd', "Dollar (USD)"),
    ]
    
    boshliq = models.ForeignKey(
        'Boshliq',
        on_delete=models.CASCADE,
        related_name='chiqimlar',
        verbose_name="Boshliq"
    )
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='chiqimlar',
        verbose_name="Profil egasi"
    )
    
    kimga = models.CharField(max_length=200, verbose_name="Kimga berildi")
    nima_uchun = models.TextField(verbose_name="Nima uchun (mavzu)")
    summa = models.DecimalField(max_digits=15, decimal_places=2, default=Decimal('0.00'), validators=[MinValueValidator(Decimal('0'))], verbose_name="Summa")
    valyuta = models.CharField(max_length=3, choices=VALYUTA_CHOICES, default='uzs', verbose_name="Valyuta")
    qarz = models.BooleanField(default=False, verbose_name="Qarzmi?")
    qaytarilgan = models.BooleanField(default=False, verbose_name="Qaytarilganmi?")
    qaytarilgan_sana = models.DateTimeField(null=True, blank=True, verbose_name="Qaytarilgan sana")
    chiqim_sana = models.DateTimeField(auto_now_add=True, verbose_name="Chiqim sanasi")
    eslatma = models.TextField(blank=True, null=True, verbose_name="Eslatma")
    
    @property
    def kimga_display(self):
        """Faqat o'z qarzlari uchun kimga ko'rsatiladi"""
        return self.kimga

    class Meta:
        verbose_name = "Boshliq chiqimi"
        verbose_name_plural = "Boshliq chiqimlari"
        ordering = ['-chiqim_sana']

# ==================== BOSHLIQ CHIQIM STATISTIKASI ====================
class BoshliqChiqimStatistikasi(models.Model):
    """Har bir boshliq uchun chiqim statistikasi"""
    
    boshliq = models.OneToOneField(
        'Boshliq',
        on_delete=models.CASCADE,
        related_name='chiqim_statistika',
        verbose_name="Boshliq"
    )
    
    jami_chiqim_uzs = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=Decimal('0.00'),
        verbose_name="Jami chiqim (UZS)"
    )
    
    jami_chiqim_usd = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=Decimal('0.00'),
        verbose_name="Jami chiqim (USD)"
    )
    
    jami_qarz_uzs = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=Decimal('0.00'),
        verbose_name="Jami qarz (UZS)"
    )
    
    jami_qarz_usd = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=Decimal('0.00'),
        verbose_name="Jami qarz (USD)"
    )
    
    yangilangan_sana = models.DateTimeField(auto_now=True, verbose_name="Yangilangan sana")
    
    class Meta:
        verbose_name = "Boshliq chiqim statistikasi"
        verbose_name_plural = "Boshliq chiqim statistikasi"
    
    def __str__(self):
        return f"{self.boshliq.ism} - Chiqim statistikasi"
    
    def yangilash(self):
        """Statistikani yangilash"""
        from decimal import Decimal
        from django.db.models import Sum, Q
        
        chiqimlar = self.boshliq.chiqimlar.all()
        
        # Jami chiqimlar (qaytarilganlar hisobga olinmaydi)
        jami_uzs = chiqimlar.filter(
            valyuta='uzs',
            qaytarilgan=False
        ).aggregate(jami=Sum('summa'))['jami'] or Decimal('0')
        
        jami_usd = chiqimlar.filter(
            valyuta='usd',
            qaytarilgan=False
        ).aggregate(jami=Sum('summa'))['jami'] or Decimal('0')
        
        self.jami_chiqim_uzs = jami_uzs
        self.jami_chiqim_usd = jami_usd
        
        # Jami qarzlar (qaytarilmagan qarzlar)
        qarz_uzs = chiqimlar.filter(
            valyuta='uzs',
            qarz=True,
            qaytarilgan=False
        ).aggregate(jami=Sum('summa'))['jami'] or Decimal('0')
        
        qarz_usd = chiqimlar.filter(
            valyuta='usd',
            qarz=True,
            qaytarilgan=False
        ).aggregate(jami=Sum('summa'))['jami'] or Decimal('0')
        
        self.jami_qarz_uzs = qarz_uzs
        self.jami_qarz_usd = qarz_usd
        
        self.save()

# ==================== BOG`BON CHIQIM STATISTIKASI ====================
class BogbonChiqimStatistikasi(models.Model):
    """Har bir bog'bon uchun chiqim va sotuv statistikasi"""
    
    bogbon = models.OneToOneField(
        'Bogbon',
        on_delete=models.CASCADE,
        related_name='chiqim_statistika',
        verbose_name="Bog'bon"
    )
    
    jami_sotuv_uzs = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=Decimal('0.00'),
        verbose_name="Jami sotuv (UZS)"
    )
    
    jami_sotuv_usd = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=Decimal('0.00'),
        verbose_name="Jami sotuv (USD)"
    )
    
    jami_chiqim_uzs = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=Decimal('0.00'),
        verbose_name="Jami chiqim (UZS)"
    )
    
    jami_chiqim_usd = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=Decimal('0.00'),
        verbose_name="Jami chiqim (USD)"
    )
    
    jami_qarz_uzs = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=Decimal('0.00'),
        verbose_name="Jami qarz (UZS)"
    )
    
    jami_qarz_usd = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=Decimal('0.00'),
        verbose_name="Jami qarz (USD)"
    )
    
    sof_foyda_uzs = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=Decimal('0.00'),
        verbose_name="Sof foyda (UZS)"
    )
    
    sof_foyda_usd = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=Decimal('0.00'),
        verbose_name="Sof foyda (USD)"
    )
    
    yangilangan_sana = models.DateTimeField(auto_now=True, verbose_name="Yangilangan sana")
    
    class Meta:
        verbose_name = "Bog'bon chiqim statistikasi"
        verbose_name_plural = "Bog'bon chiqim statistikalari"
    
    def __str__(self):
        return f"{self.bogbon.toliq_ism} - Statistika"
    
    def yangilash(self):
        """Statistikani yangilash"""
        from decimal import Decimal
        from django.db.models import Sum
        
        bogbon = self.bogbon
        
        # ===== 1. SOTUVLAR =====
        sotuvlar = UzumSotuv.objects.filter(bogbon=bogbon)
        
        # TO'G'RI: property emas, fieldlar bo'yicha hisoblaymiz
        jami_sotuv_uzs = Decimal('0')
        for sotuv in sotuvlar:
            jami_sotuv_uzs += sotuv.umumiy_summa  # property ishlatiladi
        
        self.jami_sotuv_uzs = jami_sotuv_uzs
        self.jami_sotuv_usd = Decimal('0')
        
        # ===== 2. CHIQIMLAR =====
        chiqimlar = BoshliqChiqim.objects.filter(
            kimga__icontains=bogbon.toliq_ism,
            qarz=False,  # faqat chiqim
            qaytarilgan=False
        )
        
        jami_chiqim_uzs = chiqimlar.filter(
            valyuta='uzs'
        ).aggregate(jami=Sum('summa'))['jami'] or Decimal('0')
        
        jami_chiqim_usd = chiqimlar.filter(
            valyuta='usd'
        ).aggregate(jami=Sum('summa'))['jami'] or Decimal('0')
        
        self.jami_chiqim_uzs = jami_chiqim_uzs
        self.jami_chiqim_usd = jami_chiqim_usd
        
        # ===== 3. QARZLAR =====
        qarzlar = BoshliqChiqim.objects.filter(
            kimga__icontains=bogbon.toliq_ism,
            qarz=True,
            qaytarilgan=False
        )
        
        jami_qarz_uzs = qarzlar.filter(
            valyuta='uzs'
        ).aggregate(jami=Sum('summa'))['jami'] or Decimal('0')
        
        jami_qarz_usd = qarzlar.filter(
            valyuta='usd'
        ).aggregate(jami=Sum('summa'))['jami'] or Decimal('0')
        
        self.jami_qarz_uzs = jami_qarz_uzs
        self.jami_qarz_usd = jami_qarz_usd
        
        # ===== 4. SOF FOYDA =====
        self.sof_foyda_uzs = self.jami_sotuv_uzs - self.jami_chiqim_uzs - self.jami_qarz_uzs
        self.sof_foyda_usd = self.jami_sotuv_usd - self.jami_chiqim_usd - self.jami_qarz_usd
        
        self.save()


# ------------------------------------------------------------------------

class KarzinkaTuri(models.Model):
    """Karzinka yoki yashik turlari"""
    TUR_CHOICES = [
        ('karzinka', '🧺 Karzinka'),
        ('yashik', '📦 Yashik'),
    ]
    
    tur = models.CharField(max_length=20, choices=TUR_CHOICES, default='karzinka', verbose_name="Tur")
    nomi = models.CharField(max_length=100, verbose_name="Nomi")
    razmer = models.CharField(max_length=10, verbose_name="Razmer (10, 11, 12, 13, 14...)")
    vazn_kg = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=Decimal('0.50'),
        validators=[MinValueValidator(Decimal('0.01'))],
        verbose_name="Bir dona vazni (kg)"
    )
    tavsif = models.TextField(blank=True, null=True, verbose_name="Tavsif")
    aktiv = models.BooleanField(default=True, verbose_name="Aktiv")
    
    class Meta:
        verbose_name = "Karzinka/Yashik turi"
        verbose_name_plural = "Karzinka/Yashik turlari"
        ordering = ['tur', 'razmer']
    
    def __str__(self):
        return f"{self.get_tur_display()} {self.razmer} - {self.nomi} ({self.vazn_kg} kg)"
    
    @property
    def tur_belgisi(self):
        return '🧺' if self.tur == 'karzinka' else '📦'


class KarzinkaOmbori(models.Model):
    """Karzinka va yashik ombori"""
    kelgan_sana = models.DateTimeField(auto_now_add=True, verbose_name="Kelgan sana")
    karzinka_turi = models.ForeignKey(
        KarzinkaTuri,
        on_delete=models.CASCADE,
        related_name='omborlar',
        verbose_name="Karzinka/Yashik turi"
    )
    kelgan_miqdor = models.PositiveIntegerField(default=0, verbose_name="Kelgan miqdor (dona)")
    sotilgan_miqdor = models.PositiveIntegerField(default=0, verbose_name="Sotilgan miqdor (dona)")
    qolgan_miqdor = models.PositiveIntegerField(default=0, verbose_name="Qolgan miqdor (dona)")
    kim_olib_keldi = models.CharField(max_length=200, blank=True, null=True, verbose_name="Kim olib keldi")
    telefon = models.CharField(max_length=20, blank=True, null=True, verbose_name="Telefon")
    narx = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=Decimal('0.00'),
        verbose_name="Narxi (so'm)"
    )
    izoh = models.TextField(blank=True, null=True, verbose_name="Izoh")
    is_active = models.BooleanField(default=True, verbose_name="Faolmi?")
    
    class Meta:
        verbose_name = "Karzinka/Yashik ombori"
        verbose_name_plural = "Karzinka/Yashik omborlari"
        ordering = ['-kelgan_sana']
    
    def __str__(self):
        return f"{self.karzinka_turi} - {self.kelgan_miqdor} dona"
    
    @property
    def umumiy_vazn_kg(self):
        return self.kelgan_miqdor * self.karzinka_turi.vazn_kg
    
    @property
    def qolgan_vazn_kg(self):
        return self.qolgan_miqdor * self.karzinka_turi.vazn_kg
    
    @property
    def sotilgan_vazn_kg(self):
        return self.sotilgan_miqdor * self.karzinka_turi.vazn_kg
    
    def save(self, *args, **kwargs):
        self.qolgan_miqdor = self.kelgan_miqdor - self.sotilgan_miqdor
        if self.qolgan_miqdor < 0:
            self.qolgan_miqdor = 0
        super().save(*args, **kwargs)


class KarzinkaSotuv(models.Model):
    """Karzinka/Yashik sotuvi (bog'bonlarga berish)"""
    karzinka_ombor = models.ForeignKey(
        KarzinkaOmbori,
        on_delete=models.CASCADE,
        related_name='sotuvlar',
        verbose_name="Karzinka/Yashik ombori"
    )
    karzinka_turi = models.ForeignKey(
        KarzinkaTuri,
        on_delete=models.CASCADE,
        related_name='sotuvlar',
        verbose_name="Karzinka/Yashik turi"
    )
    
    bogbon = models.ForeignKey(
        'Bogbon',
        on_delete=models.CASCADE,
        related_name='karzinka_sotuvlar',
        verbose_name="Bog'bon"
    )
    
    boshliq = models.ForeignKey(
        'Boshliq',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='karzinka_sotuvlar',
        verbose_name="Boshliq"
    )
    
    sotilgan_miqdor = models.PositiveIntegerField(verbose_name="Berilgan miqdor (dona)")
    vazn_kg = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00'),
        verbose_name="Jami vazn (kg)"
    )
    narx = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=Decimal('0.00'),
        verbose_name="Narxi (so'm)"
    )
    umumiy_summa = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        default=Decimal('0.00'),
        verbose_name="Umumiy summa"
    )
    qaytarilgan = models.BooleanField(default=False, verbose_name="Qaytarilganmi?")
    qaytarilgan_sana = models.DateTimeField(null=True, blank=True, verbose_name="Qaytarilgan sana")
    sotuv_sana = models.DateTimeField(auto_now_add=True, verbose_name="Berilgan sana")
    izoh = models.TextField(blank=True, null=True, verbose_name="Eslatma")
    
    class Meta:
        verbose_name = "Karzinka/Yashik sotuvi"
        verbose_name_plural = "Karzinka/Yashik sotuvlari"
        ordering = ['-sotuv_sana']
    
    def __str__(self):
        return f"{self.bogbon.toliq_ism} - {self.sotilgan_miqdor} dona"
    
    def save(self, *args, **kwargs):
        self.vazn_kg = self.sotilgan_miqdor * self.karzinka_turi.vazn_kg
        self.umumiy_summa = self.sotilgan_miqdor * self.narx
        super().save(*args, **kwargs)
        
        ombor = self.karzinka_ombor
        ombor.sotilgan_miqdor += self.sotilgan_miqdor
        ombor.qolgan_miqdor = ombor.kelgan_miqdor - ombor.sotilgan_miqdor
        if ombor.qolgan_miqdor < 0:
            ombor.qolgan_miqdor = 0
        ombor.save()
    
    def delete(self, *args, **kwargs):
        ombor = self.karzinka_ombor
        ombor.sotilgan_miqdor -= self.sotilgan_miqdor
        ombor.qolgan_miqdor = ombor.kelgan_miqdor - ombor.sotilgan_miqdor
        if ombor.qolgan_miqdor < 0:
            ombor.qolgan_miqdor = 0
        ombor.save()
        super().delete(*args, **kwargs)
        
