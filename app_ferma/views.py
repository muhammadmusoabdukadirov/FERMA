from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Sum, Q, F
from .models import (
    Bogbon, UzumNavi, UzumQabul, OmborXona, BogbonReyting, UzumSotuv, 
    Dori, DoriSotuv, Transport, MediaRasm, MediaVideo, VideoComment, 
    RasmComment, RasmLike, VideoLike, YukOmbori, YukSotuv, YilStatistikasi, Boshliq,
    BoshliqChiqimStatistikasi, BoshliqChiqim, BogbonChiqimStatistikasi, KarzinkaTuri, 
    KarzinkaOmbori, KarzinkaSotuv
)
from .forms import (
    BogbonForm, UzumQabulForm, UzumSotuvForm, DoriForm, DoriSotuvForm, 
    TransportForm, MediaRasmForm, MediaVideoForm
)
from decimal import Decimal, InvalidOperation
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.admin.views.decorators import staff_member_required
import json
from django.contrib.auth.decorators import login_required

# ==================== BOSH SAHIFA ====================

@login_required
def bosh_ferma(request):
    return render(request, "app_ferma/index.html")


# ==================== BOG'BONLAR ====================

@login_required
def bogbonlar_royxati(request):
    """Barcha bog'bonlar ro'yxati + reyting ma'lumotlari"""
    try:
        bogbonlar = Bogbon.objects.all()
        aktiv_bogbonlar = Bogbon.objects.filter(aktiv=True).count()
        noaktiv_bogbonlar = Bogbon.objects.filter(aktiv=False).count()
        
        umumiy_maydon = Decimal('0')
        umumiy_hosil = Decimal('0')
        
        for bogbon in bogbonlar:
            try:
                umumiy_maydon += bogbon.maydon_gektarda
            except:
                umumiy_maydon += Decimal('0')
            
            try:
                reyting = BogbonReyting.objects.filter(bogbon=bogbon).first()
                if reyting:
                    bogbon.jami_tonna = reyting.umumiy_tonna or Decimal('0')
                    bogbon.oylik_tonna = reyting.oylik_tonna or Decimal('0')
                    bogbon.ortalama_sifat = reyting.ortalama_sifat or Decimal('0')
                    bogbon.reyting_ball = reyting.reyting_ball or Decimal('0')
                    bogbon.umumiy_daromad = reyting.umumiy_summa or Decimal('0')
                    umumiy_hosil += reyting.umumiy_tonna or Decimal('0')
                else:
                    bogbon.jami_tonna = Decimal('0')
                    bogbon.oylik_tonna = Decimal('0')
                    bogbon.ortalama_sifat = Decimal('0')
                    bogbon.reyting_ball = Decimal('0')
                    bogbon.umumiy_daromad = Decimal('0')
            except Exception as e:
                bogbon.jami_tonna = Decimal('0')
                bogbon.oylik_tonna = Decimal('0')
                bogbon.ortalama_sifat = Decimal('0')
                bogbon.reyting_ball = Decimal('0')
                bogbon.umumiy_daromad = Decimal('0')
        
        context = {
            'bogbonlar': bogbonlar,
            'aktiv_bogbonlar': aktiv_bogbonlar,
            'noaktiv_bogbonlar': noaktiv_bogbonlar,
            'umumiy_maydon': umumiy_maydon,
            'umumiy_hosil': umumiy_hosil,
        }
        return render(request, 'app_ferma/dehqonlar/bogbonlar.html', context)
        
    except Exception as e:
        messages.error(request, f"Xatolik yuz berdi: {str(e)}")
        return render(request, 'app_ferma/dehqonlar/bogbonlar.html', {'bogbonlar': []})


@staff_member_required
def bogbon_qoshish(request):
    """Bog'bon qo'shish - Boshliq qo'shilgan"""
    if request.method == 'POST':
        form = BogbonForm(request.POST)
        if form.is_valid():
            try:
                bogbon = form.save(commit=False)
                
                boshliq_id = request.POST.get('boshliq')
                if boshliq_id:
                    try:
                        boshliq = Boshliq.objects.get(id=boshliq_id)
                        bogbon.boshliq = boshliq
                    except Boshliq.DoesNotExist:
                        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                            return JsonResponse({'success': False, 'error': 'Tanlangan boshliq topilmadi!'})
                        messages.error(request, 'Tanlangan boshliq topilmadi!')
                        return redirect('bogbon_qoshish')
                else:
                    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                        return JsonResponse({'success': False, 'error': 'Iltimos, boshliqni tanlang!'})
                    messages.error(request, 'Iltimos, boshliqni tanlang!')
                    return redirect('bogbon_qoshish')
                
                bogbon.save()
                form.save_m2m()
                
                success_msg = f"{bogbon.toliq_ism} muvaffaqiyatli qo'shildi! Boshliq: {bogbon.boshliq}"
                
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'success': True, 'message': success_msg})
                
                messages.success(request, success_msg)
                return redirect('bogbonlar_royxati')
                
            except Exception as e:
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'success': False, 'error': str(e)})
                messages.error(request, f"Xatolik: {str(e)}")
        else:
            errors_dict = {}
            for field, errors in form.errors.items():
                errors_dict[field] = list(errors)
            
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'errors': errors_dict, 'error': 'Forma to\'ldirishda xatolik bor!'})
            
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = BogbonForm()
    
    boshliqlar = Boshliq.objects.all().order_by('ism')
    
    return render(request, 'app_ferma/dehqonlar/bogbon_form.html', {
        'form': form,
        'title': 'Yangi bog\'bon qo\'shish',
        'boshliqlar': boshliqlar,
    })


@staff_member_required
def bogbon_tahrirlash(request, pk):
    """Bog'bon ma'lumotlarini tahrirlash - Boshliq qo'shilgan"""
    bogbon = get_object_or_404(Bogbon, id=pk)
    
    if request.method == 'POST':
        form = BogbonForm(request.POST, instance=bogbon)
        if form.is_valid():
            try:
                bogbon = form.save(commit=False)
                
                boshliq_id = request.POST.get('boshliq')
                if boshliq_id:
                    try:
                        boshliq = Boshliq.objects.get(id=boshliq_id)
                        bogbon.boshliq = boshliq
                    except Boshliq.DoesNotExist:
                        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                            return JsonResponse({'success': False, 'error': 'Tanlangan boshliq topilmadi!'})
                        messages.error(request, 'Tanlangan boshliq topilmadi!')
                        return redirect('bogbon_tahrirlash', pk=pk)
                else:
                    bogbon.boshliq = None
                
                bogbon.save()
                form.save_m2m()
                
                success_msg = f"{bogbon.toliq_ism} muvaffaqiyatli yangilandi!"
                
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'success': True, 'message': success_msg})
                
                messages.success(request, success_msg)
                return redirect('bogbonlar_royxati')
                
            except Exception as e:
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'success': False, 'error': str(e)})
                messages.error(request, f"Xatolik: {str(e)}")
        else:
            errors_dict = {}
            for field, errors in form.errors.items():
                errors_dict[field] = list(errors)
            
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'errors': errors_dict, 'error': 'Forma to\'ldirishda xatolik bor!'})
            
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = BogbonForm(instance=bogbon)
    
    boshliqlar = Boshliq.objects.all().order_by('ism')
    tanlangan_boshliq_id = bogbon.boshliq.id if bogbon.boshliq else None
    
    return render(request, 'app_ferma/dehqonlar/bogbon_taxrirlash.html', {
        'form': form,
        'bogbon': bogbon,
        'title': f'{bogbon.toliq_ism} - Tahrirlash',
        'boshliqlar': boshliqlar,
        'tanlangan_boshliq_id': tanlangan_boshliq_id,
    })


@staff_member_required
def bogbon_ochirish(request, pk):
    """Bog'bonni o'chirish"""
    bogbon = get_object_or_404(Bogbon, id=pk)
    
    if request.method == 'POST':
        try:
            name = bogbon.toliq_ism
            bogbon.delete()
            messages.success(request, f"✅ {name} muvaffaqiyatli o'chirildi!")
        except Exception as e:
            messages.error(request, f"❌ Xatolik: {str(e)}")
        return redirect('bogbonlar_royxati')
    
    return redirect('bogbonlar_royxati')


# ==================== REYTING ====================

@login_required
def reyting_royxati(request):
    """Reyting sahifasi - bog'bonlar reytingi"""
    bogbonlar = Bogbon.objects.all()
    aktiv_bogbonlar = Bogbon.objects.filter(aktiv=True).count()
    umumiy_maydon = Decimal('0')
    umumiy_hosil = Decimal('0')
    
    for bogbon in bogbonlar:
        try:
            umumiy_maydon += bogbon.maydon_gektarda
        except:
            pass
        
        try:
            reyting, created = BogbonReyting.objects.get_or_create(bogbon=bogbon)
            reyting.yangilash()
            bogbon.jami_tonna = reyting.umumiy_tonna
            bogbon.oylik_tonna = reyting.oylik_tonna
            bogbon.ortalama_sifat = reyting.ortalama_sifat
            bogbon.reyting_ball = reyting.reyting_ball
            bogbon.umumiy_daromad = reyting.umumiy_summa
            umumiy_hosil += reyting.umumiy_tonna
        except:
            bogbon.jami_tonna = 0
            bogbon.oylik_tonna = 0
            bogbon.ortalama_sifat = 0
            bogbon.reyting_ball = 0
            bogbon.umumiy_daromad = 0
    
    context = {
        'bogbonlar': bogbonlar,
        'aktiv_bogbonlar': aktiv_bogbonlar,
        'umumiy_maydon': umumiy_maydon,
        'umumiy_hosil': umumiy_hosil,
    }
    return render(request, 'app_ferma/dehqonlar/bogbonlar.html', context)


@login_required
def reyting_leaderboard(request):
    """Leaderboard - faqat ism va ball"""
    bogbonlar = Bogbon.objects.filter(aktiv=True)
    
    reytinglar = []
    for bogbon in bogbonlar:
        try:
            reyting, _ = BogbonReyting.objects.get_or_create(bogbon=bogbon)
            reyting.yangilash()
            
            ball = float(reyting.reyting_ball) if reyting.reyting_ball else 0.0
            
            reytinglar.append({
                'id': bogbon.id,
                'ism': bogbon.toliq_ism,
                'ball': ball,
                'aktiv': bogbon.aktiv,
            })
        except Exception as e:
            print(f"Xatolik {bogbon.toliq_ism}: {e}")
            reytinglar.append({
                'id': bogbon.id,
                'ism': bogbon.toliq_ism,
                'ball': 0.0,
                'aktiv': bogbon.aktiv,
            })
    
    reytinglar.sort(key=lambda x: x['ball'], reverse=True)
    
    context = {
        'reytinglar': reytinglar,
    }
    return render(request, 'app_ferma/reyting_leaderboard.html', context)


# ==================== OMBORXONA VA UZUM QABUL ====================

@staff_member_required
def omborxona_holati(request):
    """Omborxona holati - KG da"""
    omborxonalar = OmborXona.objects.all().order_by('xona_raqami')
    navlar = UzumNavi.objects.all().order_by('nomi')
    boshliqlar = Boshliq.objects.all().order_by('ism')
    qabullar = UzumQabul.objects.all().order_by('-qabul_sana')[:20]
    
    for xona in omborxonalar:
        bogbonlar_soni = UzumQabul.objects.filter(
            ombor_xona=xona, 
            miqdor_kg__gt=0
        ).values('bogbon').distinct().count()
        xona.bogbonlar_soni = bogbonlar_soni
    
    umumiy_sigim_kg = omborxonalar.aggregate(Sum('sigim_kg'))['sigim_kg__sum'] or 0
    umumiy_band_kg = omborxonalar.aggregate(Sum('band_kg'))['band_kg__sum'] or 0
    
    context = {
        'omborxonalar': omborxonalar,
        'navlar': navlar,
        'boshliqlar': boshliqlar,
        'qabullar': qabullar,
        'umumiy_sigim_kg': umumiy_sigim_kg,
        'umumiy_band_kg': umumiy_band_kg,
        'jami_qabul_kg': qabullar.aggregate(Sum('miqdor_kg'))['miqdor_kg__sum'] or 0,
        'umumiy_sigim': umumiy_sigim_kg / 1000,
        'umumiy_band': umumiy_band_kg / 1000,
    }
    return render(request, 'app_ferma/omborxona/omborxona.html', context)


@staff_member_required
def uzum_qabul_qilish(request):
    """Uzum qabul qilish - KG da"""
    if request.method == 'POST':
        form = UzumQabulForm(request.POST)
        if form.is_valid():
            try:
                qabul = form.save(commit=False)
                
                boshliq_id = request.POST.get('boshliq')
                if boshliq_id:
                    try:
                        boshliq = Boshliq.objects.get(id=boshliq_id)
                        qabul.boshliq = boshliq
                    except Boshliq.DoesNotExist:
                        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                            return JsonResponse({'success': False, 'error': 'Tanlangan boshliq topilmadi!'})
                        messages.error(request, 'Tanlangan boshliq topilmadi!')
                        return redirect('uzum_qabul_form')
                else:
                    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                        return JsonResponse({'success': False, 'error': 'Iltimos, boshliqni tanlang!'})
                    messages.error(request, 'Iltimos, boshliqni tanlang!')
                    return redirect('uzum_qabul_form')
                
                if qabul.ombor_xona:
                    bosh_joy_kg = qabul.ombor_xona.sigim_kg - qabul.ombor_xona.band_kg
                    if qabul.miqdor_kg > bosh_joy_kg:
                        error_msg = f"Omborxona sig'imi yetarli emas! Bo'sh joy: {bosh_joy_kg:,.0f} kg"
                        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                            return JsonResponse({'success': False, 'error': error_msg})
                        messages.error(request, error_msg)
                        return redirect('uzum_qabul_form')
                
                qabul.save()
                
                qadoq_nomi = dict(UzumQabul.QADOQ_CHOICES).get(qabul.qadoq_turi, '')
                success_msg = f"{qabul.bogbon.toliq_ism} dan {qabul.miqdor_kg:,.2f} kg {qabul.uzum_navi.nomi} ({qadoq_nomi}) qabul qilindi! Boshliq: {qabul.boshliq}"
                
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'success': True, 'message': success_msg})
                
                messages.success(request, success_msg)
                return redirect('reyting_royxati')
                
            except Exception as e:
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'success': False, 'error': str(e)})
                messages.error(request, f"Xatolik: {str(e)}")
        else:
            errors_dict = {}
            for field, errors in form.errors.items():
                errors_dict[field] = list(errors)
            
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'errors': errors_dict, 'error': 'Forma to\'ldirishda xatolik bor!'})
            
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = UzumQabulForm()
    
    omborxonalar = OmborXona.objects.all()
    umumiy_sigim_kg = omborxonalar.aggregate(Sum('sigim_kg'))['sigim_kg__sum'] or 0
    umumiy_band_kg = omborxonalar.aggregate(Sum('band_kg'))['band_kg__sum'] or 0
    boshliqlar = Boshliq.objects.all().order_by('ism')
    
    return render(request, 'app_ferma/omborxona/uzum_qabul_form.html', {
        'form': form,
        'title': 'Yangi uzum qabul',
        'umumiy_sigim_kg': umumiy_sigim_kg,
        'umumiy_band_kg': umumiy_band_kg,
        'bosh_joy_kg': umumiy_sigim_kg - umumiy_band_kg,
        'boshliqlar': boshliqlar,
    })


