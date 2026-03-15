from django.urls import path

from . import views

urlpatterns = [
    path('', views.world_map, name='world_map'),
    path('country/<str:country_code>/', views.country_dashboard, name='country_dashboard'),
    path('country/<str:country_code>/refresh/', views.refresh_country, name='refresh_country'),
]
