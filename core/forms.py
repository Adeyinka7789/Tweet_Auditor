import json
from django import forms
from .models import AuditSession 

class AuditForm(forms.ModelForm):
    criteria_json = forms.CharField(widget=forms.Textarea, label="Criteria (JSON)")

    class Meta:
        model = AuditSession
        fields = ['archive_file', 'criteria_json']
    

    def clean_criteria_json(self):
        try:
            return json.loads(self.cleaned_data['criteria_json'])
        except json.JSONDecodeError:
            raise forms.ValidationError("Invalid JSON format. Please use valid JSON.")