@staff_member_required
def uzum_qabullari(request):
    """Uzum qabullari ro'yxati - KG da"""
    qabullar = UzumQabul.objects.select_related('bogbon', 'uzum_navi', 'ombor_xona', 'boshliq').all()
    
    jami_kg = qabullar.aggregate(Sum('miqdor_kg'))['miqdor_kg__sum'] or 0
    
    context = {
        'qabullar': qabullar,
        'jami_kg': jami_kg,
        'jami_tonna': jami_kg / 1000,
        'jami_summa': sum([q.umumiy_summa for q in qabullar]),
    }
    return render(request, 'app_ferma/omborxona/uzum_qabullari.html', context)


@staff_member_required
def qabul_tahrirlash(request, pk):
    """Uzum qabulni tahrirlash"""
    qabul = get_object_or_404(UzumQabul, pk=pk)
    
    if request.method == 'POST':
        form = UzumQabulForm(request.POST, instance=qabul)
        if form.is_valid():
            try:
                qabul = form.save()
                
                reyting, _ = BogbonReyting.objects.get_or_create(bogbon=qabul.bogbon)
                reyting.yangilash()
                
                messages.success(request, "Uzum qabul muvaffaqiyatli yangilandi!")
                
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'success': True, 'message': 'Yangilandi!'})
                
                return redirect('reyting_royxati')
                
            except Exception as e:
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'success': False, 'error': str(e)})
                messages.error(request, f"Xatolik: {str(e)}")
        else:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                errors = {}
                for field, error_list in form.errors.items():
                    errors[field] = error_list[0]
                return JsonResponse({'success': False, 'errors': errors})
            
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = UzumQabulForm(instance=qabul)
    
    omborxonalar = OmborXona.objects.all()
    umumiy_sigim = omborxonalar.aggregate(Sum('sigim_tonna'))['sigim_tonna__sum'] or 0
    umumiy_band = omborxonalar.aggregate(Sum('band_tonna'))['band_tonna__sum'] or 0
    
    return render(request, 'app_ferma/omborxona/uzum_qabul_form.html', {
        'form': form,
        'qabul': qabul,
        'title': 'Uzum qabulni tahrirlash',
        'umumiy_sigim': umumiy_sigim,
        'umumiy_band': umumiy_band,
        'bosh_joy': umumiy_sigim - umumiy_band,
    })


@staff_member_required
def qabul_ochirish(request, pk):
    """Uzum qabulini o'chirish"""
    qabul = get_object_or_404(UzumQabul, pk=pk)
    bogbon = qabul.bogbon
    
    if request.method == 'POST':
        qabul.delete()
        
        reyting, _ = BogbonReyting.objects.get_or_create(bogbon=bogbon)
        reyting.yangilash()
        
        messages.warning(request, "Uzum qabul o'chirildi!")
        return redirect('uzum_qabullari')
    
    return redirect('uzum_qabullari')


# ==================== NAVLAR ====================

@login_required
def navlar_royxati(request):
    navlar = UzumNavi.objects.all()
    return render(request, 'app_ferma/omborxona/navlar.html', {'navlar': navlar})


# ==================== SOTUV BO'LIMI ====================
@login_required
def omborxona_sotuv(request):
    """Omborxona sahifasidagi SOTUV BO'LIMI – barcha uzumlarni ko'rsatish"""
    from decimal import Decimal
    from django.db.models import Sum
    
    omborxonalar = OmborXona.objects.filter(band_kg__gt=0).order_by('xona_raqami')
    
    qabullar = UzumQabul.objects.filter(
        ombor_xona__isnull=False,
        miqdor_kg__gt=0
    ).select_related('bogbon', 'uzum_navi', 'ombor_xona').order_by('ombor_xona__xona_raqami')
    
    unique_qabullar = []
    seen_ids = set()
    jami_kg = Decimal('0')
    
    for qabul in qabullar:
        if qabul.id not in seen_ids:
            seen_ids.add(qabul.id)
            
            jami_sotilgan = qabul.sotuvlar.aggregate(
                jami=Sum('sotilgan_miqdor_kg')
            )['jami'] or Decimal('0')
            
            qolgan = qabul.miqdor_kg - jami_sotilgan
            
            if qolgan <= Decimal('0.01'):
                # Faqat xonadan chiqaramiz - miqdor_kg ga TEGMAYMIZ!
                if qabul.ombor_xona:
                    xona_pk = qabul.ombor_xona.pk
                    UzumQabul.objects.filter(pk=qabul.pk).update(ombor_xona=None)
                    UzumSotuv._qayta_hisobla_omborxona(xona_pk)
                continue
            
            qabul.sotilgan_kg = jami_sotilgan
            jami_kg += qolgan   # jami_kg endi QOLGAN miqdorlar yig'indisi (ko'rsatish uchun to'g'riroq)
            unique_qabullar.append(qabul)
    
    navlar = UzumNavi.objects.all().order_by('nomi')
    boshliqlar = Boshliq.objects.all().order_by('ism')
    
    context = {
        'omborxonalar': omborxonalar,
        'qabullar': unique_qabullar,
        'jami_kg': jami_kg,
        'navlar': navlar,
        'boshliqlar': boshliqlar,
    }
    return render(request, 'app_ferma/omborxona/sotuv.html', context)


@login_required
def sotuv_amalga_oshirish(request):
    if request.method == 'POST':
        qabul_id = request.POST.get('qabul_id')
        mijoz_ismi = request.POST.get('mijoz_ismi')
        mijoz_telefon = request.POST.get('mijoz_telefon', '')
        miqdor_kg = request.POST.get('miqdor_kg')
        narx_kg = request.POST.get('narx_kg')
        eslatma = request.POST.get('eslatma', '')
        qadoq_turi = request.POST.get('qadoq_turi', 'yashik')
        qadoq_soni = request.POST.get('qadoq_soni', 1)
        
        try:
            qabul = get_object_or_404(UzumQabul, id=qabul_id)
            
            miqdor = Decimal(miqdor_kg)
            narx = Decimal(narx_kg)
            qadoq_soni = int(qadoq_soni)
            
            if miqdor <= 0:
                messages.error(request, "Miqdor 0 dan katta bo'lishi kerak!")
                return redirect('omborxona_sotuv')
            
            # Qolgan miqdorni hisoblash (miqdor_kg — boshlang'ich, hech qachon o'zgarmaydi)
            jami_sotilgan = qabul.sotuvlar.aggregate(
                jami=Sum('sotilgan_miqdor_kg')
            )['jami'] or Decimal('0')
            
            qolgan = qabul.miqdor_kg - jami_sotilgan
            
            if miqdor > qolgan:
                messages.error(request, f"Yetarlicha uzum yo'q! Qolgan: {qolgan:.2f} kg")
                return redirect('omborxona_sotuv')
            
            # Sotuvni yaratish
            sotuv = UzumSotuv(
                uzum_qabul=qabul,
                bogbon=qabul.bogbon,
                uzum_navi=qabul.uzum_navi,
                mijoz_ismi=mijoz_ismi,
                mijoz_telefon=mijoz_telefon,
                sotilgan_miqdor_kg=miqdor,
                narx_kg=narx,
                eslatma=eslatma,
                qadoq_turi=qadoq_turi,
                qadoq_soni=qadoq_soni
            )
            sotuv.save()
            
            qadoq_label = '📦 Yashik' if qadoq_turi == 'yashik' else '🧺 Karzinka'
            messages.success(
                request, 
                f"{miqdor:.2f} kg uzum ({qadoq_soni} ta {qadoq_label}) muvaffaqiyatli sotildi!"
            )
            
        except Exception as e:
            messages.error(request, f"Xatolik yuz berdi: {str(e)}")
        
        return redirect('omborxona_sotuv')

# ==================== BOG'BON HISOBOT ====================
@login_required
def bogbon_hisobot(request, pk):
    """Bog'bon hisobot - Boshliq ma'lumoti qo'shilgan"""
    bogbon = get_object_or_404(Bogbon, id=pk)
    reyting, created = BogbonReyting.objects.get_or_create(bogbon=bogbon)
    
    qabullar = UzumQabul.objects.filter(bogbon=bogbon).order_by('-qabul_sana')
    sotuvlar = UzumSotuv.objects.filter(bogbon=bogbon).order_by('-sotuv_sana')
    
    # ===== TO'G'RILANGAN! =====
    # q.umumiy_summa endi ishlaydi (property qo'shildi)
    umumiy_daromad = sum([q.umumiy_summa for q in qabullar]) if qabullar else 0
    
    context = {
        'bogbon': bogbon,
        'reyting': reyting,
        'qabullar': qabullar,
        'sotuvlar': sotuvlar,
        'umumiy_daromad': umumiy_daromad,
        'jami_sotilgan_kg': sum([s.sotilgan_miqdor_kg for s in sotuvlar]) if sotuvlar else 0,
        'jami_sotuv_summa': sum([s.umumiy_summa for s in sotuvlar]) if sotuvlar else 0,
        'jami_bogbon_ulushi': sum([s.bogbon_ulushi for s in sotuvlar]) if sotuvlar else 0,
    }
    return render(request, 'app_ferma/dehqonlar/bogbon_hisobot.html', context)

# ==================== API - OMBORXONA ====================

@staff_member_required
@csrf_exempt
def api_add_omborxona(request):
    """Admin API - Omborxona xonasi qo'shish (KG da)"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            xona_raqami = data.get('xona_raqami')
            sigim_kg = data.get('sigim_kg', 150000)
            
            if not xona_raqami:
                return JsonResponse({'success': False, 'error': 'Xona raqami kiritilmagan'})
            
            if OmborXona.objects.filter(xona_raqami=xona_raqami).exists():
                return JsonResponse({'success': False, 'error': f'{xona_raqami}-xona allaqachon mavjud'})
            
            omborxona = OmborXona.objects.create(
                xona_raqami=xona_raqami,
                sigim_kg=sigim_kg,
                band_kg=0,
                aktiv=True
            )
            return JsonResponse({
                'success': True, 
                'id': omborxona.id, 
                'message': f'{xona_raqami}-xona qo\'shildi (sig\'im: {sigim_kg:,.0f} kg)'
            })
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
    return JsonResponse({'success': False, 'error': 'Invalid method'})


@staff_member_required
@csrf_exempt
def api_edit_omborxona(request, pk):
    """Admin API - Omborxona xonasini tahrirlash"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            sigim_kg = data.get('sigim_kg')
            
            omborxona = get_object_or_404(OmborXona, pk=pk)
            
            if sigim_kg:
                omborxona.sigim_kg = Decimal(str(sigim_kg))
                omborxona.save()
                return JsonResponse({
                    'success': True, 
                    'message': f'{omborxona.xona_raqami}-xona yangilandi! (Sig\'im: {sigim_kg:,.0f} kg)'
                })
            else:
                return JsonResponse({'success': False, 'error': 'Sig\'im kiritilmagan'})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
    return JsonResponse({'success': False, 'error': 'Invalid method'})


@staff_member_required
@csrf_exempt
def api_delete_omborxona(request, pk):
    """Admin API - Omborxona xonasini o'chirish"""
    if request.method == 'POST':
        try:
            omborxona = get_object_or_404(OmborXona, pk=pk)
            xona_raqami = omborxona.xona_raqami
            
            if omborxona.uzumlar.filter(miqdor_kg__gt=0).exists():
                return JsonResponse({
                    'success': False, 
                    'error': f'{xona_raqami}-xonada uzum mavjud. Avval uzumni boshqa xonaga ko\'chiring!'
                })
            
            omborxona.delete()
            return JsonResponse({'success': True, 'message': f'{xona_raqami}-xona o\'chirildi!'})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
    return JsonResponse({'success': False, 'error': 'Invalid method'})


