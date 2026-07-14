from django.urls import path
from .views import generate_schedule_view, get_database_data

urlpatterns = [
    path('generate-schedule/', generate_schedule_view, name='generate_schedule'),
    path('data/', get_database_data, name='get_database_data'),
]
