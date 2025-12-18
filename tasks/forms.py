from django import forms

class CodeSubmissionForm(forms.Form):
    code = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 15,
            'placeholder': 'Напишите ваш код здесь...',
            'spellcheck': 'false'
        }),
        label="Ваш код:"
    )