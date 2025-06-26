from django.urls import path
from .views import calculate_cost, list_cities

urlpatterns = [
    path('calculate/', calculate_cost, name='calculate_cost'),
    path('cities/', list_cities, name='list_cities'),
]
