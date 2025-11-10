from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile

from .models import (
    PersonalInfo, Skill, SocialMedia, CVTemplate, CV,
    Education, Experience, Language, Project
)
import os
import tempfile
from django.conf import settings


class ModelTests(TestCase):
    """Test cases for all models in the CV application"""

    def setUp(self):
        # Create a test user
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpassword'
        )

        # Create a CV template
        self.template = CVTemplate.objects.create(
            name='Basic Template',
            html_template='cv_maker/templates/basic.html'
        )

        # Create a CV
        self.cv = CV.objects.create(
            user=self.user,
            template=self.template,
            first_name='John',
            last_name='Doe',
            email='john@example.com',
            phone='123-456-7890',
            professional_summary='Experienced developer'
        )

        # Create related models
        self.education = Education.objects.create(
            cv=self.cv,
            institution='Test University',
            degree='Bachelor of Science',
            field_of_study='Computer Science',
            start_date='2016-09-01',
            end_date='2020-05-31',
            description='Studied computer science'
        )

        self.experience = Experience.objects.create(
            cv=self.cv,
            company='Test Company',
            position='Software Developer',
            location='Remote',
            start_date='2020-06-01',
            current=True,
            description='Developing web applications'
        )

        self.skill = Skill.objects.create(
            cv=self.cv,
            name='Python',
            level=5
        )

        self.language = Language.objects.create(
            cv=self.cv,
            language='English',
            proficiency='fluent'
        )

        # Create personal info
        self.personal_info = PersonalInfo.objects.create(
            first_name='John',
            second_name='Doe',
            bio='Developer bio',
            email='john@example.com',
            location='New York'
        )

        # Create project
        self.project = Project.objects.create(
            title='Test Project',
            slug='test-project',
            description='A test project',
            created_at='2023-01-01'
        )

        # Create social media
        self.social_media = SocialMedia.objects.create(
            platform='github',
            url='https://github.com/johndoe',
            username='johndoe'
        )

    def test_personal_info_str(self):
        self.assertEqual(str(self.personal_info), 'John Doe')

    def test_cv_template_str(self):
        self.assertEqual(str(self.template), 'Basic Template')

    def test_cv_str(self):
        self.assertEqual(str(self.cv), 'CV for John Doe')

    def test_education_str(self):
        self.assertEqual(str(self.education), 'Bachelor of Science at Test University')

    def test_experience_str(self):
        self.assertEqual(str(self.experience), 'Software Developer at Test Company')

    def test_skill_str(self):
        self.assertEqual(str(self.skill), 'Python')

    def test_language_str(self):
        self.assertEqual(str(self.language), 'English')

    def test_project_str(self):
        self.assertEqual(str(self.project), 'Test Project')

    def test_social_media_str(self):
        self.assertEqual(str(self.social_media), 'github')

    def test_education_ordering(self):
        # Add a newer education record
        newer_education = Education.objects.create(
            cv=self.cv,
            institution='Another University',
            degree='Master of Science',
            field_of_study='Data Science',
            start_date='2021-09-01',
            end_date='2023-05-31',
            description='Advanced studies'
        )

        educations = list(Education.objects.filter(cv=self.cv))
        self.assertEqual(educations[0], newer_education)  # Newer should be first

    def test_experience_ordering(self):
        # Add a past experience record
        past_experience = Experience.objects.create(
            cv=self.cv,
            company='Old Company',
            position='Junior Developer',
            location='New York',
            start_date='2018-01-01',
            end_date='2020-05-31',
            current=False,
            description='Past work experience'
        )

        experiences = list(Experience.objects.filter(cv=self.cv))
        self.assertEqual(experiences[0], self.experience)  # Current job should be first

    def test_project_ordering(self):
        # Add a newer project
        newer_project = Project.objects.create(
            title='Newer Project',
            slug='newer-project',
            description='A newer test project',
            created_at='2023-06-01'
        )

        projects = list(Project.objects.all())
        self.assertEqual(projects[0], newer_project)  # Newer project should be first


