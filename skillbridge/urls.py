from django.urls import path
from core import views
from django.contrib.auth import views as auth_views

urlpatterns = [

    # Home
    path('', views.home, name='home'),

    # Registration
    path('register/', views.register, name='register'),
    path('hire/', views.hire, name='hire'),

    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),

    # Jobs
    path('jobs/', views.job_list, name='job_list'),
    path('job/<int:job_id>/', views.job_detail, name='job_detail'),
    path('post-job/', views.post_job, name='post_job'),
    path('create-job/', views.create_job, name='create_job'),
    path('my-jobs/', views.my_jobs, name='my_jobs'),

    # Applications
    path('apply/<int:job_id>/', views.apply_job, name='apply_job'),
    path('my-applications/', views.my_applications, name='my_applications'),

    # Applicants
    path('applicants/<int:job_id>/', views.applicants_list, name='applicants_list'),
    path(
        'application/<int:application_id>/<str:status>/',
        views.update_application_status,
        name='update_application_status'
    ),

    # Profile
    path('profile/', views.profile, name='profile'),
    path('edit-profile/', views.edit_profile, name='edit_profile'),

    # Logout
    path('logout/', views.user_logout, name='logout'),
    #login
    path('login/', views.login_view,name='login'),
]