@csrf_exempt
def api_omborxona_uzumlar(request, pk):
    """Xonadagi barcha uzumlarni olish"""
    try:
        xona = get_object_or_404(OmborXona, pk=pk)
        qabullar = UzumQabul.objects.filter(ombor_xona=xona, miqdor_kg__gt=0)
        uzumlar = [{
            'id': q.id,
            'bogbon_ism': q.bogbon.toliq_ism,
            'uzum_navi': q.uzum_navi.nomi,
            'miqdor_kg': float(q.miqdor_kg),
            'miqdor_tonna': float(q.miqdor_tonna),
            'sifat': q.sifat
        } for q in qabullar]
        return JsonResponse({
            'has_uzum': len(uzumlar) > 0,
            'uzumlar': uzumlar
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@csrf_exempt
def api_omborxona_uzumlar_jamlangan(request, pk):
    """API - Xonadagi uzumlarni bog'bon bo'yicha jamlab beradi"""
    xona = get_object_or_404(OmborXona, pk=pk)
    qabullar = UzumQabul.objects.filter(ombor_xona=xona, miqdor_kg__gt=0)
    
    bogbonlar = {}
    for q in qabullar:
        key = q.bogbon.id
        if key not in bogbonlar:
            bogbonlar[key] = {
                'bogbon_ism': q.bogbon.toliq_ism,
                'bogbon_id': q.bogbon.id,
                'uzum_navi': q.uzum_navi.nomi,
                'sifat': q.sifat,
                'qadoq_turi': q.qadoq_turi,
                'qadoq_soni': q.qadoq_soni,
                'jami_kg': float(Decimal('0')),
                'jami_tonna': float(Decimal('0')),
                'qabul_id': q.id,
                'boshliq': str(q.boshliq) if q.boshliq else None,
                'miqdor_kg': float(q.miqdor_kg),
            }
        bogbonlar[key]['jami_kg'] += float(q.miqdor_kg)
        bogbonlar[key]['jami_tonna'] = bogbonlar[key]['jami_kg'] / 1000
    
    natijalar = list(bogbonlar.values())
    jami_kg = sum([d['jami_kg'] for d in natijalar], 0.0)
    
    return JsonResponse({
        'success': True,
        'uzumlar': natijalar,
        'jami_kg': jami_kg,
        'jami_tonna': jami_kg / 1000,
        'soni': len(natijalar)
    })


@csrf_exempt
def api_boshqa_xonalar(request):
    """O'chirilayotgan xonadan tashqari boshqa xonalar"""
    exclude_id = request.GET.get('exclude')
    xonalar = OmborXona.objects.exclude(id=exclude_id).filter(aktiv=True)
    data = [{
        'id': x.id,
        'xona_raqami': x.xona_raqami,
        'bosh_joy_kg': float(x.bosh_joy_kg)
    } for x in xonalar]
    return JsonResponse({'xonalar': data})


@csrf_exempt
def api_uzumlarni_kochir(request):
    """Tanlangan uzumlarni boshqa xonaga ko'chirish - KG da"""
    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'Faqat POST so\'rovi qabul qilinadi!'})
    
    try:
        data = json.loads(request.body)
        qabul_id = data.get('qabul_id')
        from_xona_id = data.get('from_xona_id')
        to_xona_id = data.get('to_xona_id')
        kochiriladigan_kg = data.get('kochiriladigan_kg')
        
        if not qabul_id:
            return JsonResponse({'success': False, 'error': 'Hech qanday uzum tanlanmagan!'})
        
        if not to_xona_id:
            return JsonResponse({'success': False, 'error': 'Qaysi xonaga ko\'chirishni tanlang!'})
        
        qabul = get_object_or_404(UzumQabul, pk=qabul_id, ombor_xona_id=from_xona_id)
        to_xona = get_object_or_404(OmborXona, pk=to_xona_id)
        
        # TO'LIQ KO'CHIRISH
        if kochiriladigan_kg is None or kochiriladigan_kg == 0 or kochiriladigan_kg == 'null':
            if float(qabul.miqdor_kg) > float(to_xona.bosh_joy_kg):
                return JsonResponse({
                    'success': False, 
                    'error': f'Maqsad xonada joy yetarli emas! Bo\'sh joy: {to_xona.bosh_joy_kg:,.0f} kg, kerak: {qabul.miqdor_kg:,.0f} kg'
                })
            
            qabul.ombor_xona = to_xona
            qabul.save()
            
            return JsonResponse({
                'success': True, 
                'message': f'✅ {qabul.bogbon.toliq_ism} ning {qabul.miqdor_kg:,.0f} kg uzumi {to_xona.xona_raqami}-xonaga to\'liq ko\'chirildi!'
            })
        
        else:
            # YARIM KO'CHIRISH
            kochiriladigan_kg = Decimal(str(kochiriladigan_kg))
            
            if kochiriladigan_kg <= 0:
                return JsonResponse({'success': False, 'error': 'Ko\'chiriladigan miqdor 0 dan katta bo\'lishi kerak!'})
            
            if kochiriladigan_kg >= qabul.miqdor_kg:
                return JsonResponse({
                    'success': False, 
                    'error': f'Yarim ko\'chirishda miqdor jami yukdan kichik bo\'lishi kerak! (Jami: {qabul.miqdor_kg:,.0f} kg)'
                })
            
            if float(kochiriladigan_kg) > float(to_xona.bosh_joy_kg):
                return JsonResponse({
                    'success': False, 
                    'error': f'Maqsad xonada joy yetarli emas! Bo\'sh joy: {to_xona.bosh_joy_kg:,.0f} kg, kerak: {kochiriladigan_kg:,.0f} kg'
                })
            
            yangi_qabul = qabul.split_qabul(to_xona, kochiriladigan_kg)
            
            return JsonResponse({
                'success': True, 
                'message': f'✅ {qabul.bogbon.toliq_ism} ning {kochiriladigan_kg:,.0f} kg uzumi {to_xona.xona_raqami}-xonaga ko\'chirildi! Qolgan: {qabul.miqdor_kg:,.0f} kg'
            })
        
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})


# ==================== API - UZUM NAVLARI ====================

@staff_member_required
@csrf_exempt
def api_add_uzum_navi(request):
    """API - Uzum navi qo'shish"""
    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'Faqat POST so\'rovi qabul qilinadi!'})
    
    try:
        data = json.loads(request.body)
        
        nomi = data.get('nomi', '').strip()
        mavsum = data.get('mavsum', '').strip()
        tavsif = data.get('tavsif', '').strip()
        
        if not nomi:
            return JsonResponse({'success': False, 'error': 'Uzum nomi kiritilmagan!'})
        
        if UzumNavi.objects.filter(nomi__iexact=nomi).exists():
            return JsonResponse({'success': False, 'error': f'"{nomi}" nomli uzum navi allaqachon mavjud!'})
        
        uzum_navi = UzumNavi.objects.create(
            nomi=nomi,
            mavsum=mavsum if mavsum else None,
            tavsif=tavsif if tavsif else None
        )
        
        return JsonResponse({
            'success': True,
            'id': uzum_navi.id,
            'message': f'✅ "{nomi}" navi muvaffaqiyatli qo\'shildi!'
        })
        
    except json.JSONDecodeError as e:
        return JsonResponse({'success': False, 'error': f'JSON xatosi: {str(e)}'})
    except Exception as e:
        return JsonResponse({'success': False, 'error': f'Server xatosi: {str(e)}'})


@staff_member_required
@csrf_exempt
def api_edit_uzum_navi(request, pk):
    """API - Uzum navini tahrirlash"""
    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'Faqat POST so\'rovi qabul qilinadi!'})
    
    try:
        data = json.loads(request.body)
        navi = get_object_or_404(UzumNavi, pk=pk)
        
        nomi = data.get('nomi')
        if nomi:
            navi.nomi = nomi
        if data.get('mavsum') is not None:
            navi.mavsum = data.get('mavsum')
        if data.get('tavsif') is not None:
            navi.tavsif = data.get('tavsif')
        navi.save()
        
        return JsonResponse({'success': True, 'message': f'{navi.nomi} yangilandi!'})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})


@staff_member_required
@csrf_exempt
def api_delete_uzum_navi(request, pk):
    """API - Uzum navini o'chirish"""
    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'Faqat POST so\'rovi qabul qilinadi!'})
    
    try:
        navi = get_object_or_404(UzumNavi, pk=pk)
        nomi = navi.nomi
        navi.delete()
        return JsonResponse({'success': True, 'message': f'{nomi} o\'chirildi!'})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})


# ==================== API - BOSHLIQ ====================

@staff_member_required
@csrf_exempt
def api_add_boshliq(request):
    """API - Yangi boshliq qo'shish"""
    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'Faqat POST so\'rovi qabul qilinadi!'})
    
    try:
        data = json.loads(request.body)
        
        ism = data.get('ism', '').strip()
        familiya = data.get('familiya', '').strip()
        telefon = data.get('telefon', '').strip()
        izoh = data.get('izoh', '').strip()
        
        if not ism:
            return JsonResponse({'success': False, 'error': 'Boshliq ismi kiritilmagan!'})
        
        boshliq = Boshliq.objects.create(
            ism=ism,
            familiya=familiya if familiya else None,
            telefon=telefon if telefon else None,
            izoh=izoh if izoh else None
        )
        
        return JsonResponse({
            'success': True,
            'id': boshliq.id,
            'ism': boshliq.ism,
            'familiya': boshliq.familiya or '',
            'telefon': boshliq.telefon or '',
            'message': f'✅ {boshliq.ism} {boshliq.familiya or ""} muvaffaqiyatli qo\'shildi!'
        })
        
    except json.JSONDecodeError as e:
        return JsonResponse({'success': False, 'error': f'JSON xatosi: {str(e)}'})
    except Exception as e:
        return JsonResponse({'success': False, 'error': f'Server xatosi: {str(e)}'})


@staff_member_required
def api_get_boshliqlar(request):
    """API - Barcha boshliqlar ro'yxati"""
    if request.method == 'GET':
        boshliqlar = Boshliq.objects.all().order_by('ism')
        data = []
        for b in boshliqlar:
            data.append({
                'id': b.id,
                'ism': b.ism,
                'familiya': b.familiya or '',
                'telefon': b.telefon or '',
                'izoh': b.izoh or '',
                'full_name': str(b)
            })
        return JsonResponse({'success': True, 'boshliqlar': data})
    return JsonResponse({'success': False, 'error': 'Faqat GET so\'rovi qabul qilinadi!'})


@staff_member_required
@csrf_exempt
def api_edit_boshliq(request, boshliq_id):
    """API - Boshliqni tahrirlash"""
    if request.method not in ['PUT', 'POST']:
        return JsonResponse({'success': False, 'error': 'Faqat PUT yoki POST so\'rovi qabul qilinadi!'})
    
    try:
        data = json.loads(request.body)
        boshliq = get_object_or_404(Boshliq, id=boshliq_id)
        
        ism = data.get('ism', '').strip()
        familiya = data.get('familiya', '').strip()
        telefon = data.get('telefon', '').strip()
        izoh = data.get('izoh', '').strip()
        
        if not ism:
            return JsonResponse({'success': False, 'error': 'Boshliq ismi kiritilmagan!'})
        
        boshliq.ism = ism
        boshliq.familiya = familiya if familiya else None
        boshliq.telefon = telefon if telefon else None
        boshliq.izoh = izoh if izoh else None
        boshliq.save()
        
        return JsonResponse({
            'success': True,
            'id': boshliq.id,
            'ism': boshliq.ism,
            'familiya': boshliq.familiya or '',
            'telefon': boshliq.telefon or '',
            'message': f'✅ {boshliq.ism} {boshliq.familiya or ""} muvaffaqiyatli yangilandi!'
        })
        
    except json.JSONDecodeError as e:
        return JsonResponse({'success': False, 'error': f'JSON xatosi: {str(e)}'})
    except Exception as e:
        return JsonResponse({'success': False, 'error': f'Server xatosi: {str(e)}'})