class ViewTests(TestCase):
    """Test cases for all views in the CV application"""

    def setUp(self):
        # Create a test client
        self.client = Client()

        # Create a test user
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpassword'
        )

        # Create a CV template
        self.template = CVTemplate.objects.create(
            name='Basic Template',
            html_template='cv_maker/templates/basic.html'
        )

        # Create a CV for the authenticated user
        self.cv = CV.objects.create(
            user=self.user,
            template=self.template,
            first_name='John',
            last_name='Doe',
            email='john@example.com',
            phone='123-456-7890',
            professional_summary='Experienced developer'
        )

        # Create a CV for anonymous user (with session key)
        self.anonymous_cv = CV.objects.create(
            session_key='test_session_key',
            template=self.template,
            first_name='Anonymous',
            last_name='User',
            email='anonymous@example.com',
            phone='987-654-3210',
            professional_summary='Anonymous developer'
        )

        # Add some related data
        Education.objects.create(
            cv=self.cv,
            institution='Test University',
            degree='Bachelor of Science',
            field_of_study='Computer Science',
            start_date='2016-09-01',
            end_date='2020-05-31',
            description='Studied computer science'
        )

        Experience.objects.create(
            cv=self.cv,
            company='Test Company',
            position='Software Developer',
            location='Remote',
            start_date='2020-06-01',
            current=True,
            description='Developing web applications'
        )

    def test_cv_maker_intro_view(self):
        response = self.client.get(reverse('cv_maker_intro'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'cv_maker/intro.html')
        self.assertIn('templates', response.context)

    def test_cv_create_view_get(self):
        # Test unauthenticated user
        response = self.client.get(reverse('cv_create'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'cv_maker/create.html')

        # Test with template parameter
        response = self.client.get(f"{reverse('cv_create')}?template={self.template.id}")
        self.assertEqual(response.status_code, 200)

        # Test authenticated user
        self.client.login(username='testuser', password='testpassword')
        response = self.client.get(reverse('cv_create'))
        self.assertEqual(response.status_code, 200)

    def test_cv_update_view_get(self):
        # Test authenticated user with own CV
        self.client.login(username='testuser', password='testpassword')
        response = self.client.get(reverse('cv_update', kwargs={'pk': self.cv.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'cv_maker/update.html')

        # Set up session for anonymous user
        session = self.client.session
        session['session_key'] = 'test_session_key'
        session.save()

        # Test anonymous user with own CV
        self.client.logout()
        response = self.client.get(reverse('cv_update', kwargs={'pk': self.anonymous_cv.pk}))
        self.assertEqual(response.status_code, 200)

        # Test authenticated user with another user's CV
        self.client.login(username='testuser', password='testpassword')
        response = self.client.get(reverse('cv_update', kwargs={'pk': self.anonymous_cv.pk}))
        self.assertEqual(response.status_code, 302)  # Should redirect

    def test_cv_preview_view(self):
        # Test authenticated user with own CV
        self.client.login(username='testuser', password='testpassword')
        response = self.client.get(reverse('cv_preview', kwargs={'pk': self.cv.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'cv_maker/preview.html')

        # Set up session for anonymous user
        session = self.client.session
        session['session_key'] = 'test_session_key'
        session.save()

        # Test anonymous user with own CV
        self.client.logout()
        response = self.client.get(reverse('cv_preview', kwargs={'pk': self.anonymous_cv.pk}))
        self.assertEqual(response.status_code, 200)

        # Test authenticated user with another user's CV
        self.client.login(username='testuser', password='testpassword')
        response = self.client.get(reverse('cv_preview', kwargs={'pk': self.anonymous_cv.pk}))
        self.assertEqual(response.status_code, 302)  # Should redirect

    def test_cv_list_view(self):
        # Test authenticated user
        self.client.login(username='testuser', password='testpassword')
        response = self.client.get(reverse('cv_list'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'cv_maker/list.html')
        self.assertEqual(len(response.context['cvs']), 1)

        # Test anonymous user
        self.client.logout()
        session = self.client.session
        session['session_key'] = 'test_session_key'
        session.save()

        response = self.client.get(reverse('cv_list'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['cvs']), 1)


class FormTests(TestCase):
    """Test cases for all forms in the CV application"""

    def setUp(self):
        # Create a test client
        self.client = Client()

        # Create a test user
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpassword'
        )

        # Create a CV template
        self.template = CVTemplate.objects.create(
            name='Basic Template',
            html_template='cv_maker/templates/basic.html'
        )

        # Log in the user
        self.client.login(username='testuser', password='testpassword')

    def test_cv_create_form_submission(self):
        # Test data for CV creation
        cv_data = {
            'template': self.template.id,
            'first_name': 'Jane',
            'last_name': 'Doe',
            'email': 'jane@example.com',
            'phone': '123-456-7890',
            'professional_summary': 'Skilled developer',

            # Education formset data
            'education-TOTAL_FORMS': '1',
            'education-INITIAL_FORMS': '0',
            'education-MIN_NUM_FORMS': '0',
            'education-MAX_NUM_FORMS': '1000',
            'education-0-institution': 'Test University',
            'education-0-degree': 'Master of Science',
            'education-0-field_of_study': 'Computer Science',
            'education-0-start_date': '2018-09-01',
            'education-0-end_date': '2020-05-31',
            'education-0-description': 'Advanced studies',

            # Experience formset data
            'experience-TOTAL_FORMS': '1',
            'experience-INITIAL_FORMS': '0',
            'experience-MIN_NUM_FORMS': '0',
            'experience-MAX_NUM_FORMS': '1000',
            'experience-0-company': 'Tech Company',
            'experience-0-position': 'Senior Developer',
            'experience-0-location': 'Remote',
            'experience-0-start_date': '2020-06-01',
            'experience-0-current': 'on',
            'experience-0-description': 'Leading development team',

            # Skills formset data
            'skills-TOTAL_FORMS': '1',
            'skills-INITIAL_FORMS': '0',
            'skills-MIN_NUM_FORMS': '0',
            'skills-MAX_NUM_FORMS': '1000',
            'skills-0-name': 'Python',
            'skills-0-level': '5',

            # Languages formset data
            'languages-TOTAL_FORMS': '1',
            'languages-INITIAL_FORMS': '0',
            'languages-MIN_NUM_FORMS': '0',
            'languages-MAX_NUM_FORMS': '1000',
            'languages-0-language': 'English',
            'languages-0-proficiency': 'fluent',
        }

        # Submit the form
        response = self.client.post(reverse('cv_create'), cv_data, follow=True)

        # Check redirection to preview page
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'cv_maker/preview.html')

        # Check that CV was created
        self.assertEqual(CV.objects.count(), 1)
        cv = CV.objects.first()
        self.assertEqual(cv.first_name, 'Jane')
        self.assertEqual(cv.last_name, 'Doe')

        # Check that related objects were created
        self.assertEqual(Education.objects.count(), 1)
        self.assertEqual(Experience.objects.count(), 1)
        self.assertEqual(Skill.objects.count(), 1)
        self.assertEqual(Language.objects.count(), 1)

    def test_cv_update_form_submission(self):
        # Create a CV to update
        cv = CV.objects.create(
            user=self.user,
            template=self.template,
            first_name='John',
            last_name='Doe',
            email='john@example.com',
            phone='123-456-7890',
            professional_summary='Developer'
        )

        # Add an education entry to update
        education = Education.objects.create(
            cv=cv,
            institution='Original University',
            degree='Bachelor',
            field_of_study='CS',
            start_date='2015-09-01',
            end_date='2019-05-31',
            description='Original description'
        )

        # Test data for CV update
        cv_data = {
            'template': self.template.id,
            'first_name': 'John',
            'last_name': 'Smith',  # Changed
            'email': 'john@example.com',
            'phone': '987-654-3210',  # Changed
            'professional_summary': 'Experienced developer',  # Changed

            # Education formset data
            'education-TOTAL_FORMS': '1',
            'education-INITIAL_FORMS': '1',
            'education-MIN_NUM_FORMS': '0',
            'education-MAX_NUM_FORMS': '1000',
            'education-0-id': education.id,
            'education-0-cv': cv.id,
            'education-0-institution': 'Updated University',  # Changed
            'education-0-degree': 'Master of Science',  # Changed
            'education-0-field_of_study': 'Computer Science',
            'education-0-start_date': '2015-09-01',
            'education-0-end_date': '2019-05-31',
            'education-0-description': 'Updated description',  # Changed

            # Empty formsets for other related models
            'experience-TOTAL_FORMS': '0',
            'experience-INITIAL_FORMS': '0',
            'experience-MIN_NUM_FORMS': '0',
            'experience-MAX_NUM_FORMS': '1000',

            'skills-TOTAL_FORMS': '0',
            'skills-INITIAL_FORMS': '0',
            'skills-MIN_NUM_FORMS': '0',
            'skills-MAX_NUM_FORMS': '1000',

            'languages-TOTAL_FORMS': '0',
            'languages-INITIAL_FORMS': '0',
            'languages-MIN_NUM_FORMS': '0',
            'languages-MAX_NUM_FORMS': '1000',
        }

        # Submit the update form
        response = self.client.post(reverse('cv_update', kwargs={'pk': cv.pk}), cv_data, follow=True)

        # Check redirection to preview page
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'cv_maker/preview.html')

        # Refresh CV from database
        cv.refresh_from_db()
        education.refresh_from_db()

        # Check that CV was updated
        self.assertEqual(cv.last_name, 'Smith')
        self.assertEqual(cv.phone, '987-654-3210')
        self.assertEqual(cv.professional_summary, 'Experienced developer')

        # Check that education was updated
        self.assertEqual(education.institution, 'Updated University')
        self.assertEqual(education.degree, 'Master of Science')
        self.assertEqual(education.description, 'Updated description')


class PDFGenerationTests(TestCase):
    """Test cases for PDF generation functionality"""

    def setUp(self):
        # Create a test client
        self.client = Client()

        # Create a test user
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpassword'
        )

        # Create a CV template
        self.template = CVTemplate.objects.create(
            name='Basic Template',
            html_template='cv_maker/templates/basic.html'
        )

        # Create a CV
        self.cv = CV.objects.create(
            user=self.user,
            template=self.template,
            first_name='John',
            last_name='Doe',
            email='john@example.com',
            phone='123-456-7890',
            professional_summary='Experienced developer'
        )

        # Log in the user
        self.client.login(username='testuser', password='testpassword')

    def test_generate_pdf_view(self):
        # This test depends on weasyprint functionality
        # We'll test that the view returns a PDF response with the correct headers
        try:
            response = self.client.get(reverse('generate_pdf', kwargs={'pk': self.cv.pk}))

            # Check response status and content type
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response['Content-Type'], 'application/pdf')
            self.assertIn('attachment; filename="John_Doe_CV.pdf"', response['Content-Disposition'])
        except ImportError:
            # Skip test if weasyprint is not available
            self.skipTest("WeasyPrint not available for testing")

    def test_generate_pdf_security(self):
        # Create another user
        other_user = User.objects.create_user(
            username='otheruser',
            email='other@example.com',
            password='otherpassword'
        )

        # Create CV for other user
        other_cv = CV.objects.create(
            user=other_user,
            template=self.template,
            first_name='Other',
            last_name='User',
            email='other@example.com'
        )

        # Try to access other user's CV PDF
        response = self.client.get(reverse('generate_pdf', kwargs={'pk': other_cv.pk}))

        # Should redirect (not allowed)
        self.assertEqual(response.status_code, 302)


class SecurityTests(TestCase):
    """Test cases for security aspects of the application"""

    def setUp(self):
        # Create test users
        self.user1 = User.objects.create_user(
            username='user1',
            email='user1@example.com',
            password='password1'
        )

        self.user2 = User.objects.create_user(
            username='user2',
            email='user2@example.com',
            password='password2'
        )

        # Create a CV template
        self.template = CVTemplate.objects.create(
            name='Basic Template',
            html_template='cv_maker/templates/basic.html'
        )

        # Create CVs for each user
        self.cv1 = CV.objects.create(
            user=self.user1,
            template=self.template,
            first_name='User',
            last_name='One',
            email='user1@example.com'
        )

        self.cv2 = CV.objects.create(
            user=self.user2,
            template=self.template,
            first_name='User',
            last_name='Two',
            email='user2@example.com'
        )

        # Create CV for anonymous user
        self.anonymous_cv = CV.objects.create(
            session_key='test_session_key',
            template=self.template,
            first_name='Anonymous',
            last_name='User',
            email='anon@example.com'
        )

        # Create test client
        self.client = Client()

    def test_user_cannot_access_others_cv(self):
        # Log in as user1
        self.client.login(username='user1', password='password1')

        # Try to access user2's CV
        response = self.client.get(reverse('cv_update', kwargs={'pk': self.cv2.pk}))

        # Should redirect (not allowed)
        self.assertEqual(response.status_code, 302)

        # Try to access user2's CV preview
        response = self.client.get(reverse('cv_preview', kwargs={'pk': self.cv2.pk}))

        # Should redirect (not allowed)
        self.assertEqual(response.status_code, 302)

        # Try to generate PDF of user2's CV
        response = self.client.get(reverse('generate_pdf', kwargs={'pk': self.cv2.pk}))

        # Should redirect (not allowed)
        self.assertEqual(response.status_code, 302)

    def test_anonymous_user_access_control(self):
        # Set up session
        session = self.client.session
        session['session_key'] = 'test_session_key'
        session.save()

        # Try to access anonymous CV that matches session key
        response = self.client.get(reverse('cv_update', kwargs={'pk': self.anonymous_cv.pk}))

        # Should be allowed
        self.assertEqual(response.status_code, 200)

        # Change session key
        session = self.client.session
        session['session_key'] = 'different_session_key'
        session.save()

        # Try to access anonymous CV with different session key
        response = self.client.get(reverse('cv_update', kwargs={'pk': self.anonymous_cv.pk}))

        # Should redirect (not allowed)
        self.assertEqual(response.status_code, 302)

    def test_user_can_see_only_own_cvs_in_list(self):
        # Log in as user1
        self.client.login(username='user1', password='password1')

        # Get CV list
        response = self.client.get(reverse('cv_list'))

        # Should see only own CVs
        self.assertEqual(len(response.context['cvs']), 1)
        self.assertEqual(response.context['cvs'][0], self.cv1)

        # Log in as user2
        self.client.login(username='user2', password='password2')

        # Get CV list
        response = self.client.get(reverse('cv_list'))

        # Should see only own CVs
        self.assertEqual(len(response.context['cvs']), 1)
        self.assertEqual(response.context['cvs'][0], self.cv2)
