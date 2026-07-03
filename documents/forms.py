# documents/forms.py

'''
from django import forms
from django.forms.widgets import MultipleFileInput  # The exact path in Django 5.1

class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True

class DocumentUploadForm(forms.Form):
    files = forms.FileField(
        widget=MultipleFileInput(attrs={'class': 'form-control'}),
        label="Select Documents"
    )

'''
from django import forms

class DocumentUploadForm(forms.Form):
    # or forms.ModelForm, depending on your setup
    files = forms.FileField(
        widget=forms.ClearableFileInput(
            attrs={
                'class': 'form-control', 
                'allow_multiple_selected': True
            }
        ),
        label="Upload Documents"
    )
    