@staff_member_required
@csrf_exempt
def api_delete_boshliq(request, boshliq_id):
    """API - Boshliqni o'chirish"""
    if request.method != 'DELETE':
        return JsonResponse({'success': False, 'error': 'Faqat DELETE so\'rovi qabul qilinadi!'})
    
    try:
        boshliq = get_object_or_404(Boshliq, id=boshliq_id)
        
        if hasattr(boshliq, 'qabullar') and boshliq.qabullar.exists():
            return JsonResponse({
                'success': False, 
                'error': f'Bu boshliq {boshliq.qabullar.count()} ta uzum qabuliga bog\'langan! Avval ularni boshqa boshliqga o\'tkazing yoki o\'chiring.'
            })
        
        if hasattr(boshliq, 'bogbonlar') and boshliq.bogbonlar.exists():
            return JsonResponse({
                'success': False, 
                'error': f'Bu boshliq {boshliq.bogbonlar.count()} ta bog\'bonga bog\'langan! Avval ularni boshqa boshliqga o\'tkazing yoki o\'chiring.'
            })
        
        name = str(boshliq)
        boshliq.delete()
        return JsonResponse({
            'success': True,
            'message': f'✅ {name} muvaffaqiyatli o\'chirildi!'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': f'Xatolik: {str(e)}'})


# ==================== DORI BO'LIMI ====================

@login_required
def dori_royxati(request):
    """Barcha dorilar ro'yxati + qidiruv"""
    dorilar = Dori.objects.all().order_by('nomi')
    
    q = request.GET.get('q', '')
    if q:
        dorilar = dorilar.filter(nomi__icontains=q)
    
    context = {
        'dorilar': dorilar,
        'qidiruv': q,
    }
    return render(request, 'app_ferma/dori/dori_royxati.html', context)


@staff_member_required
def dori_qoshish(request):
    """Yangi dori qo'shish"""
    if request.method == 'POST':
        form = DoriForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                dori = form.save(commit=False)
                if not dori.barcode:
                    dori.barcode = None
                dori.save()
                messages.success(request, "Dori muvaffaqiyatli qo'shildi!")
                return redirect('dori_royxati')
            except Exception as e:
                messages.error(request, f"Saqlash xatosi: {str(e)}")
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = DoriForm()
    
    return render(request, 'app_ferma/dori/dori_form.html', {
        'form': form,
        'title': 'Yangi dori qo\'shish'
    })


@staff_member_required
def dori_tahrirlash(request, pk):
    """Dorini tahrirlash"""
    dori = get_object_or_404(Dori, pk=pk)
    
    if request.method == 'POST':
        form = DoriForm(request.POST, request.FILES, instance=dori)
        if form.is_valid():
            form.save()
            messages.success(request, f"{dori.nomi} yangilandi!")
            return redirect('dori_royxati')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = DoriForm(instance=dori)
    
    return render(request, 'app_ferma/dori/dori_form.html', {
        'form': form,
        'title': f'{dori.nomi} - Tahrirlash'
    })


@staff_member_required
def dori_ochirish(request, pk):
    """Dorini o'chirish"""
    dori = get_object_or_404(Dori, pk=pk)
    nomi = dori.nomi
    
    if request.method == 'POST':
        dori.delete()
        messages.warning(request, f"{nomi} o'chirildi!")
        return redirect('dori_royxati')
    
    return redirect('dori_royxati')


@login_required
def dori_sotish(request, pk):
    """Dorini sotish"""
    dori = get_object_or_404(Dori, pk=pk)
    
    if request.method == 'POST':
        form = DoriSotuvForm(request.POST)
        if form.is_valid():
            sotuv = form.save(commit=False)
            sotuv.dori = dori
            if not sotuv.narx:
                sotuv.narx = dori.narx
            sotuv.save()
            
            messages.success(request, f"{sotuv.miqdor} {sotuv.birlik} {dori.nomi} - {sotuv.mijoz_ismi} ga sotildi! Jami: {sotuv.umumiy_summa:,.0f} so'm")
            return redirect('dori_royxati')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = DoriSotuvForm(initial={'dori': dori, 'narx': dori.narx, 'birlik': dori.narx_birligi})
    
    return render(request, 'app_ferma/dori/dori_sotish.html', {
        'form': form,
        'dori': dori,
        'title': f"{dori.nomi} - Sotish"
    })


# ==================== TRANSPORT BO'LIMI ====================

@login_required
def transport_royxati(request):
    """Barcha transportlar ro'yxati"""
    transportlar = Transport.objects.all().order_by('-yaratilgan_sana')
    
    jami_son = transportlar.count()
    traktorlar = transportlar.filter(turi='traktor').count()
    moshinalar = transportlar.filter(turi='moshina').count()
    kombaynlar = transportlar.filter(turi='kombayn').count()
    aktivlar = transportlar.filter(aktiv=True).count()
    
    context = {
        'transportlar': transportlar,
        'jami_son': jami_son,
        'traktorlar': traktorlar,
        'moshinalar': moshinalar,
        'kombaynlar': kombaynlar,
        'aktivlar': aktivlar,
    }
    return render(request, 'app_ferma/transport/transport_royxati.html', context)


@staff_member_required
def transport_qoshish(request):
    """Yangi transport qo'shish"""
    if request.method == 'POST':
        form = TransportForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Transport muvaffaqiyatli qo'shildi!")
            return redirect('transport_royxati')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = TransportForm()
    
    return render(request, 'app_ferma/transport/transport_form.html', {
        'form': form,
        'title': 'Yangi transport qo\'shish'
    })


@staff_member_required
def transport_tahrirlash(request, pk):
    """Transportni tahrirlash"""
    transport = get_object_or_404(Transport, pk=pk)
    
    if request.method == 'POST':
        form = TransportForm(request.POST, request.FILES, instance=transport)
        if form.is_valid():
            form.save()
            messages.success(request, f"{transport.nomi} yangilandi!")
            return redirect('transport_royxati')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = TransportForm(instance=transport)
    
    return render(request, 'app_ferma/transport/transport_form.html', {
        'form': form,
        'title': f'{transport.nomi} - Tahrirlash'
    })


@staff_member_required
def transport_ochirish(request, pk):
    """Transportni o'chirish"""
    transport = get_object_or_404(Transport, pk=pk)
    nomi = transport.nomi
    
    if request.method == 'POST':
        transport.delete()
        messages.warning(request, f"{nomi} o'chirildi!")
        return redirect('transport_royxati')
    
    return redirect('transport_royxati')


# ==================== MEDIA GALEREYA ====================

@login_required
def media_index(request):
    """Media galereya bosh sahifasi"""
    rasmlar = MediaRasm.objects.all()
    videolar = MediaVideo.objects.all()
    
    context = {
        'rasmlar': rasmlar,
        'videolar': videolar,
    }
    return render(request, 'app_ferma/media/media_index.html', context)


# ==================== RASMLAR ====================

@login_required
def rasm_royxati(request):
    """Barcha rasmlar ro'yxati"""
    rasmlar = MediaRasm.objects.all()
    return render(request, 'app_ferma/media/rasmlar.html', {'rasmlar': rasmlar})


@staff_member_required
def rasm_qoshish(request):
    """Yangi rasm qo'shish"""
    if request.method == 'POST':
        form = MediaRasmForm(request.POST, request.FILES)
        if form.is_valid():
            rasm = form.save(commit=False)
            rasm.yuklovchi = request.user
            rasm.save()
            messages.success(request, "Rasm muvaffaqiyatli qo'shildi!")
            return redirect('rasm_royxati')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = MediaRasmForm()
    
    return render(request, 'app_ferma/media/media_form.html', {
        'form': form,
        'title': 'Yangi rasm qo\'shish',
        'type': 'rasm'
    })


@staff_member_required
def rasm_tahrirlash(request, pk):
    """Rasmni tahrirlash"""
    rasm = get_object_or_404(MediaRasm, pk=pk)
    
    if request.method == 'POST':
        form = MediaRasmForm(request.POST, request.FILES, instance=rasm)
        if form.is_valid():
            form.save()
            messages.success(request, "Rasm yangilandi!")
            return redirect('rasm_royxati')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = MediaRasmForm(instance=rasm)
    
    return render(request, 'app_ferma/media/media_form.html', {
        'form': form,
        'title': f'{rasm.nomi} - Tahrirlash',
        'type': 'rasm'
    })


@staff_member_required
def rasm_ochirish(request, pk):
    """Rasmni o'chirish"""
    rasm = get_object_or_404(MediaRasm, pk=pk)
    nomi = rasm.nomi
    
    if request.method == 'POST':
        rasm.delete()
        messages.warning(request, f"{nomi} o'chirildi!")
        return redirect('rasm_royxati')
    
    return redirect('rasm_royxati')


@login_required
def rasm_comments(request, pk):
    """Rasmga yozilgan izohlarni olish"""
    rasm = get_object_or_404(MediaRasm, pk=pk)
    comments = rasm.comments.all()
    data = {
        'comments': [{
            'username': c.user.username,
            'text': c.text,
            'date': c.yaratilgan_sana.strftime('%d.%m.%Y %H:%M')
        } for c in comments]
    }
    return JsonResponse(data)


@login_required
@csrf_exempt
def rasm_like_toggle(request, pk):
    """Rasmga like/dislike (faqat 1 marta)"""
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Iltimos, avval tizimga kiring!'}, status=401)
    
    rasm = get_object_or_404(MediaRasm, pk=pk)
    tur = request.POST.get('tur', 'like')
    is_like = (tur == 'like')
    
    existing = RasmLike.objects.filter(user=request.user, rasm=rasm).first()
    
    if existing:
        if existing.like == is_like:
            existing.delete()
            if is_like:
                rasm.likes = max(0, rasm.likes - 1)
            else:
                rasm.dislikes = max(0, rasm.dislikes - 1)
            rasm.save()
            return JsonResponse({
                'status': 'removed',
                'likes': rasm.likes,
                'dislikes': rasm.dislikes,
                'user_action': None
            })
        else:
            existing.like = is_like
            existing.save()
            if is_like:
                rasm.likes += 1
                rasm.dislikes = max(0, rasm.dislikes - 1)
            else:
                rasm.dislikes += 1
                rasm.likes = max(0, rasm.likes - 1)
            rasm.save()
            return JsonResponse({
                'status': 'changed',
                'likes': rasm.likes,
                'dislikes': rasm.dislikes,
                'user_action': 'like' if is_like else 'dislike'
            })
    else:
        RasmLike.objects.create(user=request.user, rasm=rasm, like=is_like)
        if is_like:
            rasm.likes += 1
        else:
            rasm.dislikes += 1
        rasm.save()
        return JsonResponse({
            'status': 'added',
            'likes': rasm.likes,
            'dislikes': rasm.dislikes,
            'user_action': 'like' if is_like else 'dislike'
        })


@login_required
def rasm_user_like_status(request, pk):
    """Foydalanuvchining like/dislike holatini olish"""
    if not request.user.is_authenticated:
        return JsonResponse({'user_action': None})
    
    rasm = get_object_or_404(MediaRasm, pk=pk)
    existing = RasmLike.objects.filter(user=request.user, rasm=rasm).first()
    
    if existing:
        return JsonResponse({'user_action': 'like' if existing.like else 'dislike'})
    return JsonResponse({'user_action': None})


# ==================== VIDEOLAR ====================

@login_required
def video_royxati(request):
    """Barcha videolar ro'yxati"""
    videolar = MediaVideo.objects.all()
    return render(request, 'app_ferma/media/videolar.html', {'videolar': videolar})


@staff_member_required
def video_qoshish(request):
    """Yangi video qo'shish"""
    if request.method == 'POST':
        form = MediaVideoForm(request.POST, request.FILES)
        if form.is_valid():
            video = form.save(commit=False)
            video.yuklovchi = request.user
            video.save()
            messages.success(request, "Video muvaffaqiyatli qo'shildi!")
            return redirect('video_royxati')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = MediaVideoForm()
    
    return render(request, 'app_ferma/media/media_form.html', {
        'form': form,
        'title': 'Yangi video qo\'shish',
        'type': 'video'
    })


@staff_member_required
def video_tahrirlash(request, pk):
    """Videoni tahrirlash"""
    video = get_object_or_404(MediaVideo, pk=pk)
    
    if request.method == 'POST':
        form = MediaVideoForm(request.POST, request.FILES, instance=video)
        if form.is_valid():
            form.save()
            messages.success(request, "Video yangilandi!")
            return redirect('video_royxati')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = MediaVideoForm(instance=video)
    
    return render(request, 'app_ferma/media/media_form.html', {
        'form': form,
        'title': f'{video.nomi} - Tahrirlash',
        'type': 'video'
    })


@staff_member_required
def video_ochirish(request, pk):
    """Videoni o'chirish"""
    video = get_object_or_404(MediaVideo, pk=pk)
    nomi = video.nomi
    
    if request.method == 'POST':
        video.delete()
        messages.warning(request, f"{nomi} o'chirildi!")
        return redirect('video_royxati')
    
    return redirect('video_royxati')


@login_required
def video_comments(request, pk):
    """Videoga yozilgan izohlarni olish"""
    video = get_object_or_404(MediaVideo, pk=pk)
    comments = video.comments.all()
    data = {
        'comments': [{
            'username': c.user.username,
            'text': c.text,
            'date': c.yaratilgan_sana.strftime('%d.%m.%Y %H:%M')
        } for c in comments]
    }
    return JsonResponse(data)


@login_required
@csrf_exempt
def video_like_toggle(request, pk):
    """Videoga like/dislike (faqat 1 marta)"""
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Iltimos, avval tizimga kiring!'}, status=401)
    
    video = get_object_or_404(MediaVideo, pk=pk)
    tur = request.POST.get('tur', 'like')
    is_like = (tur == 'like')
    
    existing = VideoLike.objects.filter(user=request.user, video=video).first()
    
    if existing:
        if existing.like == is_like:
            existing.delete()
            if is_like:
                video.likes = max(0, video.likes - 1)
            else:
                video.dislikes = max(0, video.dislikes - 1)
            video.save()
            return JsonResponse({
                'status': 'removed',
                'likes': video.likes,
                'dislikes': video.dislikes,
                'user_action': None
            })
        else:
            existing.like = is_like
            existing.save()
            if is_like:
                video.likes += 1
                video.dislikes = max(0, video.dislikes - 1)
            else:
                video.dislikes += 1
                video.likes = max(0, video.likes - 1)
            video.save()
            return JsonResponse({
                'status': 'changed',
                'likes': video.likes,
                'dislikes': video.dislikes,
                'user_action': 'like' if is_like else 'dislike'
            })
    else:
        VideoLike.objects.create(user=request.user, video=video, like=is_like)
        if is_like:
            video.likes += 1
        else:
            video.dislikes += 1
        video.save()
        return JsonResponse({
            'status': 'added',
            'likes': video.likes,
            'dislikes': video.dislikes,
            'user_action': 'like' if is_like else 'dislike'
        })


@login_required
def video_user_like_status(request, pk):
    """Foydalanuvchining like/dislike holatini olish"""
    if not request.user.is_authenticated:
        return JsonResponse({'user_action': None})
    
    video = get_object_or_404(MediaVideo, pk=pk)
    existing = VideoLike.objects.filter(user=request.user, video=video).first()
    
    if existing:
        return JsonResponse({'user_action': 'like' if existing.like else 'dislike'})
    return JsonResponse({'user_action': None})


# ==================== BOG'BON UCHUN (O'Z UZUMI) ====================

@login_required
def bogbon_uzum_qoshish(request):
    """Bog'bon o'z uzumini qo'shadi"""
    if not hasattr(request.user, 'bogbon_profile'):
        messages.error(request, "Sizning bog'bon profilingiz topilmadi!")
        return redirect('index')
    
    bogbon = request.user.bogbon_profile
    
    if request.method == 'POST':
        form = UzumQabulForm(request.POST)
        if form.is_valid():
            uzum = form.save(commit=False)
            uzum.bogbon = bogbon
            uzum.save()
            messages.success(request, f"{uzum.miqdor_kg} kg {uzum.uzum_navi.nomi} qo'shildi!")
            return redirect('bogbon_uzumlarim')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = UzumQabulForm(initial={'bogbon': bogbon})
    
    omborxonalar = OmborXona.objects.all()
    umumiy_sigim_kg = omborxonalar.aggregate(Sum('sigim_kg'))['sigim_kg__sum'] or 0
    umumiy_band_kg = omborxonalar.aggregate(Sum('band_kg'))['band_kg__sum'] or 0
    
    context = {
        'form': form,
        'bogbon': bogbon,
        'umumiy_sigim_kg': umumiy_sigim_kg,
        'umumiy_band_kg': umumiy_band_kg,
        'bosh_joy_kg': umumiy_sigim_kg - umumiy_band_kg,
        'title': 'Uzum qo\'shish',
    }
    return render(request, 'app_ferma/bogbon/uzum_qoshish.html', context)


@login_required
def bogbon_uzumlarim(request):
    """Bog'bon o'z uzumlarini ko'radi"""
    if not hasattr(request.user, 'bogbon_profile'):
        messages.error(request, "Sizning bog'bon profilingiz topilmadi!")
        return redirect('index')
    
    bogbon = request.user.bogbon_profile
    uzumlar = UzumQabul.objects.filter(bogbon=bogbon).order_by('-qabul_sana')
    
    aktiv_uzumlar = uzumlar.filter(miqdor_kg__gt=0, ombor_xona__isnull=False)
    tarix_uzumlar = uzumlar.filter(Q(miqdor_kg=0) | Q(ombor_xona__isnull=True))
    
    context = {
        'bogbon': bogbon,
        'aktiv_uzumlar': aktiv_uzumlar,
        'tarix_uzumlar': tarix_uzumlar,
    }
    return render(request, 'app_ferma/bogbon/oz_uzumlarim.html', context)


@login_required
def bogbon_uzum_tahrirlash(request, pk):
    """Bog'bon o'z uzumini tahrirlaydi"""
    if not hasattr(request.user, 'bogbon_profile'):
        messages.error(request, "Sizning bog'bon profilingiz topilmadi!")
        return redirect('index')
    
    uzum = get_object_or_404(UzumQabul, pk=pk)
    bogbon = request.user.bogbon_profile
    
    if uzum.bogbon != bogbon:
        messages.error(request, "Bu sizning uzumingiz emas!")
        return redirect('bogbon_uzumlarim')
    
    if request.method == 'POST':
        form = UzumQabulForm(request.POST, instance=uzum)
        if form.is_valid():
            form.save()
            messages.success(request, "Uzum muvaffaqiyatli yangilandi!")
            return redirect('bogbon_uzumlarim')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = UzumQabulForm(instance=uzum)
    
    context = {
        'form': form,
        'uzum': uzum,
        'bogbon': bogbon,
        'title': 'Uzum tahrirlash',
    }
    return render(request, 'app_ferma/bogbon/uzum_tahrirlash.html', context)


@login_required
def bogbon_uzum_ochirish(request, pk):
    """Bog'bon o'z uzumini o'chiradi"""
    if not hasattr(request.user, 'bogbon_profile'):
        messages.error(request, "Sizning bog'bon profilingiz topilmadi!")
        return redirect('index')
    
    uzum = get_object_or_404(UzumQabul, pk=pk)
    bogbon = request.user.bogbon_profile
    
    if uzum.bogbon != bogbon:
        messages.error(request, "Bu sizning uzumingiz emas!")
        return redirect('bogbon_uzumlarim')
    
    if request.method == 'POST':
        uzum.delete()
        messages.success(request, "Uzum o'chirildi!")
        return redirect('bogbon_uzumlarim')
    
    return redirect('bogbon_uzumlarim')


# ==================== BOSHLIQ UCHUN ====================

@login_required
def boshliq_hamma_uzumlar(request):
    """Boshliq hamma uzumlarni ko'radi"""
    qabullar = UzumQabul.objects.all().order_by('-qabul_sana')
    
    aktiv_uzumlar = qabullar.filter(miqdor_kg__gt=0, ombor_xona__isnull=False)
    tarix_uzumlar = qabullar.filter(Q(miqdor_kg=0) | Q(ombor_xona__isnull=True))
    
    omborxonalar = OmborXona.objects.all()
    
    context = {
        'qabullar': qabullar,
        'aktiv_uzumlar': aktiv_uzumlar,
        'tarix_uzumlar': tarix_uzumlar,
        'omborxonalar': omborxonalar,
        'jami_kg': qabullar.aggregate(Sum('miqdor_kg'))['miqdor_kg__sum'] or 0,
    }
    return render(request, 'app_ferma/boshliq/hamma_uzumlar.html', context)


# ==================== YUK OMBORI ====================

@login_required
def yuk_ombori(request):
    """Yuk ombori bosh sahifasi"""
    barcha_yuklar = YukOmbori.objects.all().order_by('-kelgan_sana')
    aktiv_yuklar = YukOmbori.objects.filter(qolgan_miqdor__gt=0).order_by('-kelgan_sana')
    
    jami_kelgan = YukOmbori.objects.aggregate(Sum('kelgan_miqdor'))['kelgan_miqdor__sum'] or 0
    jami_sotilgan = YukOmbori.objects.aggregate(Sum('sotilgan_miqdor'))['sotilgan_miqdor__sum'] or 0
    jami_qolgan = jami_kelgan - jami_sotilgan
    
    if request.method == 'POST':
        yuk_id = request.POST.get('yuk_id')
        miqdor = request.POST.get('miqdor')
        mijoz_ismi = request.POST.get('mijoz_ismi')
        mijoz_telefon = request.POST.get('mijoz_telefon', '')
        narx = request.POST.get('narx', '0')
        izoh = request.POST.get('izoh', '')
        valyuta = request.POST.get('valyuta', 'uzs')
        
        if yuk_id and miqdor and mijoz_ismi:
            try:
                yuk = YukOmbori.objects.get(id=yuk_id)
                miqdor_int = int(miqdor)
                narx_dec = Decimal(narx) if narx and float(narx) > 0 else Decimal('0')
                
                qolgan = yuk.qolgan_miqdor
                
                if miqdor_int > qolgan:
                    messages.error(request, f"Yetarlicha yuk yo‘q! Qolgan: {qolgan} dona")
                else:
                    sotuv = YukSotuv.objects.create(
                        yuk=yuk,
                        mijoz_ismi=mijoz_ismi,
                        mijoz_telefon=mijoz_telefon,
                        sotilgan_miqdor=miqdor_int,
                        narx=narx_dec,
                        valyuta=valyuta,
                        izoh=izoh
                    )
                    
                    yuk.refresh_from_db()
                    messages.success(request, f"{miqdor} dona yuk {mijoz_ismi} ga sotildi! Qolgan: {yuk.qolgan_miqdor} dona")
                    
            except YukOmbori.DoesNotExist:
                messages.error(request, "Tanlangan yuk mavjud emas!")
            except Exception as e:
                messages.error(request, f"Xatolik: {str(e)}")
        else:
            messages.error(request, "Barcha majburiy maydonlarni to'ldiring!")
        
        return redirect('yuk_ombori')
    
    context = {
        'yuklar': aktiv_yuklar,
        'barcha_yuklar': barcha_yuklar,
        'jami_kelgan': jami_kelgan,
        'jami_sotilgan': jami_sotilgan,
        'jami_qolgan': jami_qolgan,
    }
    return render(request, 'app_ferma/yuk/yuk_ombori.html', context)


@login_required
def yuk_tarix(request):
    """Yuk tarixi"""
    yuklar = YukOmbori.objects.all().order_by('-kelgan_sana')
    
    q = request.GET.get('q', '')
    if q:
        yuklar = yuklar.filter(
            Q(kim_olib_keldi__icontains=q) |
            Q(telefon__icontains=q)
        )
    
    context = {
        'yuklar': yuklar,
        'qidiruv': q,
    }
    return render(request, 'app_ferma/yuk/yuk_tarix.html', context)


@login_required
def yuk_haridlar(request):
    """Sotilgan yuklar"""
    sotuvlar = YukSotuv.objects.all().order_by('-sotuv_sana')
    
    q = request.GET.get('q', '')
    if q:
        sotuvlar = sotuvlar.filter(
            Q(mijoz_ismi__icontains=q) |
            Q(mijoz_telefon__icontains=q)
        )
    
    jami_sotilgan = sotuvlar.aggregate(Sum('sotilgan_miqdor'))['sotilgan_miqdor__sum'] or 0
    jami_summa = sotuvlar.aggregate(Sum('umumiy_summa'))['umumiy_summa__sum'] or 0
    
    context = {
        'sotuvlar': sotuvlar,
        'jami_sotilgan': jami_sotilgan,
        'jami_summa': jami_summa,
        'qidiruv': q,
    }
    return render(request, 'app_ferma/yuk/yuk_haridlar.html', context)


@staff_member_required
def yuk_qoshish(request):
    """Yangi yuk qo'shish"""
    if request.method == 'POST':
        miqdor = request.POST.get('miqdor')
        kim_olib_keldi = request.POST.get('kim_olib_keldi')
        telefon = request.POST.get('telefon')
        izoh = request.POST.get('izoh')
        
        if miqdor and kim_olib_keldi:
            try:
                miqdor = int(miqdor)
                yuk = YukOmbori.objects.create(
                    kelgan_miqdor=miqdor,
                    kim_olib_keldi=kim_olib_keldi,
                    telefon=telefon,
                    izoh=izoh
                )
                messages.success(request, f"{miqdor} dona yuk qo'shildi!")
                return redirect('yuk_ombori')
            except Exception as e:
                messages.error(request, f"Xatolik: {str(e)}")
        else:
            messages.error(request, "Miqdor va kim olib kelganini kiriting!")
    
    return render(request, 'app_ferma/yuk/yuk_qoshish.html')


# ==================== YILLAR TARIXI ====================

@login_required
def yillar_tarixi(request):
    """Barcha yillar ro'yxati"""
    yillar = YilStatistikasi.objects.all().order_by('-yil')
    
    for yil in yillar:
        yil.yangilash()
    
    context = {
        'yillar': yillar,
    }
    return render(request, 'app_ferma/yuk/yillar_tarixi.html', context)


@login_required
def yil_tafsilotlari(request, yil):
    """Tanlangan yil tafsilotlari"""
    yil_obj = get_object_or_404(YilStatistikasi, yil=yil)
    yil_obj.yangilash()
    
    yuklar = YukOmbori.objects.filter(kelgan_sana__year=yil).order_by('-kelgan_sana')
    sotuvlar = YukSotuv.objects.filter(sotuv_sana__year=yil).order_by('-sotuv_sana')
    
    q = request.GET.get('q', '')
    if q:
        yuklar = yuklar.filter(
            Q(kim_olib_keldi__icontains=q) |
            Q(telefon__icontains=q)
        )
        sotuvlar = sotuvlar.filter(
            Q(mijoz_ismi__icontains=q) |
            Q(mijoz_telefon__icontains=q)
        )
    
    jami_kelgan = yuklar.aggregate(Sum('kelgan_miqdor'))['kelgan_miqdor__sum'] or 0
    jami_sotilgan = sotuvlar.aggregate(Sum('sotilgan_miqdor'))['sotilgan_miqdor__sum'] or 0
    
    context = {
        'yil': yil_obj,
        'yuklar': yuklar,
        'sotuvlar': sotuvlar,
        'jami_kelgan': jami_kelgan,
        'jami_sotilgan': jami_sotilgan,
        'jami_qolgan': jami_kelgan - jami_sotilgan,
        'qidiruv': q,
    }
    return render(request, 'app_ferma/yuk/yil_tafsilotlari.html', context)


@staff_member_required
def yangi_yil_yaratish(request):
    """Admin yangi yil yaratishi"""
    from django.utils import timezone
    
    if request.method == 'POST':
        try:
            current_year = timezone.now().year
            next_year = current_year + 1
            new_year, created = YilStatistikasi.objects.get_or_create(yil=next_year)
            if created:
                new_year.save()
            messages.success(request, f"✅ {next_year} yilga muvaffaqiyatli o'tildi!")
            return redirect('yillar_tarixi')
        except Exception as e:
            messages.error(request, f"Xatolik: {str(e)}")
    
    current_year = timezone.now().year
    next_year = current_year + 1
    
    context = {
        'current_year': current_year,
        'next_year': next_year,
    }
    return render(request, 'app_ferma/yuk/yangi_yil.html', context)
# ==================== BOSHLIQ CHIQIMLARI ====================

@login_required
def boshliq_chiqimlar(request, boshliq_id):
    """Boshliq chiqimlari sahifasi"""
    from decimal import Decimal
    from django.db.models import Sum, Q
    
    boshliq = get_object_or_404(Boshliq, id=boshliq_id)
    
    # Statistikani yangilash
    statistika, created = BoshliqChiqimStatistikasi.objects.get_or_create(boshliq=boshliq)
    statistika.yangilash()
    
    # Chiqimlar
    chiqimlar = boshliq.chiqimlar.all().order_by('-chiqim_sana')
    
    # Qidiruv
    q = request.GET.get('q', '')
    tur = request.GET.get('tur', '')
    
    if q:
        if tur == 'sana':
            try:
                from datetime import datetime
                sana = datetime.strptime(q, '%d.%m.%Y')
                chiqimlar = chiqimlar.filter(
                    chiqim_sana__date=sana.date()
                )
            except:
                pass
        elif tur == 'ism':
            chiqimlar = chiqimlar.filter(
                Q(kimga__icontains=q)
            )
        elif tur == 'pul':
            try:
                pul = Decimal(q)
                chiqimlar = chiqimlar.filter(
                    Q(summa__icontains=q)
                )
            except:
                pass
        else:
            chiqimlar = chiqimlar.filter(
                Q(kimga__icontains=q) |
                Q(nima_uchun__icontains=q)
            )
    
    context = {
        'boshliq': boshliq,
        'chiqimlar': chiqimlar,
        'statistika': statistika,
        'qidiruv': q,
        'tur': tur,
    }
    return render(request, 'app_ferma/boshliq/chiqimlar.html', context)


@staff_member_required
def boshliq_chiqim_qoshish(request, boshliq_id):
    """Boshliq chiqim qo'shish"""
    boshliq = get_object_or_404(Boshliq, id=boshliq_id)
    
    if request.method == 'POST':
        try:
            kimga = request.POST.get('kimga', '').strip()
            nima_uchun = request.POST.get('nima_uchun', '').strip()
            summa = request.POST.get('summa', '0')
            valyuta = request.POST.get('valyuta', 'uzs')
            qarz = request.POST.get('qarz') == 'on'
            eslatma = request.POST.get('eslatma', '').strip()
            
            if not kimga:
                messages.error(request, "Kimga berilganini kiriting!")
                return redirect('boshliq_chiqim_qoshish', boshliq_id=boshliq_id)
            
            if not nima_uchun:
                messages.error(request, "Nima uchun berilganini kiriting!")
                return redirect('boshliq_chiqim_qoshish', boshliq_id=boshliq_id)
            
            summa = Decimal(summa)
            if summa <= 0:
                messages.error(request, "Summa 0 dan katta bo'lishi kerak!")
                return redirect('boshliq_chiqim_qoshish', boshliq_id=boshliq_id)
            
            chiqim = BoshliqChiqim.objects.create(
                boshliq=boshliq,
                kimga=kimga,
                nima_uchun=nima_uchun,
                summa=summa,
                valyuta=valyuta,
                qarz=qarz,
                eslatma=eslatma
            )
            
            # Statistikani yangilash
            statistika, _ = BoshliqChiqimStatistikasi.objects.get_or_create(boshliq=boshliq)
            statistika.yangilash()
            
            valyuta_nomi = 'Dollar (USD)' if valyuta == 'usd' else "So'm (UZS)"
            messages.success(
                request,
                f"✅ {summa:,.2f} {valyuta_nomi} chiqim qo'shildi! "
                f"{'Qarz' if qarz else 'Chiqim'}"
            )
            return redirect('boshliq_chiqimlar', boshliq_id=boshliq_id)
            
        except Exception as e:
            messages.error(request, f"Xatolik: {str(e)}")
            return redirect('boshliq_chiqim_qoshish', boshliq_id=boshliq_id)
    
    return render(request, 'app_ferma/boshliq/chiqim_qoshish.html', {
        'boshliq': boshliq,
        'title': f"{boshliq.ism} - Chiqim qo'shish"
    })


@staff_member_required
def boshliq_chiqim_tahrirlash(request, chiqim_id):
    """Boshliq chiqimini tahrirlash"""
    chiqim = get_object_or_404(BoshliqChiqim, id=chiqim_id)
    boshliq = chiqim.boshliq
    
    if request.method == 'POST':
        try:
            kimga = request.POST.get('kimga', '').strip()
            nima_uchun = request.POST.get('nima_uchun', '').strip()
            summa = request.POST.get('summa', '0')
            valyuta = request.POST.get('valyuta', 'uzs')
            qarz = request.POST.get('qarz') == 'on'
            eslatma = request.POST.get('eslatma', '').strip()
            
            if not kimga:
                messages.error(request, "Kimga berilganini kiriting!")
                return redirect('boshliq_chiqim_tahrirlash', chiqim_id=chiqim_id)
            
            if not nima_uchun:
                messages.error(request, "Nima uchun berilganini kiriting!")
                return redirect('boshliq_chiqim_tahrirlash', chiqim_id=chiqim_id)
            
            summa = Decimal(summa)
            if summa <= 0:
                messages.error(request, "Summa 0 dan katta bo'lishi kerak!")
                return redirect('boshliq_chiqim_tahrirlash', chiqim_id=chiqim_id)
            
            chiqim.kimga = kimga
            chiqim.nima_uchun = nima_uchun
            chiqim.summa = summa
            chiqim.valyuta = valyuta
            chiqim.qarz = qarz
            chiqim.eslatma = eslatma
            chiqim.save()
            
            # Statistikani yangilash
            statistika, _ = BoshliqChiqimStatistikasi.objects.get_or_create(boshliq=boshliq)
            statistika.yangilash()
            
            messages.success(request, "✅ Chiqim muvaffaqiyatli yangilandi!")
            return redirect('boshliq_chiqimlar', boshliq_id=boshliq.id)
            
        except Exception as e:
            messages.error(request, f"Xatolik: {str(e)}")
            return redirect('boshliq_chiqim_tahrirlash', chiqim_id=chiqim_id)
    
    return render(request, 'app_ferma/boshliq/chiqim_tahrirlash.html', {
        'chiqim': chiqim,
        'boshliq': boshliq,
        'title': f"{boshliq.ism} - Chiqim tahrirlash"
    })


@staff_member_required
def boshliq_chiqim_ochirish(request, chiqim_id):
    """Boshliq chiqimini o'chirish"""
    chiqim = get_object_or_404(BoshliqChiqim, id=chiqim_id)
    boshliq = chiqim.boshliq
    
    if request.method == 'POST':
        try:
            chiqim.delete()
            
            # Statistikani yangilash
            statistika, _ = BoshliqChiqimStatistikasi.objects.get_or_create(boshliq=boshliq)
            statistika.yangilash()
            
            messages.success(request, "✅ Chiqim o'chirildi!")
            return redirect('boshliq_chiqimlar', boshliq_id=boshliq.id)
            
        except Exception as e:
            messages.error(request, f"Xatolik: {str(e)}")
            return redirect('boshliq_chiqimlar', boshliq_id=boshliq.id)
    
    return redirect('boshliq_chiqimlar', boshliq_id=boshliq.id)


@staff_member_required
def boshliq_chiqim_qaytarish(request, chiqim_id):
    """Qarzni qaytarish (qarz tugatish)"""
    chiqim = get_object_or_404(BoshliqChiqim, id=chiqim_id)
    boshliq = chiqim.boshliq
    
    if request.method == 'POST':
        try:
            from django.utils import timezone
            
            if not chiqim.qarz:
                messages.error(request, "Bu chiqim qarz emas!")
                return redirect('boshliq_chiqimlar', boshliq_id=boshliq.id)
            
            if chiqim.qaytarilgan:
                messages.error(request, "Bu qarz allaqachon qaytarilgan!")
                return redirect('boshliq_chiqimlar', boshliq_id=boshliq.id)
            
            chiqim.qaytarilgan = True
            chiqim.qaytarilgan_sana = timezone.now()
            chiqim.save()
            
            # Statistikani yangilash
            statistika, _ = BoshliqChiqimStatistikasi.objects.get_or_create(boshliq=boshliq)
            statistika.yangilash()
            
            valyuta_nomi = 'Dollar' if chiqim.valyuta == 'usd' else "So'm"
            messages.success(
                request,
                f"✅ {chiqim.summa:,.2f} {valyuta_nomi} qarz qaytarildi!"
            )
            return redirect('boshliq_chiqimlar', boshliq_id=boshliq.id)
            
        except Exception as e:
            messages.error(request, f"Xatolik: {str(e)}")
            return redirect('boshliq_chiqimlar', boshliq_id=boshliq.id)
    
    return redirect('boshliq_chiqimlar', boshliq_id=boshliq.id)


# ==================== BOSHLIQLAR RO'YXATI ====================

@login_required
def boshliqlar_royxati(request):
    boshliqlar = Boshliq.objects.all().order_by('ism')
    
    for boshliq in boshliqlar:
        statistika, created = BoshliqChiqimStatistikasi.objects.get_or_create(boshliq=boshliq)
        statistika.yangilash()
        
        boshliq.jami_chiqim_uzs = statistika.jami_chiqim_uzs
        boshliq.jami_chiqim_usd = statistika.jami_chiqim_usd
        boshliq.jami_qarz_uzs = statistika.jami_qarz_uzs
        boshliq.jami_qarz_usd = statistika.jami_qarz_usd
        # ✅ modeldan emas, to'g'ridan hisoblaymiz
        boshliq.chiqimlar_soni = boshliq.chiqimlar.count()
        boshliq.qarzlar_soni = boshliq.chiqimlar.filter(qarz=True, qaytarilgan=False).count()
    
    context = {
        'boshliqlar': boshliqlar,
    }
    return render(request, 'app_ferma/index.html', context)

# ==================== CHIQIMLAR RO'YXATI ====================
@login_required
def chiqim_royxati(request):
    """Barcha chiqimlar ro'yxati - OPSHI CHIQIM = SOTUV - CHIQIM - QARZ"""
    from decimal import Decimal
    from django.db.models import Sum, Q
    
    # 1. CHIQIMLAR
    if request.user.is_staff:
        chiqimlar = BoshliqChiqim.objects.all().order_by('-chiqim_sana')
    else:
        chiqimlar = BoshliqChiqim.objects.filter(
            Q(user=request.user) | Q(user__isnull=True)
        ).order_by('-chiqim_sana')
    
    # Qidiruv
    q = request.GET.get('q', '')
    tur = request.GET.get('tur', '')
    korinish = request.GET.get('korinish', 'barchasi_uzs')
    
    if q:
        if tur == 'sana':
            try:
                from datetime import datetime
                sana = datetime.strptime(q, '%d.%m.%Y')
                chiqimlar = chiqimlar.filter(
                    chiqim_sana__date=sana.date()
                )
            except:
                pass
        elif tur == 'ism':
            chiqimlar = chiqimlar.filter(
                Q(kimga__icontains=q) |
                Q(boshliq__ism__icontains=q) |
                Q(boshliq__familiya__icontains=q)
            )
        elif tur == 'pul':
            try:
                pul = Decimal(q)
                chiqimlar = chiqimlar.filter(summa=pul)
            except:
                pass
        else:
            chiqimlar = chiqimlar.filter(
                Q(kimga__icontains=q) |
                Q(nima_uchun__icontains=q) |
                Q(boshliq__ism__icontains=q) |
                Q(boshliq__familiya__icontains=q)
            )
    
    # ===== 2. SOTUV SUMMASI =====
    jami_sotuv_uzs = UzumSotuv.jami_sotuv_summa()
    
    # ===== 3. CHIQIMLAR (qarz=False) =====
    chiqim_uzs = chiqimlar.filter(
        valyuta='uzs',
        qarz=False,
        qaytarilgan=False
    ).aggregate(jami=Sum('summa'))['jami'] or Decimal('0')
    
    chiqim_usd = chiqimlar.filter(
        valyuta='usd',
        qarz=False,
        qaytarilgan=False
    ).aggregate(jami=Sum('summa'))['jami'] or Decimal('0')
    
    # ===== 4. QARZLAR (qarz=True) =====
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
    
    # ===== 5. JAMI CHIQIM (CHIQIM + QARZ) =====
    jami_chiqim_uzs = chiqim_uzs + qarz_uzs  # CHIQIM + QARZ
    jami_chiqim_usd = chiqim_usd + qarz_usd  # CHIQIM + QARZ
    
    # ===== 6. OPSHI CHIQIM = SOTUV - CHIQIM - QARZ =====
    umumiy_chiqim_uzs = jami_sotuv_uzs - chiqim_uzs - qarz_uzs
    umumiy_chiqim_usd = Decimal('0') - chiqim_usd - qarz_usd
    
    # ===== 7. BARCHA TABLAR UCHUN =====
    # "Hammasi" da CHIQIM + QARZ ko'rsatiladi
    barchasi_uzs = chiqim_uzs + qarz_uzs  # CHIQIM + QARZ
    barchasi_uzs_qarz = qarz_uzs
    barchasi_usd = chiqim_usd + qarz_usd  # CHIQIM + QARZ
    barchasi_usd_qarz = qarz_usd
    
    # Mening chiqimlarim
    men_chiqimlar = chiqimlar.filter(user=request.user)
    men_chiqim_uzs = men_chiqimlar.filter(
        valyuta='uzs',
        qarz=False,
        qaytarilgan=False
    ).aggregate(jami=Sum('summa'))['jami'] or Decimal('0')
    
    men_qarz_uzs = men_chiqimlar.filter(
        valyuta='uzs',
        qarz=True,
        qaytarilgan=False
    ).aggregate(jami=Sum('summa'))['jami'] or Decimal('0')
    
    men_chiqim_usd = men_chiqimlar.filter(
        valyuta='usd',
        qarz=False,
        qaytarilgan=False
    ).aggregate(jami=Sum('summa'))['jami'] or Decimal('0')
    
    men_qarz_usd = men_chiqimlar.filter(
        valyuta='usd',
        qarz=True,
        qaytarilgan=False
    ).aggregate(jami=Sum('summa'))['jami'] or Decimal('0')
    
    # "Mening" da CHIQIM + QARZ ko'rsatiladi
    men_uzs = men_chiqim_uzs + men_qarz_uzs  # CHIQIM + QARZ
    men_uzs_qarz = men_qarz_uzs
    men_usd = men_chiqim_usd + men_qarz_usd  # CHIQIM + QARZ
    men_usd_qarz = men_qarz_usd
    
    # Chiqimlar soni
    chiqimlar_soni = chiqimlar.filter(qaytarilgan=False, qarz=False).count()
    qarzlar_soni = chiqimlar.filter(qarz=True, qaytarilgan=False).count()
    men_chiqimlar_soni = men_chiqimlar.filter(qaytarilgan=False, qarz=False).count()
    
    # ===== FILTRLASH =====
    if korinish == 'men_uzs':
        chiqimlar = men_chiqimlar.filter(valyuta='uzs')
    elif korinish == 'men_usd':
        chiqimlar = men_chiqimlar.filter(valyuta='usd')
    elif korinish == 'barchasi_usd':
        chiqimlar = chiqimlar.filter(valyuta='usd')
    else:
        chiqimlar = chiqimlar.filter(valyuta='uzs')
    
    context = {
        'chiqimlar': chiqimlar,
        # OPSHI CHIQIM (SOTUV - CHIQIM - QARZ)
        'umumiy_chiqim_uzs': umumiy_chiqim_uzs,
        'umumiy_chiqim_usd': umumiy_chiqim_usd,
        'umumiy_qarz_uzs': qarz_uzs,
        'umumiy_qarz_usd': qarz_usd,
        'chiqimlar_soni': chiqimlar_soni,
        'qarzlar_soni': qarzlar_soni,
        'men_chiqimlar_soni': men_chiqimlar_soni,
        # Jami sotuv
        'jami_sotuv_uzs': jami_sotuv_uzs,
        # TABLAR UCHUN (CHIQIM + QARZ)
        'barchasi_uzs': barchasi_uzs,
        'barchasi_uzs_qarz': barchasi_uzs_qarz,
        'barchasi_usd': barchasi_usd,
        'barchasi_usd_qarz': barchasi_usd_qarz,
        'men_uzs': men_uzs,
        'men_uzs_qarz': men_uzs_qarz,
        'men_usd': men_usd,
        'men_usd_qarz': men_usd_qarz,
        # Qidiruv
        'qidiruv': q,
        'tur': tur,
        'korinish': korinish,
    }
    return render(request, 'app_ferma/boshliq/chiqim_royxati.html', context)

# ==================== CHIQIM QO'SHISH ====================
@login_required
def chiqim_qoshish(request):
    if request.method == 'POST':
        try:
            boshliq = Boshliq.objects.first()
            if not boshliq:
                messages.error(request, "Boshliq topilmadi!")
                return redirect('chiqim_qoshish')

            kimga = request.POST.get('kimga', '').strip()
            nima_uchun = request.POST.get('nima_uchun', '').strip()
            summa = request.POST.get('summa', '0')
            valyuta = request.POST.get('valyuta', 'uzs')
            qarz = request.POST.get('qarz') == 'on'
            eslatma = request.POST.get('eslatma', '').strip()

            if not kimga:
                messages.error(request, "Kimga berilganini kiriting!")
                return redirect('chiqim_qoshish')
            if not nima_uchun:
                messages.error(request, "Nima uchun berilganini kiriting!")
                return redirect('chiqim_qoshish')

            summa = Decimal(summa)
            if summa <= 0:
                messages.error(request, "Summa 0 dan katta bo'lishi kerak!")
                return redirect('chiqim_qoshish')

            chiqim = BoshliqChiqim.objects.create(
                boshliq=boshliq,
                user=request.user,  # ✅ login qilgan user
                kimga=kimga,
                nima_uchun=nima_uchun,
                summa=summa,
                valyuta=valyuta,
                qarz=qarz,
                eslatma=eslatma if eslatma else None
            )

            messages.success(request, f"✅ {summa:,.2f} chiqim qo'shildi!")
            return redirect('chiqim_royxati')

        except Exception as e:
            messages.error(request, f"Xatolik: {str(e)}")
            return redirect('chiqim_qoshish')

    return render(request, 'app_ferma/boshliq/chiqim_qoshish.html', {})

# ==================== CHIQIM TAHRIRLASH ====================
@login_required
def chiqim_tahrirlash(request, chiqim_id):
    chiqim = get_object_or_404(BoshliqChiqim, id=chiqim_id)
    
    # ✅ Faqat o'z chiqimini yoki admin tahrirlay oladi
    if chiqim.user != request.user and not request.user.is_staff:
        messages.error(request, "Siz bu chiqimni tahrirlash huquqiga ega emassiz!")
        return redirect('chiqim_royxati')

    if request.method == 'POST':
        try:
            kimga = request.POST.get('kimga', '').strip()
            nima_uchun = request.POST.get('nima_uchun', '').strip()
            summa = request.POST.get('summa', '0')
            valyuta = request.POST.get('valyuta', 'uzs')
            qarz = request.POST.get('qarz') == 'on'
            eslatma = request.POST.get('eslatma', '').strip()

            if not kimga:
                messages.error(request, "Kimga berilganini kiriting!")
                return redirect('chiqim_tahrirlash', chiqim_id=chiqim_id)
            if not nima_uchun:
                messages.error(request, "Nima uchun berilganini kiriting!")
                return redirect('chiqim_tahrirlash', chiqim_id=chiqim_id)

            summa = Decimal(summa)
            if summa <= 0:
                messages.error(request, "Summa 0 dan katta bo'lishi kerak!")
                return redirect('chiqim_tahrirlash', chiqim_id=chiqim_id)

            chiqim.kimga = kimga
            chiqim.nima_uchun = nima_uchun
            chiqim.summa = summa
            chiqim.valyuta = valyuta
            chiqim.qarz = qarz
            chiqim.eslatma = eslatma
            chiqim.save()

            messages.success(request, "✅ Chiqim yangilandi!")
            return redirect('chiqim_royxati')

        except Exception as e:
            messages.error(request, f"Xatolik: {str(e)}")
            return redirect('chiqim_tahrirlash', chiqim_id=chiqim_id)

    context = {
        'chiqim': chiqim,
        'title': 'Chiqim tahrirlash',
    }
    return render(request, 'app_ferma/boshliq/chiqim_qoshish.html', context)


# ==================== CHIQIM O'CHIRISH ====================
@login_required
def chiqim_ochirish(request, chiqim_id):
    chiqim = get_object_or_404(BoshliqChiqim, id=chiqim_id)
    
    # ✅ Faqat o'z chiqimini yoki admin o'chira oladi
    if chiqim.user != request.user and not request.user.is_staff:
        messages.error(request, "Siz bu chiqimni o'chirish huquqiga ega emassiz!")
        return redirect('chiqim_royxati')
    
    if request.method == 'POST':
        try:
            chiqim.delete()
            
            # Statistikani yangilash
            statistika, _ = BoshliqChiqimStatistikasi.objects.get_or_create(boshliq=chiqim.boshliq)
            statistika.yangilash()
            
            messages.success(request, "✅ Chiqim o'chirildi!")
            return redirect('chiqim_royxati')
            
        except Exception as e:
            messages.error(request, f"Xatolik: {str(e)}")
            return redirect('chiqim_royxati')
    
    return redirect('chiqim_royxati')


# ==================== CHIQIM QAYTARISH ====================
@login_required
def chiqim_qaytarish(request, chiqim_id):
    chiqim = get_object_or_404(BoshliqChiqim, id=chiqim_id)
    
    # ✅ Faqat o'z qarzini yoki admin qaytara oladi
    if chiqim.user != request.user and not request.user.is_staff:
        messages.error(request, "Siz bu qarzni qaytarish huquqiga ega emassiz!")
        return redirect('chiqim_royxati')
    
    if request.method == 'POST':
        try:
            from django.utils import timezone
            
            if not chiqim.qarz:
                messages.error(request, "Bu chiqim qarz emas!")
                return redirect('chiqim_royxati')
            
            if chiqim.qaytarilgan:
                messages.error(request, "Bu qarz allaqachon qaytarilgan!")
                return redirect('chiqim_royxati')
            
            chiqim.qaytarilgan = True
            chiqim.qaytarilgan_sana = timezone.now()
            chiqim.save()
            
            # Statistikani yangilash
            statistika, _ = BoshliqChiqimStatistikasi.objects.get_or_create(boshliq=chiqim.boshliq)
            statistika.yangilash()
            
            valyuta_nomi = 'Dollar' if chiqim.valyuta == 'usd' else "So'm"
            messages.success(
                request,
                f"✅ {chiqim.summa:,.2f} {valyuta_nomi} qarz qaytarildi!"
            )
            return redirect('chiqim_royxati')
            
        except Exception as e:
            messages.error(request, f"Xatolik: {str(e)}")
            return redirect('chiqim_royxati')
    
    return redirect('chiqim_royxati')


# ==================== BOG'BON CHIQIM STATISTIKASI ====================

@login_required
def bogbon_chiqim_statistika(request):
    """Barcha bog'bonlarning chiqim va sotuv statistikasi"""
    from decimal import Decimal
    from django.db.models import Sum, Q
    
    bogbonlar = Bogbon.objects.filter(aktiv=True).order_by('ism')
    
    for bogbon in bogbonlar:
        # Statistikani yangilash
        statistika, created = BogbonChiqimStatistikasi.objects.get_or_create(bogbon=bogbon)
        statistika.yangilash()
        
        # Bog'bon obyektiga statistikani qo'shamiz
        bogbon.chiqim_stat = statistika
    
    # Jami statistikalar
    jami_sotuv_uzs = sum([b.chiqim_stat.jami_sotuv_uzs for b in bogbonlar if hasattr(b, 'chiqim_stat')], Decimal('0'))
    jami_sotuv_usd = sum([b.chiqim_stat.jami_sotuv_usd for b in bogbonlar if hasattr(b, 'chiqim_stat')], Decimal('0'))
    jami_chiqim_uzs = sum([b.chiqim_stat.jami_chiqim_uzs for b in bogbonlar if hasattr(b, 'chiqim_stat')], Decimal('0'))
    jami_chiqim_usd = sum([b.chiqim_stat.jami_chiqim_usd for b in bogbonlar if hasattr(b, 'chiqim_stat')], Decimal('0'))
    jami_qarz_uzs = sum([b.chiqim_stat.jami_qarz_uzs for b in bogbonlar if hasattr(b, 'chiqim_stat')], Decimal('0'))
    jami_qarz_usd = sum([b.chiqim_stat.jami_qarz_usd for b in bogbonlar if hasattr(b, 'chiqim_stat')], Decimal('0'))
    jami_sof_foyda_uzs = sum([b.chiqim_stat.sof_foyda_uzs for b in bogbonlar if hasattr(b, 'chiqim_stat')], Decimal('0'))
    jami_sof_foyda_usd = sum([b.chiqim_stat.sof_foyda_usd for b in bogbonlar if hasattr(b, 'chiqim_stat')], Decimal('0'))
    
    context = {
        'bogbonlar': bogbonlar,
        'jami_sotuv_uzs': jami_sotuv_uzs,
        'jami_sotuv_usd': jami_sotuv_usd,
        'jami_chiqim_uzs': jami_chiqim_uzs,
        'jami_chiqim_usd': jami_chiqim_usd,
        'jami_qarz_uzs': jami_qarz_uzs,
        'jami_qarz_usd': jami_qarz_usd,
        'jami_sof_foyda_uzs': jami_sof_foyda_uzs,
        'jami_sof_foyda_usd': jami_sof_foyda_usd,
    }
    return render(request, 'app_ferma/bogbon/chiqim_statistika.html', context)


# ==================== KARZINKA / YASHIK VIEWS ====================

@login_required
def karzinka_ombori(request):
    """Karzinka va yashik ombori - barcha funksiyalar bitta sahifada"""
    from decimal import Decimal
    from django.db.models import Sum, Q
    
    # Faqat admin ko'ra oladi
    if not request.user.is_staff:
        messages.error(request, "Bu sahifani faqat adminlar ko'ra oladi!")
        return redirect('index')
    
    # ===== POST so'rovi: Bog'borga berish =====
    if request.method == 'POST':
        try:
            tur_id = request.POST.get('tur_id')
            bogbon_id = request.POST.get('bogbon_id')
            boshliq_id = request.POST.get('boshliq_id')
            miqdor = request.POST.get('miqdor')
            izoh = request.POST.get('izoh', '').strip()
            
            if not tur_id or not bogbon_id or not miqdor:
                messages.error(request, "Barcha majburiy maydonlarni to'ldiring!")
                return redirect('karzinka_ombori')
            
            # Tur bo'yicha ombordan qidirish
            tur = get_object_or_404(KarzinkaTuri, id=tur_id, aktiv=True)
            
            # Shu turdagi ombordagi qolgan miqdorni hisoblash
            ombor = KarzinkaOmbori.objects.filter(
                karzinka_turi=tur,
                is_active=True
            ).first()
            
            if not ombor:
                messages.error(request, f"Bu turdagi ({tur.nomi}) omborda mavjud emas!")
                return redirect('karzinka_ombori')
            
            miqdor = int(miqdor)
            
            if miqdor > ombor.qolgan_miqdor:
                messages.error(request, f"Yetarlicha karzinka/yashik yo'q! Qolgan: {ombor.qolgan_miqdor} dona")
                return redirect('karzinka_ombori')
            
            bogbon = get_object_or_404(Bogbon, id=bogbon_id)
            boshliq = None
            if boshliq_id:
                boshliq = get_object_or_404(Boshliq, id=boshliq_id)
            
            # Sotuv yozuvini yaratish
            sotuv = KarzinkaSotuv.objects.create(
                karzinka_ombor=ombor,
                karzinka_turi=tur,
                bogbon=bogbon,
                boshliq=boshliq,
                sotilgan_miqdor=miqdor,
                narx=Decimal('0'),
                izoh=izoh
            )
            
            messages.success(
                request,
                f"✅ {bogbon.toliq_ism} ga {miqdor} dona {tur.nomi} berildi! "
                f"(Vazn: {sotuv.vazn_kg:.2f} kg)"
            )
            return redirect('karzinka_ombori')
            
        except Exception as e:
            messages.error(request, f"Xatolik: {str(e)}")
            return redirect('karzinka_ombori')
    
    # ===== GET so'rovi: Sahifani ko'rsatish =====
    
    # BARCHA TURLAR
    turlar = KarzinkaTuri.objects.filter(aktiv=True).order_by('tur', 'razmer')
    
    # OMBOR
    omborlar = KarzinkaOmbori.objects.filter(is_active=True).order_by('-kelgan_sana')
    
    # BOG'BONLAR
    bogbonlar = Bogbon.objects.filter(aktiv=True).order_by('ism')
    
    # BOSHLIQLAR
    boshliqlar = Boshliq.objects.all().order_by('ism')
    
    # STATISTIKA
    jami_kelgan = omborlar.aggregate(Sum('kelgan_miqdor'))['kelgan_miqdor__sum'] or 0
    jami_sotilgan = omborlar.aggregate(Sum('sotilgan_miqdor'))['sotilgan_miqdor__sum'] or 0
    jami_qolgan = jami_kelgan - jami_sotilgan
    
    context = {
        'turlar': turlar,
        'omborlar': omborlar,
        'bogbonlar': bogbonlar,
        'boshliqlar': boshliqlar,
        'jami_kelgan': jami_kelgan,
        'jami_sotilgan': jami_sotilgan,
        'jami_qolgan': jami_qolgan,
    }
    return render(request, 'app_ferma/karzinka/karzinka_ombori.html', context)

@staff_member_required
def karzinka_qoshish(request):
    """Karzinka yoki yashik qo'shish"""
    if request.method == 'POST':
        try:
            tur_id = request.POST.get('tur_id')
            kelgan_miqdor = request.POST.get('kelgan_miqdor')
            kim_olib_keldi = request.POST.get('kim_olib_keldi', '').strip()
            telefon = request.POST.get('telefon', '').strip()
            narx = request.POST.get('narx', '0')
            izoh = request.POST.get('izoh', '').strip()
            
            if not tur_id:
                messages.error(request, "Karzinka/Yashik turini tanlang!")
                return redirect('karzinka_qoshish')
            
            if not kelgan_miqdor:
                messages.error(request, "Miqdorni kiriting!")
                return redirect('karzinka_qoshish')
            
            tur = get_object_or_404(KarzinkaTuri, id=tur_id)
            miqdor = int(kelgan_miqdor)
            narx = Decimal(narx) if narx else Decimal('0')
            
            ombor = KarzinkaOmbori.objects.create(
                karzinka_turi=tur,
                kelgan_miqdor=miqdor,
                kim_olib_keldi=kim_olib_keldi,
                telefon=telefon,
                narx=narx,
                izoh=izoh
            )
            
            messages.success(
                request,
                f"✅ {miqdor} dona {tur} qo'shildi! (Jami vazn: {ombor.umumiy_vazn_kg:.2f} kg)"
            )
            return redirect('karzinka_ombori')
            
        except Exception as e:
            messages.error(request, f"Xatolik: {str(e)}")
            return redirect('karzinka_qoshish')
    
    turlar = KarzinkaTuri.objects.filter(aktiv=True).order_by('tur', 'razmer')
    context = {
        'turlar': turlar,
        'title': 'Karzinka/Yashik qo\'shish'
    }
    return render(request, 'app_ferma/karzinka/karzinka_qoshish.html', context)


@staff_member_required
def karzinka_bogbonga_berish(request):
    """Bog'borga karzinka/yashik berish"""
    if request.method == 'POST':
        try:
            ombor_id = request.POST.get('ombor_id')
            bogbon_id = request.POST.get('bogbon_id')
            boshliq_id = request.POST.get('boshliq_id')
            miqdor = request.POST.get('miqdor')
            narx = request.POST.get('narx', '0')
            izoh = request.POST.get('izoh', '').strip()
            
            if not ombor_id or not bogbon_id or not miqdor:
                messages.error(request, "Barcha majburiy maydonlarni to'ldiring!")
                return redirect('karzinka_bogbonga_berish')
            
            ombor = get_object_or_404(KarzinkaOmbori, id=ombor_id)
            bogbon = get_object_or_404(Bogbon, id=bogbon_id)
            boshliq = None
            if boshliq_id:
                boshliq = get_object_or_404(Boshliq, id=boshliq_id)
            
            miqdor = int(miqdor)
            
            if miqdor > ombor.qolgan_miqdor:
                messages.error(request, f"Yetarlicha karzinka/yashik yo'q! Qolgan: {ombor.qolgan_miqdor} dona")
                return redirect('karzinka_bogbonga_berish')
            
            narx = Decimal(narx) if narx else Decimal('0')
            
            sotuv = KarzinkaSotuv.objects.create(
                karzinka_ombor=ombor,
                karzinka_turi=ombor.karzinka_turi,
                bogbon=bogbon,
                boshliq=boshliq,
                sotilgan_miqdor=miqdor,
                narx=narx,
                izoh=izoh
            )
            
            messages.success(
                request,
                f"✅ {bogbon.toliq_ism} ga {miqdor} dona {ombor.karzinka_turi} berildi! "
                f"(Vazn: {sotuv.vazn_kg:.2f} kg, Summa: {sotuv.umumiy_summa:,.0f} so'm)"
            )
            return redirect('karzinka_ombori')
            
        except Exception as e:
            messages.error(request, f"Xatolik: {str(e)}")
            return redirect('karzinka_bogbonga_berish')
    
    omborlar = KarzinkaOmbori.objects.filter(qolgan_miqdor__gt=0, is_active=True)
    bogbonlar = Bogbon.objects.filter(aktiv=True)
    boshliqlar = Boshliq.objects.all()
    
    context = {
        'omborlar': omborlar,
        'bogbonlar': bogbonlar,
        'boshliqlar': boshliqlar,
        'title': 'Bog\'borga berish'
    }
    return render(request, 'app_ferma/karzinka/karzinka_bogbonga_berish.html', context)

@staff_member_required
def karzinka_tahrirlash(request, pk):
    ombor = get_object_or_404(KarzinkaOmbori, pk=pk)
    
    if request.method == 'POST':
        try:
            tur_id = request.POST.get('tur_id')
            kelgan_miqdor = request.POST.get('kelgan_miqdor')
            kim_olib_keldi = request.POST.get('kim_olib_keldi', '').strip()
            telefon = request.POST.get('telefon', '').strip()
            narx = request.POST.get('narx', '0')
            izoh = request.POST.get('izoh', '').strip()
            
            if not tur_id or not kelgan_miqdor:
                messages.error(request, "Tur va miqdor majburiy!")
                return redirect('karzinka_tahrirlash', pk=pk)
            
            tur = get_object_or_404(KarzinkaTuri, id=tur_id)
            miqdor = int(kelgan_miqdor)
            narx = Decimal(narx) if narx else Decimal('0')
            
            # Eski ombor ma'lumotlarini yangilash
            ombor.karzinka_turi = tur
            ombor.kelgan_miqdor = miqdor
            ombor.kim_olib_keldi = kim_olib_keldi
            ombor.telefon = telefon
            ombor.narx = narx
            ombor.izoh = izoh
            ombor.save()
            
            messages.success(request, f"✅ {ombor} muvaffaqiyatli yangilandi!")
            return redirect('karzinka_ombori')
            
        except Exception as e:
            messages.error(request, f"Xatolik: {str(e)}")
            return redirect('karzinka_tahrirlash', pk=pk)
    
    turlar = KarzinkaTuri.objects.filter(aktiv=True).order_by('tur', 'razmer')
    context = {
        'ombor': ombor,
        'turlar': turlar,
        'title': 'Karzinka/Yashik tahrirlash'
    }
    return render(request, 'app_ferma/karzinka/karzinka_qoshish.html', context)


@staff_member_required
def karzinka_ochirish(request, pk):
    """Karzinka/yashik omboridan o'chirish"""
    ombor = get_object_or_404(KarzinkaOmbori, pk=pk)
    
    if request.method == 'POST':
        try:
            nomi = str(ombor)
            ombor.delete()
            messages.success(request, f"✅ {nomi} muvaffaqiyatli o'chirildi!")
        except Exception as e:
            messages.error(request, f"Xatolik: {str(e)}")
        return redirect('karzinka_ombori')
    
    return redirect('karzinka_ombori')

@staff_member_required
def karzinka_qaytarish(request, sotuv_id):
    """Karzinka/yashik qaytarish"""
    sotuv = get_object_or_404(KarzinkaSotuv, id=sotuv_id)
    
    if request.method == 'POST':
        try:
            from django.utils import timezone
            
            if sotuv.qaytarilgan:
                messages.error(request, "Bu karzinka/yashik allaqachon qaytarilgan!")
                return redirect('karzinka_ombori')
            
            sotuv.qaytarilgan = True
            sotuv.qaytarilgan_sana = timezone.now()
            sotuv.save()
            
            # Omborni yangilash
            ombor = sotuv.karzinka_ombor
            ombor.sotilgan_miqdor -= sotuv.sotilgan_miqdor
            ombor.qolgan_miqdor = ombor.kelgan_miqdor - ombor.sotilgan_miqdor
            if ombor.qolgan_miqdor < 0:
                ombor.qolgan_miqdor = 0
            ombor.save()
            
            messages.success(
                request,
                f"✅ {sotuv.sotilgan_miqdor} dona {sotuv.karzinka_turi} qaytarildi!"
            )
            return redirect('karzinka_ombori')
            
        except Exception as e:
            messages.error(request, f"Xatolik: {str(e)}")
            return redirect('karzinka_ombori')
    
    return redirect('karzinka_ombori')


@staff_member_required
def karzinka_sotuv_tahrirlash(request, pk):
    """Karzinka/yashik sotuvini tahrirlash"""
    sotuv = get_object_or_404(KarzinkaSotuv, pk=pk)
    
    if request.method == 'POST':
        try:
            miqdor = request.POST.get('miqdor')
            narx = request.POST.get('narx', '0')
            izoh = request.POST.get('izoh', '').strip()
            
            if not miqdor:
                messages.error(request, "Miqdorni kiriting!")
                return redirect('karzinka_sotuv_tahrirlash', pk=pk)
            
            eski_miqdor = sotuv.sotilgan_miqdor
            yangi_miqdor = int(miqdor)
            narx = Decimal(narx) if narx else Decimal('0')
            
            # Omborni yangilash
            ombor = sotuv.karzinka_ombor
            ombor.sotilgan_miqdor -= eski_miqdor
            ombor.sotilgan_miqdor += yangi_miqdor
            ombor.qolgan_miqdor = ombor.kelgan_miqdor - ombor.sotilgan_miqdor
            if ombor.qolgan_miqdor < 0:
                ombor.qolgan_miqdor = 0
            ombor.save()
            
            sotuv.sotilgan_miqdor = yangi_miqdor
            sotuv.narx = narx
            sotuv.vazn_kg = yangi_miqdor * sotuv.karzinka_turi.vazn_kg
            sotuv.umumiy_summa = yangi_miqdor * narx
            sotuv.izoh = izoh
            sotuv.save()
            
            messages.success(request, "✅ Sotuv muvaffaqiyatli yangilandi!")
            return redirect('karzinka_ombori')
            
        except Exception as e:
            messages.error(request, f"Xatolik: {str(e)}")
            return redirect('karzinka_sotuv_tahrirlash', pk=pk)
    
    context = {
        'sotuv': sotuv,
        'title': 'Sotuvni tahrirlash'
    }
    return render(request, 'app_ferma/karzinka/karzinka_sotuv_tahrirlash.html', context)


@staff_member_required
def karzinka_sotuv_ochirish(request, pk):
    """Karzinka/yashik sotuvini o'chirish"""
    sotuv = get_object_or_404(KarzinkaSotuv, pk=pk)
    
    if request.method == 'POST':
        try:
            nomi = str(sotuv)
            sotuv.delete()
            messages.success(request, f"✅ {nomi} muvaffaqiyatli o'chirildi!")
        except Exception as e:
            messages.error(request, f"Xatolik: {str(e)}")
        return redirect('karzinka_ombori')
    
    return redirect('karzinka_ombori')

@login_required
def karzinka_tarix(request):
    """Karzinka/Yashik berilganlar tarixi"""
    from decimal import Decimal
    from django.db.models import Sum, Q
    from django.core.paginator import Paginator
    
    # Faqat admin ko'ra oladi
    if not request.user.is_staff:
        messages.error(request, "Bu sahifani faqat adminlar ko'ra oladi!")
        return redirect('karzinka_ombori')
    
    sotuvlar = KarzinkaSotuv.objects.all().order_by('-sotuv_sana')
    
    # Qidiruv
    q = request.GET.get('q', '')
    tur = request.GET.get('tur', '')
    
    if q:
        sotuvlar = sotuvlar.filter(
            Q(bogbon__ism__icontains=q) |
            Q(bogbon__familiya__icontains=q) |
            Q(karzinka_turi__nomi__icontains=q) |
            Q(karzinka_turi__razmer__icontains=q)
        )
    
    if tur:
        sotuvlar = sotuvlar.filter(karzinka_turi__tur=tur)
    
    # Statistikalar
    jami_berilgan = sotuvlar.aggregate(jami=Sum('sotilgan_miqdor'))['jami'] or 0
    jami_qaytarilgan = sotuvlar.filter(qaytarilgan=True).aggregate(jami=Sum('sotilgan_miqdor'))['jami'] or 0
    jami_faol = jami_berilgan - jami_qaytarilgan
    
    # Sahifalash
    paginator = Paginator(sotuvlar, 50)
    page_number = request.GET.get('page', 1)
    sotuvlar_page = paginator.get_page(page_number)
    
    context = {
        'sotuvlar': sotuvlar_page,
        'jami_berilgan': jami_berilgan,
        'jami_qaytarilgan': jami_qaytarilgan,
        'jami_faol': jami_faol,
        'qidiruv': q,
        'tur': tur,
    }
    return render(request, 'app_ferma/karzinka/karzinka_tarix.html', context)

# ==================== API - KARZINKA / YASHIK TURLARI ====================

@staff_member_required
@csrf_exempt
def api_karzinka_tur_add(request):
    """API - Karzinka/Yashik turi qo'shish"""
    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'Faqat POST so\'rovi qabul qilinadi!'})
    
    try:
        data = json.loads(request.body)
        
        tur = data.get('tur', 'karzinka')
        nomi = data.get('nomi', '').strip()
        razmer = data.get('razmer', '').strip()
        vazn_kg = data.get('vazn_kg', 0.50)
        tavsif = data.get('tavsif', '').strip()
        
        if not nomi:
            return JsonResponse({'success': False, 'error': 'Nomi kiritilmagan!'})
        
        if not razmer:
            return JsonResponse({'success': False, 'error': 'Razmer tanlanmagan!'})
        
        vazn_kg = Decimal(str(vazn_kg))
        if vazn_kg <= 0:
            return JsonResponse({'success': False, 'error': 'Vazn 0 dan katta bo\'lishi kerak!'})
        
        # TURNI YARATISH
        karzinka_turi = KarzinkaTuri.objects.create(
            tur=tur,
            nomi=nomi,
            razmer=razmer,
            vazn_kg=vazn_kg,
            tavsif=tavsif,
            aktiv=True
        )
        
        return JsonResponse({
            'success': True,
            'id': karzinka_turi.id,
            'tur': karzinka_turi.tur,
            'message': f'✅ {nomi} turi muvaffaqiyatli qo\'shildi!'
        })
        
    except json.JSONDecodeError as e:
        return JsonResponse({'success': False, 'error': f'JSON xatosi: {str(e)}'})
    except Exception as e:
        return JsonResponse({'success': False, 'error': f'Server xatosi: {str(e)}'})


