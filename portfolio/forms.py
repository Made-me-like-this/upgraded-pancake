from django import forms
from .models import CV, Education, Experience, CVSkill, CVProject, Certification, CVTemplate

class CVForm(forms.ModelForm):
    class Meta:
        model = CV
        fields = ['template', 'title', 'full_name', 'email', 'phone', 'address', 'website', 'summary']
        widgets = {
            'summary': forms.Textarea(attrs={'rows': 4}),
            'address': forms.Textarea(attrs={'rows': 2}),
        }

class EducationForm(forms.ModelForm):
    start_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    end_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}), required=False)

    class Meta:
        model = Education
        fields = ['institution', 'degree', 'field_of_study', 'start_date', 'end_date', 'current', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }

class ExperienceForm(forms.ModelForm):
    start_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    end_date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}), required=False)

    class Meta:
        model = Experience
        fields = ['company', 'position', 'location', 'start_date', 'end_date', 'current', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }

class SkillForm(forms.ModelForm):
    class Meta:
        model = CVSkill
        fields = ['name', 'level']

class ProjectForm(forms.ModelForm):
    class Meta:
        model = CVProject
        fields = ['title', 'description', 'url']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }

class CertificationForm(forms.ModelForm):
    date = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}), required=False)

    class Meta:
        model = Certification
        fields = ['name', 'organization', 'date', 'url']

# For creating multiple forms at once
EducationFormSet = forms.inlineformset_factory(
    CV, Education, form=EducationForm, extra=1, can_delete=True
)

ExperienceFormSet = forms.inlineformset_factory(
    CV, Experience, form=ExperienceForm, extra=1, can_delete=True
)

SkillFormSet = forms.inlineformset_factory(
    CV, CVSkill, form=SkillForm, extra=3, can_delete=True
)

ProjectFormSet = forms.inlineformset_factory(
    CV, CVProject, form=ProjectForm, extra=1, can_delete=True
)

CertificationFormSet = forms.inlineformset_factory(
    CV, Certification, form=CertificationForm, extra=1, can_delete=True
)
