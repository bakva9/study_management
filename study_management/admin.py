from django.contrib import admin
from .models import User, LearningRecord, StudyGoal, Tag

class UserAdmin(admin.ModelAdmin):
    list_display = ("name", "account_id")

admin.site.register(LearningRecord)
admin.site.register(User, UserAdmin)
admin.site.register(StudyGoal)
admin.site.register(Tag)

