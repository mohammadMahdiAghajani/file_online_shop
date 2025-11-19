from django.urls import path
from . import views

app_name = 'files'

urlpatterns = [
    path('', views.home_view, name='home'),
    path('file/<int:pk>/', views.file_detail_view, name='file_detail'),
    path('upload/', views.file_upload_view, name='upload'),
    path('file/<int:pk>/edit/', views.file_edit_view, name='edit_file'),
    path('my-files/', views.my_files_view, name='my_files'),
    path('file/<int:file_id>/review/', views.add_review_view, name='add_review'),
]

