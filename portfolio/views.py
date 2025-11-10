from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.views.generic import TemplateView, ListView, DetailView, CreateView, UpdateView
from django.urls import reverse, reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.template.loader import render_to_string
from django.conf import settings
from django.forms import modelformset_factory
from django.template.loader import render_to_string
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
from django.contrib.auth.models import User
from django.templatetags.static import static

from .models import PersonalInfo, Skill, SocialMedia, Project, CV, Education, Experience, CVSkill, CVTemplate
from .forms import (
    CVForm, EducationFormSet, ExperienceFormSet,
    SkillFormSet, ProjectFormSet, CertificationFormSet
)

# Import for PDF generation
from weasyprint import HTML
from weasyprint.text.fonts import FontConfiguration
from django.core.files.storage import FileSystemStorage
import os
import uuid
import tempfile

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, 'Login successful!')
            return redirect('cv_maker')
        else:
            messages.error(request, 'Invalid username or password. Please signup if you don\'t have an account')

    return render(request, 'auth/login.html')

# Signup view
def signup_view(request):
    if request.method == 'POST':
        # Get form values
        username = request.POST.get('username')
        email = request.POST.get('email')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')

        # Validate passwords match
        if password1 != password2:
            messages.error(request, 'Passwords do not match')
            return render(request, 'auth/signup.html')

        # Create user
        try:
            user = User.objects.create_user(username=username, email=email, password=password1)
            user.save()
            login(request, user)
            messages.success(request, 'Account created successfully!')
            return redirect('cv_maker')
        except IntegrityError:
            messages.error(request, 'Username already exists')
        except Exception as e:
            messages.error(request, f'Error creating account: {str(e)}')

    return render(request, 'auth/signup.html')

# Logout view
def logout_view(request):
    logout(request)
    messages.success(request, 'You have been logged out')
    return redirect('home')

def home(request):
    info = PersonalInfo.objects.first()
    skills = Skill.objects.all()
    social_media = SocialMedia.objects.all()
    featured_projects = Project.objects.all()[:3]

    context = {
        'info': info,
        'skills': skills,
        'social_media': social_media,
        'featured_projects': featured_projects,
    }

    return render(request, 'portfolio/home.html', context)

def about(request):
    info = PersonalInfo.objects.first()
    skills = Skill.objects.all()
    social_media = SocialMedia.objects.all()

    context = {
        'info': info,
        'skills': skills,
        'social_media': social_media,
    }

    return render(request, 'portfolio/about.html', context)

def projects(request):
    projects = Project.objects.all()

    context = {
        'projects': projects,
    }

    return render(request, 'portfolio/projects.html', context)

def contact(request):
    info = PersonalInfo.objects.first()
    social_media = SocialMedia.objects.all()

    context = {
        'info': info,
        'social_media': social_media,
    }

    return render(request, 'portfolio/contact.html', context)

def cv_maker(request):
    """CV Maker home page with templates"""
    templates = [
        {"name": "Modern", "filename": "moderncv.html", "thumbnail": static("cv_thumbnails/modern.jpeg")},
        # {"name": "Classic", "filename": "classiccv.html", "thumbnail": static("cv_thumbnails/classic.png")},
    ]

    user_cvs = CV.objects.filter(user=request.user) if request.user.is_authenticated else []

    context = {
        'templates': templates,
        'user_cvs': user_cvs,
    }
    return render(request, 'cv_maker/cv_maker.html', context)

@login_required
def create_cv(request, filename=None):
    """Create a new CV from a selected static template"""
    available_templates = {
        "moderncv.html": "Modern CV",
        "classiccv.html": "Classic CV",
    }

    if filename not in available_templates:
        messages.error(request, "Invalid template selection.")
        return redirect('cv_maker')

    if request.method == 'POST':
        form = CVForm(request.POST)
        if form.is_valid():
            cv = form.save(commit=False)
            cv.user = request.user
            cv.template = filename  # Save the selected template in the CV
            cv.save()

            messages.success(request, "CV created successfully. Now you can edit it.")
            return redirect('edit_cv', cv_id=cv.id)
    else:
        form = CVForm()

    context = {
        'form': form,
        'template_name': available_templates[filename],
        'filename': filename,
        'action': 'Create',
    }
    return render(request, 'cv_maker/cv_form.html', context)

