from django.urls import path
from . import views

urlpatterns = [
    path('', views.EventListView.as_view(), name='event-list'),
    path('create/', views.EventCreateView.as_view(), name='event-create'),
    path('<int:pk>/', views.EventDetailView.as_view(), name='event-detail'),
    path('<int:event_id>/register/', views.register_event, name='register-event'),
    path('registrations/<int:registration_id>/cancel/', views.cancel_registration, name='cancel-registration'),
    path('<int:event_id>/approve/', views.approve_event, name='approve-event'),
    path('my-registrations/', views.my_registrations, name='my-registrations'),
]
