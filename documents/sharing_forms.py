
from django import forms
from django.contrib.auth.models import User
from .models import DocumentShare


class DocumentShareForm(forms.ModelForm):

    username = forms.CharField(
        max_length=150,
        label="Share with username"
    )

    class Meta:
        model = DocumentShare
        fields = ['permission']

    def __init__(self, *args, **kwargs):
        self.document = kwargs.pop('document')
        super().__init__(*args, **kwargs)

    def clean_username(self):
        username = self.cleaned_data['username'].strip()

        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            raise forms.ValidationError(
                "This username is not registered."
            )

        if user == self.document.owner:
            raise forms.ValidationError(
                "You cannot share a document with yourself."
            )

        self.recipient = user
        return username