@login_required
def edit_cv(request, cv_id):
    """Edit an existing CV"""
    cv = get_object_or_404(CV, id=cv_id)

    # Check if the CV belongs to the current user
    if cv.user != request.user:
        messages.error(request, "You don't have permission to edit this CV.")
        return redirect('cv_maker')

    if request.method == 'POST':
        form = CVForm(request.POST, instance=cv)
        education_formset = EducationFormSet(request.POST, instance=cv, prefix='education')
        experience_formset = ExperienceFormSet(request.POST, instance=cv, prefix='experience')
        skill_formset = SkillFormSet(request.POST, instance=cv, prefix='skill')
        project_formset = ProjectFormSet(request.POST, instance=cv, prefix='project')
        certification_formset = CertificationFormSet(request.POST, instance=cv, prefix='certification')

        if (form.is_valid() and education_formset.is_valid() and
                experience_formset.is_valid() and skill_formset.is_valid() and
                project_formset.is_valid() and certification_formset.is_valid()):
            form.save()
            education_formset.save()
            experience_formset.save()
            skill_formset.save()
            project_formset.save()
            certification_formset.save()

            messages.success(request, "CV updated successfully.")
            return redirect('view_cv', cv_id=cv.id)
    else:
        form = CVForm(instance=cv)
        education_formset = EducationFormSet(instance=cv, prefix='education')
        experience_formset = ExperienceFormSet(instance=cv, prefix='experience')
        skill_formset = SkillFormSet(instance=cv, prefix='skill')
        project_formset = ProjectFormSet(instance=cv, prefix='project')
        certification_formset = CertificationFormSet(instance=cv, prefix='certification')

    # Determine which template to use based on the CV's template field
    template_name = cv.template if cv.template else 'cv_maker/cv_form.html'

    context = {
        'form': form,
        'education_formset': education_formset,
        'experience_formset': experience_formset,
        'skill_formset': skill_formset,
        'project_formset': project_formset,
        'certification_formset': certification_formset,
        'cv': cv,
        'action': 'Edit',
    }
    return render(request, 'cv_maker/cv_form.html', context)

def view_cv(request, cv_id):
    cv = get_object_or_404(CV, id=cv_id)

    if cv.user and cv.user != request.user:
        # For now, all CVs are viewable, but you can add a 'public' field to restrict some
        pass

    # Determine which template to use based on cv.template
    template_name = 'cv_maker/' + cv.template if cv.template else 'cv_maker/cv_template.html'

    context = {
        'cv': cv,
        'can_edit': request.user.is_authenticated and cv.user == request.user,
    }
    return render(request, template_name, context)

def download_cv_pdf(request, cv_id):
    """Download CV as PDF"""
    cv = get_object_or_404(CV, id=cv_id)

    # Check if the CV belongs to the current user or is public
    if cv.user and cv.user != request.user:
        # For now, all CVs are downloadable, but you can add a 'public' field to restrict some
        pass

    # Determine which template to use based on cv.template
    template_name = 'cv_maker/' + cv.template if cv.template else 'cv_maker/cv_template.html'

    # Render the CV template to HTML
    context = {'cv': cv}
    html_string = render_to_string(template_name, context, request=request)

    # Generate PDF
    font_config = FontConfiguration()
    html = HTML(string=html_string, base_url=request.build_absolute_uri('/'))

    # Create a temporary file to store the PDF
    with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
        html.write_pdf(tmp_file.name, font_config=font_config)
        tmp_filename = tmp_file.name

    # Read the PDF file and create an HTTP response
    with open(tmp_filename, 'rb') as pdf_file:
        response = HttpResponse(pdf_file.read(), content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{cv.full_name}_CV.pdf"'

    # Delete the temporary file
    os.unlink(tmp_filename)

    return response

def delete_cv(request, cv_id):
    pass
