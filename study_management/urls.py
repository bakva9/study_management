from django.urls import path, include
from . import views

app_name = 'study_management'

urlpatterns = [
    path('', views.IndexView.as_view(), name="index"),
    path('record/', views.RecordListView.as_view(), name="list"),
    path('record/register/', views.RecordRegisterView.as_view(), name="register"),
    path('record/detail/<int:pk>/', views.RecordDetailView.as_view(), name="detail"),
    path('record/delete/<int:pk>/', views.RecordDeleteView.as_view(), name="delete")
    
]
