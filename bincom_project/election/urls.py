# election/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('polling-unit/<int:polling_unit_id>/', views.polling_unit_result, name='polling_unit_result'),
    path('polling-unit/', views.polling_unit_result, name='polling_units'),
    path('lga-result/', views.lga_result, name='lga_result'),
    path('new-polling-unit/', views.new_polling_unit, name='new_polling_unit'),
    path('get-wards/', views.get_wards, name='get_wards'),
    path('test-connection/', views.test_connection, name='test_connection'),
    path('inspect-db/', views.inspect_database, name='inspect_db'),
    path('check-tables/', views.check_tables, name='check_tables')
]