from django.views.generic import CreateView
from django.contrib.auth import login, authenticate
from django.contrib.auth.views import LoginView as BaseLoginView, LogoutView as BaseLogoutView
from django.urls import reverse_lazy
from .forms import SignUpForm, LoginForm
    
class SignUpView(CreateView):
    form_class = SignUpForm
    template_name = "accounts/signup.html"
    success_url = reverse_lazy("study_management:index")
    
    def form_valid(self, form):
        response = super().form_valid(form)
        account_id  = form.cleaned_data.get("account_id")
        password = form.cleaned_data.get("password")
        user = authenticate(account_id=account_id, password=password)
        login(self.request, user)
        return response
    
class LoginView(BaseLoginView):
    form_class = LoginForm
    template_name = "accounts/login.html"

class LogoutView(BaseLogoutView):
    template_name = "accounts/logout.html"
    
    

