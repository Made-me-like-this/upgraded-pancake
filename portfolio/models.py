from django.db import models
from django.contrib.auth.models import User

class PersonalInfo(models.Model):
    first_name = models.CharField(max_length=100)
    second_name = models.CharField(max_length=100, help_text="The name you prefer to go by")
    bio = models.TextField()
    profile_image = models.ImageField(upload_to='profile_images/')
    email = models.EmailField()
    location = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return f"{self.first_name} {self.second_name}"

    class Meta:
        verbose_name_plural = "Personal Information"

class Skill(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

class Project(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, null=True)
    description = models.TextField(null=True)
    technologies = models.ManyToManyField(Skill, related_name='projects', null=True)
    image = models.ImageField(upload_to='project_images/', blank=True, null=True)
    github_url = models.URLField(blank=True)
    live_url = models.URLField(blank=True)
    created_at = models.DateField(null=True)

    def __str__(self):
        return self.title

class SocialMedia(models.Model):
    PLATFORM_CHOICES = [
        ('github', 'GitHub'),
        ('linkedin', 'LinkedIn'),
        ('telegram', 'Telegram'),
        ('instagram', 'Instagram'),
        ('facebook', 'Facebook'),
        ('youtube', 'YouTube'),
        ('other', 'Other'),
    ]

    platform = models.CharField(max_length=20, choices=PLATFORM_CHOICES)
    url = models.URLField()
    username = models.CharField(max_length=100)

    def __str__(self):
        return self.platform

class CVTemplate(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    thumbnail = models.ImageField(upload_to='cv_templates/', null=True, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class CV(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    template = models.ForeignKey(CVTemplate, on_delete=models.CASCADE)
    title = models.CharField(max_length=100)
    full_name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    website = models.URLField(blank=True)
    summary = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.full_name}'s CV - {self.title}"

class Education(models.Model):
    cv = models.ForeignKey(CV, related_name='educations', default=1, on_delete=models.CASCADE)
    institution = models.CharField(max_length=100)
    degree = models.CharField(max_length=100)
    field_of_study = models.CharField(max_length=100, blank=True)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    current = models.BooleanField(default=False)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ['-end_date', '-start_date']

    def __str__(self):
        return f"{self.degree} from {self.institution}"

class Experience(models.Model):
    cv = models.ForeignKey(CV, related_name='experiences', default=1, on_delete=models.CASCADE)
    company = models.CharField(max_length=100)
    position = models.CharField(max_length=100)
    location = models.CharField(max_length=100, blank=True)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    current = models.BooleanField(default=False)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ['-end_date', '-start_date']

    def __str__(self):
        return f"{self.position} at {self.company}"

class CVSkill(models.Model):
    SKILL_LEVELS = (
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
        ('expert', 'Expert'),
    )

    cv = models.ForeignKey(CV, related_name='skills', default=1, on_delete=models.CASCADE)
    name = models.CharField(max_length=50)
    level = models.CharField(max_length=15, choices=SKILL_LEVELS, default='intermediate')

    def __str__(self):
        return self.name

class CVProject(models.Model):
    cv = models.ForeignKey(CV, related_name='projects', default=1, on_delete=models.CASCADE)
    title = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    url = models.URLField(blank=True)

    def __str__(self):
        return self.title

class Certification(models.Model):
    cv = models.ForeignKey(CV, related_name='certifications', default=1, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    organization = models.CharField(max_length=100)
    date = models.DateField(null=True, blank=True)
    url = models.URLField(blank=True)

    def __str__(self):
        return self.name
