from django import forms
from .models import LearningRecord

class RecordRegisterForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super(RecordRegisterForm, self).__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"
            
    class Meta:
        model = LearningRecord
        fields = {
            "title",
            "content",
            "category",
            "duration",
            "date",
            "memo",
        }