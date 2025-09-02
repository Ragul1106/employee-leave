from django import forms
from .models import LeaveRequest
from django.core.exceptions import ValidationError
from datetime import date

class LeaveRequestForm(forms.ModelForm):
    class Meta:
        model = LeaveRequest
        fields = ['reason', 'start_date', 'end_date']
        widgets = {
            'start_date': forms.DateInput(attrs={'type':'date', 'class':'form-control'}),
            'end_date': forms.DateInput(attrs={'type':'date', 'class':'form-control'}),
            'reason': forms.Textarea(attrs={'class':'form-control', 'rows':3}),
        }

    def clean(self):
        cleaned_data = super().clean()
        start = cleaned_data.get('start_date')
        end = cleaned_data.get('end_date')

        if start and end:
            if end < start:
                raise ValidationError("End date cannot be before start date.")
            if start < date.today():
                raise ValidationError("Start date cannot be in the past.")
