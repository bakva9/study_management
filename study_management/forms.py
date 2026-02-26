from django import forms
from .models import LearningRecord, StudyGoal, Tag


class RecordRegisterForm(forms.ModelForm):
    new_tags = forms.CharField(
        max_length=200,
        required=False,
        label="タグ",
        help_text="カンマ区切りで入力（例: Python, Django, Web開発）",
        widget=forms.TextInput(attrs={'placeholder': 'Python, Django, Web開発'}),
    )

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super(RecordRegisterForm, self).__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"
        if self.instance and self.instance.pk:
            self.fields['new_tags'].initial = ', '.join(
                self.instance.tags.values_list('name', flat=True)
            )

    def save(self, commit=True):
        instance = super().save(commit=commit)
        if commit and self.user:
            tag_str = self.cleaned_data.get('new_tags', '')
            tag_names = [t.strip() for t in tag_str.split(',') if t.strip()]
            tags = []
            for name in tag_names:
                tag, _ = Tag.objects.get_or_create(name=name, user=self.user)
                tags.append(tag)
            instance.tags.set(tags)
        return instance

    class Meta:
        model = LearningRecord
        fields = [
            "title",
            "content",
            "category",
            "duration",
            "date",
            "memo",
        ]
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
        }


class GoalForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super(GoalForm, self).__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"

    class Meta:
        model = StudyGoal
        fields = ["title", "target_hours", "year", "month"]