@staff_member_required
@csrf_exempt
def api_karzinka_tur_edit(request, pk):
    """API - Karzinka/Yashik turini tahrirlash"""
    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'Faqat POST so\'rovi qabul qilinadi!'})
    
    try:
        data = json.loads(request.body)
        tur_obj = get_object_or_404(KarzinkaTuri, pk=pk)
        
        tur = data.get('tur')
        nomi = data.get('nomi', '').strip()
        razmer = data.get('razmer', '').strip()
        vazn_kg = data.get('vazn_kg')
        tavsif = data.get('tavsif', '').strip()
        
        if nomi:
            tur_obj.nomi = nomi
        if razmer:
            tur_obj.razmer = razmer
        if tur:
            tur_obj.tur = tur
        if vazn_kg:
            tur_obj.vazn_kg = Decimal(str(vazn_kg))
        if tavsif is not None:
            tur_obj.tavsif = tavsif
        
        tur_obj.save()
        
        return JsonResponse({
            'success': True,
            'message': f'✅ {tur_obj.nomi} muvaffaqiyatli yangilandi!'
        })
        
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})


@staff_member_required
@csrf_exempt
def api_karzinka_tur_delete(request, pk):
    """API - Karzinka/Yashik turini o'chirish"""
    if request.method != 'DELETE':
        return JsonResponse({'success': False, 'error': 'Faqat DELETE so\'rovi qabul qilinadi!'})
    
    try:
        tur_obj = get_object_or_404(KarzinkaTuri, pk=pk)
        
        # Bog'langan omborlar borligini tekshirish
        if tur_obj.omborlar.filter(is_active=True).exists():
            return JsonResponse({
                'success': False, 
                'error': 'Bu turga bog\'langan omborlar mavjud! Avval ularni o\'chiring.'
            })
        
        nomi = tur_obj.nomi
        tur_obj.delete()
        
        return JsonResponse({
            'success': True,
            'message': f'✅ {nomi} muvaffaqiyatli o\'chirildi!'
        })
        
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})
    

