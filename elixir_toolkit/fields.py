from django_ckeditor_5.fields import CKEditor5Field

from elixir_toolkit.html_sanitizer import sanitize_html


class SanitizedCKEditor5Field(CKEditor5Field):
    """
    Champ CKEditor dont le HTML est nettoyé à la validation (`ModelForm`, `full_clean`).

    `save()`, `create()` et `QuerySet.update()` n'appellent pas la validation : un code
    qui écrit sans formulaire (import, script) appelle `full_clean()` ou `sanitize_html`.
    """

    def clean(self, value, model_instance):
        return super().clean(sanitize_html(value), model_instance)
