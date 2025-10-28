from django.urls import path
from . import views

urlpatterns = [
    path('', views.JobListView.as_view(), name='job-list'),
    path('<int:pk>/', views.JobDetailView.as_view(), name='job-detail'),
    path('<int:job_id>/apply/', views.apply_job, name='apply-job'),
    path('applications/<int:application_id>/delete/', views.delete_application, name='delete-application'),
    path('my-applications/', views.my_applications, name='my-applications'),
]
