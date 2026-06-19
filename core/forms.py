from django import forms
from .models import CandidateApplication
from .models import JobOffer
from django.forms.utils import flatatt
from django.utils.html import format_html

class CandidateApplicationForm(forms.ModelForm):
    class Meta:
        model = CandidateApplication
        fields = ['job', 'full_name', 'email', 'phone', 'experience', 'education', 'skills', 'resume','years_experience',  'cover_letter']
        widgets = {
            'cover_letter': forms.Textarea(attrs={'rows': 4 }),
            'job': forms.HiddenInput(),  # 🔒 le champ job est masqué !
            'education': forms.Select(attrs={'class': 'form-select'}),
            'skills': forms.Textarea(attrs={'rows': 2}),
            'job': forms.HiddenInput(),
            'years_experience': forms.Select(attrs={'class': 'form-select bg-white text-black'}),
            
        }

class PostJobOfferForm(forms.ModelForm):
    class Meta:
        model = JobOffer
        fields = ['title', 'description', 'location', 'department','min_experience_years', 'requirements']


# core/forms.py
from django import forms
from .models import JobOffer

class OfferMatchSettingsForm(forms.ModelForm):
    class Meta:
        model = JobOffer
        fields = [
          'phase1_threshold', 'phase1_top_k',
          'phase2_threshold', 'phase2_top_k',
        ]
        widgets = {
            'phase1_threshold': forms.NumberInput(attrs={'step': 0.1, 'min':0,'max':100}),
            'phase1_top_k':      forms.NumberInput(attrs={'min':1}),
            'phase2_threshold': forms.NumberInput(attrs={'step': 0.1, 'min':0,'max':100}),
            'phase2_top_k':      forms.NumberInput(attrs={'min':1}),
        }
