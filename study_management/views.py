from django.views.generic import TemplateView, CreateView, ListView, DetailView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from .forms import RecordRegisterForm
from .models import LearningRecord

class IndexView(LoginRequiredMixin, TemplateView):
    template_name = "study_management/index.html"
    
class RecordRegisterView(CreateView):
    template_name = "study_management/record_register.html"
    form_class = RecordRegisterForm
    success_url = reverse_lazy('study_management:index')
    
class RecordListView(ListView):
    template_name = "study_management/record_list.html"
    model = LearningRecord

class RecordDetailView(DetailView):
    template_name = "study_management/record_detail.html"
    model = LearningRecord
    
class RecordDeleteView(DeleteView):
    template_name = "study_management/record_delete.html"
    model = LearningRecord
    success_url = reverse_lazy("study_management:list")