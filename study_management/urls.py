from django.urls import path
from . import views

app_name = 'study_management'

urlpatterns = [
    path('', views.IndexView.as_view(), name="index"),
    path('record/', views.RecordListView.as_view(), name="list"),
    path('record/register/', views.RecordRegisterView.as_view(), name="register"),
    path('record/detail/<int:pk>/', views.RecordDetailView.as_view(), name="detail"),
    path('record/edit/<int:pk>/', views.RecordUpdateView.as_view(), name="edit"),
    path('record/delete/<int:pk>/', views.RecordDeleteView.as_view(), name="delete"),
    path('record/export/', views.RecordExportCSVView.as_view(), name="export"),
    path('goal/', views.GoalListView.as_view(), name="goal_list"),
    path('goal/create/', views.GoalCreateView.as_view(), name="goal_create"),
    path('goal/delete/<int:pk>/', views.GoalDeleteView.as_view(), name="goal_delete"),
    path('timer/', views.TimerView.as_view(), name="timer"),
    path('report/', views.ReportView.as_view(), name="report"),
]