@login_required
def karzinka_berilgan_yuklar(request):
    """Berilgan yuklar ro'yxati"""
    from decimal import Decimal
    from django.db.models import Sum, Q
    from django.core.paginator import Paginator
    
    # Faqat admin ko'ra oladi
    if not request.user.is_staff:
        messages.error(request, "Bu sahifani faqat adminlar ko'ra oladi!")
        return redirect('karzinka_ombori')
    
    sotuvlar = KarzinkaSotuv.objects.all().order_by('-sotuv_sana')
    
    # Qidiruv
    q = request.GET.get('q', '')
    tur = request.GET.get('tur', '')
    
    if q:
        sotuvlar = sotuvlar.filter(
            Q(bogbon__ism__icontains=q) |
            Q(bogbon__familiya__icontains=q) |
            Q(karzinka_turi__nomi__icontains=q) |
            Q(karzinka_turi__razmer__icontains=q)
        )
    
    if tur:
        sotuvlar = sotuvlar.filter(karzinka_turi__tur=tur)
    
    # Statistikalar
    jami_berilgan = sotuvlar.aggregate(jami=Sum('sotilgan_miqdor'))['jami'] or 0
    jami_qaytarilgan = sotuvlar.filter(qaytarilgan=True).aggregate(jami=Sum('sotilgan_miqdor'))['jami'] or 0
    jami_faol = jami_berilgan - jami_qaytarilgan
    
    # Sahifalash
    paginator = Paginator(sotuvlar, 50)
    page_number = request.GET.get('page', 1)
    sotuvlar_page = paginator.get_page(page_number)
    
    context = {
        'sotuvlar': sotuvlar_page,
        'jami_berilgan': jami_berilgan,
        'jami_qaytarilgan': jami_qaytarilgan,
        'jami_faol': jami_faol,
        'qidiruv': q,
        'tur': tur,
    }
    return render(request, 'app_ferma/karzinka/berilgan_yuklar.html', context)



