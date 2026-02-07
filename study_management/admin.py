from django.contrib import admin
from .models import User, LearningRecord

class UserAdmin(admin.ModelAdmin):
    list_display = ("name", "record")
    
admin.site.register(LearningRecord)
admin.site.register(User, UserAdmin)

