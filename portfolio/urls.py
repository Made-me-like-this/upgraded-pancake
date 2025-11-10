from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('projects/', views.projects, name='projects'),
    path('contact/', views.contact, name='contact'),
    path('login/', views.login_view, name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('logout/', views.logout_view, name='logout'),

    path('cv-maker/', views.cv_maker, name='cv_maker'),
    path('cv-maker/create/', views.create_cv, name='create_cv'),
    # path('cv-maker/create/<int:template_id>/', views.create_cv, name='create_cv_with_template'),
    path('cv-maker/create/<str:filename>/', views.create_cv, name='create_cv_with_template'),
    path('cv-maker/<int:cv_id>/edit/', views.edit_cv, name='edit_cv'),
    path('cv-maker/<int:cv_id>/view/', views.view_cv, name='view_cv'),
    path('cv-maker/<int:cv_id>/download/', views.download_cv_pdf, name='download_cv_pdf'),
    # path('cv-maker/<int:cv_id>/delete/', views.delete_cv, name='delete_cv'),
]