# --------------------------------------------------------------------------------------------------------

@login_required
def yuk_tahrirlash(request, pk):
    """Yukni tahrirlash"""
    yuk = get_object_or_404(YukOmbori, pk=pk)

    if request.method == 'POST':
        yuk.kim_olib_keldi = request.POST.get('kim_olib_keldi')
        yuk.telefon = request.POST.get('telefon')
        yuk.kelgan_miqdor = int(request.POST.get('kelgan_miqdor'))
        yuk.sotilgan_miqdor = int(request.POST.get('sotilgan_miqdor'))
        yuk.qolgan_miqdor = yuk.kelgan_miqdor - yuk.sotilgan_miqdor

        if yuk.qolgan_miqdor < 0:
            messages.error(request, "Sotilgan miqdor kelgan miqdordan ko'p bo'lishi mumkin emas!")
            return render(request, 'app_ferma/yuk/yuk_edit.html', {'yuk': yuk})

        yuk.save()
        messages.success(request, "Yuk muvaffaqiyatli tahrirlandi!")
        return redirect('yuk_tarix')

    context = {'yuk': yuk}
    return render(request, 'app_ferma/yuk/yuk_edit.html', context)


@login_required
def yuk_ochirish(request, pk):
    """Yukni o'chirish"""
    yuk = get_object_or_404(YukOmbori, pk=pk)

    if request.method == 'POST':
        yuk.delete()
        messages.success(request, "Yuk muvaffaqiyatli o'chirildi!")
        return redirect('yuk_tarix')

    context = {'yuk': yuk}
    return render(request, 'app_ferma/yuk/yuk_delete.html', context)


