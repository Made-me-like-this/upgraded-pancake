from django.apps import AppConfig


class PortfolioConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'portfolio'

class CVMakerConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'cv_maker'
    verbose_name = 'CV Maker'
