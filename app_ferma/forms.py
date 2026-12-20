from django import forms
from .models import UzumQabul, OmborXona, Bogbon, UzumNavi, UzumSotuv, Dori, DoriSotuv, Transport, MediaRasm, MediaVideo

class BogbonForm(forms.ModelForm):
    class Meta:
        model = Bogbon
        fields = '__all__'
        widgets = {
            'ism': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ism'}),
            'familiya': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Familiya'}),
            'yosh': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Yoshi', 'min': 1, 'max': 150}),
            'telefon': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+998 90 123 45 67'}),
            'manzil': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Manzil'}),
            'maydon_birligi': forms.Select(attrs={'class': 'form-control'}),
            'maydon_miqdori': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Maydon miqdori', 'step': '0.01'}),
            'foiz_ulush': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Foiz ulushi (%)', 'step': '0.01'}),
            'uzum_navlari': forms.CheckboxSelectMultiple(),
            'aktiv': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'eslatma': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['uzum_navlari'].queryset = UzumNavi.objects.all()
        self.fields['uzum_navlari'].required = False
        self.fields['yosh'].required = True
        self.fields['ism'].required = True
        self.fields['familiya'].required = True
        self.fields['maydon_miqdori'].required = True
    
    def save(self, commit=True):
        instance = super().save(commit=False)
        if commit:
            instance.save()
            self.save_m2m()
        return instance
    
class UzumQabulForm(forms.ModelForm):
    """Uzum qabul qilish formasi - KG da"""
    
    class Meta:
        model = UzumQabul
        fields = ['bogbon', 'uzum_navi', 'ombor_xona', 'miqdor_kg', 'qadoq_turi', 'qadoq_soni', 'sifat', 'eslatma']
        widgets = {
            'bogbon': forms.Select(attrs={'class': 'form-control'}),
            'uzum_navi': forms.Select(attrs={'class': 'form-control'}),
            'ombor_xona': forms.Select(attrs={'class': 'form-control'}),
            'miqdor_kg': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0.01', 'placeholder': 'Masalan: 25.5'}),
            'qadoq_turi': forms.Select(attrs={'class': 'form-control'}),
            'qadoq_soni': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'value': 1}),
            'sifat': forms.Select(attrs={'class': 'form-control'}),
            'eslatma': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Qo\'shimcha ma\'lumot...'}),
        }
        labels = {
            'miqdor_kg': 'Miqdori (kg)',
            'qadoq_turi': 'Qadoq turi',
            'qadoq_soni': 'Qadoq soni',
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['ombor_xona'].queryset = OmborXona.objects.filter(aktiv=True)
        self.fields['bogbon'].queryset = Bogbon.objects.filter(aktiv=True)
        self.fields['uzum_navi'].queryset = UzumNavi.objects.all()
        
        self.fields['miqdor_kg'].help_text = "Masalan: 25.5 (25.5 kg)"
        self.fields['sifat'].help_text = "1-5 yulduz (5 - eng yaxshi)"
    
    def clean_miqdor_kg(self):
        miqdor = self.cleaned_data.get('miqdor_kg')
        if miqdor is None or miqdor <= 0:
            raise forms.ValidationError("Miqdor 0 dan katta bo'lishi kerak")
        return miqdor

class UzumSotuvForm(forms.ModelForm):
    class Meta:
        model = UzumSotuv
        fields = ['uzum_qabul', 'mijoz_ismi', 'mijoz_telefon', 'sotilgan_miqdor_kg', 'narx_kg', 'eslatma']
        widgets = {
            'uzum_qabul': forms.Select(attrs={'class': 'form-control'}),
            'mijoz_ismi': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Mijozning ismi'}),
            'mijoz_telefon': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+998 XX XXX XX XX'}),
            'sotilgan_miqdor_kg': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1', 'min': '0.01'}),
            'narx_kg': forms.NumberInput(attrs={'class': 'form-control', 'step': '100', 'min': '0'}),
            'eslatma': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['uzum_qabul'].queryset = UzumQabul.objects.filter(miqdor_tonna__gt=0)
        self.fields['uzum_qabul'].label = "Qaysi uzum qabuli"
        self.fields['sotilgan_miqdor_kg'].help_text = "Sotilayotgan miqdor (kilogrammda)"
        self.fields['narx_kg'].help_text = "1 kg narxi (so‘mda)"   
        
# ==================== DORI FORMASI ====================
class DoriForm(forms.ModelForm):
    class Meta:
        model = Dori
        fields = ['barcode', 'nomi', 'rasm', 'narx', 'narx_birligi', 'qoshimcha']
        widgets = {
            'barcode': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Shtrix-kod (ixtiyoriy)'}),
            'nomi': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Dori nomi', 'required': True}),
            'rasm': forms.FileInput(attrs={'class': 'form-control'}),
            'narx': forms.NumberInput(attrs={'class': 'form-control', 'step': '100', 'min': '0'}),
            'narx_birligi': forms.Select(attrs={'class': 'form-control'}),
            'qoshimcha': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Qo\'shimcha ma\'lumot'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['nomi'].required = True
        self.fields['narx'].required = True

class DoriSotuvForm(forms.ModelForm):
    class Meta:
        model = DoriSotuv
        fields = ['dori', 'mijoz_ismi', 'mijoz_telefon', 'miqdor', 'birlik', 'narx', 'eslatma']
        widgets = {
            'dori': forms.Select(attrs={'class': 'form-control'}),
            'mijoz_ismi': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Mijoz ismi'}),
            'mijoz_telefon': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+998 XX XXX XX XX'}),
            'miqdor': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0.01'}),
            'birlik': forms.Select(attrs={'class': 'form-control'}),
            'narx': forms.NumberInput(attrs={'class': 'form-control', 'step': '100', 'min': '0'}),
            'eslatma': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['dori'].queryset = Dori.objects.filter(mavjud=True)
        self.fields['narx'].help_text = "1 birlik narxi (so'mda)"


# ==================== TRANSPORT FORMASI ====================
class TransportForm(forms.ModelForm):
    class Meta:
        model = Transport
        fields = ['turi', 'nomi', 'model', 'yili', 'rasm', 'malumot', 'sotib_olingan_sana', 'narx', 'aktiv']
        widgets = {
            'turi': forms.Select(attrs={'class': 'form-control'}),
            'nomi': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Masalan: John Deere, MTZ, KamAZ'}),
            'model': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Masalan: 8321, 80.1, 43118'}),
            'yili': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '2020', 'min': 1900, 'max': 2026}),
            'rasm': forms.FileInput(attrs={'class': 'form-control'}),
            'malumot': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Qo\'shimcha ma\'lumot...'}),
            'sotib_olingan_sana': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'narx': forms.NumberInput(attrs={'class': 'form-control', 'step': '100000', 'min': '0'}),
            'aktiv': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

# ==================== MEDIA FORMALARI ====================
class MediaRasmForm(forms.ModelForm):
    class Meta:
        model = MediaRasm
        fields = ['nomi', 'rasm', 'tavsif']
        widgets = {
            'nomi': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Rasm nomi'}),
            'rasm': forms.FileInput(attrs={'class': 'form-control'}),
            'tavsif': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Rasm haqida qisqacha...'}),
        }


class MediaVideoForm(forms.ModelForm):
    class Meta:
        model = MediaVideo
        fields = ['nomi', 'video', 'tavsif']
        widgets = {
            'nomi': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Video nomi'}),
            'video': forms.FileInput(attrs={'class': 'form-control'}),
            'tavsif': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Video haqida qisqacha...'}),
        }