# -----------------------------------------------------------------------------------------------


@login_required
def sotuv_tahrirlash(request, pk):
    """Sotuvni tahrirlash"""
    sotuv = get_object_or_404(YukSotuv, pk=pk)

    if request.method == 'POST':
        eski_miqdor = sotuv.sotilgan_miqdor  # eski qiymatni saqlab qo'yamiz
        yangi_miqdor = int(request.POST.get('sotilgan_miqdor'))
        farq = yangi_miqdor - eski_miqdor  # necha donaga o'zgargani

        # yukdagi qolgan miqdor yetarli emasligini tekshiramiz
        if farq > 0 and sotuv.yuk.qolgan_miqdor < farq:
            messages.error(request, "Omborda yetarli miqdor yo'q!")
            return render(request, 'app_ferma/yuk/sotuv_edit.html', {'sotuv': sotuv})

        sotuv.mijoz_ismi = request.POST.get('mijoz_ismi')
        sotuv.mijoz_telefon = request.POST.get('mijoz_telefon')
        sotuv.sotilgan_miqdor = yangi_miqdor
        sotuv.narx_dona = request.POST.get('narx_dona')
        sotuv.umumiy_summa = yangi_miqdor * float(sotuv.narx_dona)
        sotuv.save()

        # bog'liq yukning sotilgan/qolgan miqdorini yangilaymiz
        yuk = sotuv.yuk
        yuk.sotilgan_miqdor += farq
        yuk.qolgan_miqdor -= farq
        yuk.save()

        messages.success(request, "Sotuv muvaffaqiyatli tahrirlandi!")
        return redirect('yuk_haridlar')

    context = {'sotuv': sotuv}
    return render(request, 'app_ferma/yuk/sotuv_edit.html', context)


@login_required
def sotuv_ochirish(request, pk):
    """Sotuvni o'chirish"""
    sotuv = get_object_or_404(YukSotuv, pk=pk)

    if request.method == 'POST':
        # yukka miqdorni qaytarib beramiz
        yuk = sotuv.yuk
        yuk.sotilgan_miqdor -= sotuv.sotilgan_miqdor
        yuk.qolgan_miqdor += sotuv.sotilgan_miqdor
        yuk.save()

        sotuv.delete()
        messages.success(request, "Sotuv muvaffaqiyatli o'chirildi!")
        return redirect('yuk_haridlar')

    context = {'sotuv': sotuv}
    return render(request, 'app_ferma/yuk/sotuv_delete.html', context)
