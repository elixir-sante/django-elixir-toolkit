---
name: elixir-toolkit
description: Utilise ce skill à chaque fois que tu écris un template, un formulaire ou une vue Django dans un projet dépendant de django-elixir-toolkit (Elixir Santé). Il documente les composants UI Bulma (ui_button, ui_table, ui_message, ui_select, ui_stepper, etc.), les champs crispy-forms (ToolkitFileField, ToolkitSelectField, FileUpload), les helpers de formulaire, les mixins de vues, le middleware et les validateurs — et ce qu'il faut utiliser au lieu de réécrire du HTML/CSS/JS à la main.
---

# django-elixir-toolkit

Librairie de composants UI pour Django, basée sur **Bulma** et **django-crispy-forms** avec **crispy-bulma**.
Code source de référence : `elixir_toolkit/` dans le dépôt `django-elixir-toolkit`.

## Prérequis du projet hôte

À vérifier avant toute utilisation (une seule fois par projet) :

```python
# settings.py
INSTALLED_APPS = [
    ...
    "crispy_forms",
    "crispy_bulma",
    "elixir_toolkit",
    ...
]
CRISPY_ALLOWED_TEMPLATE_PACKS = "bulma"
CRISPY_TEMPLATE_PACK = "bulma"
```

Dans le template de base :

```html
{% load elixir_toolkit_tags %}
{% toolkit_assets %}
```

`{% toolkit_assets %}` charge déjà Bulma, Font Awesome, Selectize, jQuery et Tablesorter (CDN),
plus tous les CSS/JS du toolkit (date, limite de caractères, confirmation de soumission,
filtres de tableaux, dépendances de champs, etc.).
**Ne jamais ré-inclure ces ressources manuellement** (pas de `<script src=...jquery...>`,
pas de `<link>` Bulma, pas de copie de `max-length.js`).

Paramètre optionnel : `{% toolkit_assets version="1.0.0" %}` fixe la version de Bulma chargée
par CDN (défaut : `1.0.0`).

## Règles d'or

1. **Composant d'abord.** Avant d'écrire du HTML Bulma à la main, vérifier la table de
   correspondance ci-dessous. Si le toolkit le fournit, l'utiliser.
2. **Le Django standard suffit souvent.** Le toolkit patche `forms.DateInput` et
   `forms.CharField` au chargement de l'app :
   - champ date → `forms.DateField(...)` simple, rendu en `<input type="date">` natif,
     valeur ISO, croix de réinitialisation incluse. Ne pas créer de widget custom.
   - limite de caractères → `max_length=400` sur `CharField` / `TextField` / `CKEditor5Field`.
     Compteur, blocage à la frappe et validation serveur sont automatiques.
3. **Formulaires crispy.** Utiliser `CustomFormHelper` ou `SuperFormHelper` du toolkit,
   pas le `FormHelper` de crispy-forms nu.
4. **Champs spécifiques du toolkit** (détails dans `references/forms.md`) :
   - fichier : `ToolkitFileField` (unique) ou `MultipleFileField`, rendus via `FileUpload()`
     dans le `Layout` crispy — le rendu custom casse le comportement du champ. Le `help_text`
     des limites (taille, formats, nombre de fichiers) est généré automatiquement à partir
     des paramètres d'appel ; ne pas le réécrire à la main (détails dans `references/forms.md`).
   - select stylé (Selectize) dans un formulaire crispy : `ToolkitSelectField('champ', icon=...)`.
   - mot de passe : `PasswordWithIconField`.
5. **Sécurité.** `ui_message` échappe le contenu par défaut. Ne passer `is_safe=True` que
   pour du HTML statique de confiance — jamais pour du contenu saisie par l'utilisateur.
   La forme block (`ui_message_block`...) rend le contenu via le moteur de template :
   les variables y sont auto-échappées, sans `is_safe`.
6. **Ne pas réimplémenter le JS du toolkit.** Les comportements s'activent par attributs
   `data-*` (`data-max-size`, `data-depends-on`, `data-form-confirm`, `data-search`,
   `data-digits-only`, ...) ou par
   classes CSS (`js-form-confirm`, `toggle-row-btn`, `table-filter`). Lire
   `references/templatetags.md` avant d'écrire du JS lié à un composant.

## Correspondance besoin → composant

| Besoin | Solution |
|---|---|
| Bouton / lien bouton | `{% ui_button %}`, `{% ui_button_primary %}`, `{% ui_button_secondary %}` |
| Sélecteur stylé (hors formulaire crispy) | `{% ui_select %}` |
| Sélecteur dans un formulaire crispy | `ToolkitSelectField` |
| Checkboxes / radios stylés | automatique via `{% toolkit_assets %}` (rendu crispy) — ne pas écrire de CSS ni de markup custom |
| Barre de filtres | `{% ui_filter_bar %}` |
| Liste d'éléments type Bulma | `{% ui_list %}` |
| Tableau (tri, filtrage, expandable) | `{% ui_table %}` + `{% ui_th %}` / `{% ui_td %}` |
| Badge / statut | `{% ui_tag %}` |
| Chevron / flèche | `{% ui_chevron %}` |
| Message / alerte | `{% ui_message %}` (+ variantes `_info`, `_success`, `_warning`, `_danger`) ; forme block `{% ui_message_block %}...{% end_ui_message_block %}` (+ variantes `_info_block`, etc.) pour du contenu riche |
| Parcours en étapes | `{% ui_stepper %}` |
| Indicateurs de défilement d'onglets | `{% ui_tabs_scroll_hints %}` |
| Bloc long replié (« Afficher la suite ») | `{% ui_collapsible %}...{% end_ui_collapsible %}` |
| Modale de confirmation de soumission | `{% ui_form_confirm_submit %}` |
| Upload de fichier | `ToolkitFileField` / `MultipleFileField` + `FileUpload()` |
| Champ date | `forms.DateField` standard (auto-patché) |
| Limite de caractères | `max_length=` standard (auto-patché) |
| Champ IBAN (compteur, nettoyage, validation) | `IBANField` (`elixir_toolkit.forms`) |
| Saisie limitée aux chiffres | `attrs={"data-digits-only": True}` sur le widget (+ validateur serveur) |
| CKEditor | `{% ckeditor_pre %}` / `{% ckeditor_post %}` (librairie `ckeditor_tags`) |
| Captcha LiveIdentity | `{% render_captcha_script %}` (librairie `liveidentity_tags`) + `validate_liveidentity_token` |

## Pièges courants

- HTML CKEditor : champ `elixir_toolkit.fields.SanitizedCKEditor5Field` et filtre `safe_html` (`ckeditor_tags`), jamais `|safe`. `save()` ne valide pas : `full_clean()` pour un import.

- `ui_table`, `ui_th`, `ui_td` sont des **tags à bloc** : `{% ui_table %}...{% end_ui_table %}`,
  `{% ui_th %}Titre{% end_ui_th %}`.
- Tri de tableau : `orderable=True` sur `{% ui_table %}` active le tri (Tablesorter) ;
  `{% ui_th orderable=False %}` exclut une colonne du tri.
- Filtrage de tableau : `filterable=True` + `filter_target="#id-du-champ"` ou
  `filter_id="mon-tableau"` avec `<input class="table-filter" data-filter-id="mon-tableau">`.
  jQuery et `table-filter.js` sont déjà chargés par `{% toolkit_assets %}` — ne pas ajouter
  de `<script>` manuel.
- `ui_select` attend `options=[(valeur, libellé), ...]` (ou un dict, ou une chaîne littérale).
- CKEditor : `{% ckeditor_pre %}` **avant** `{{ form.media }}`, `{% ckeditor_post %}` **après**
  le rendu du formulaire. Pour brancher du code sur un éditeur, utiliser
  `window.elixirOnCkeditorReady(function (editor) {...})` — pas `ckeditorRegisterCallback`
  (déjà réservé par le toolkit).
- Affichage d'un contenu CKEditor (`{{ contenu|safe }}`) : conteneur avec la classe
  `ck-content` (ex. `<div class="content ck-content">`), pour que les images gardent la taille
  et l'alignement de l'éditeur (`ckeditor.css`, chargé par `{% toolkit_assets %}`).
- `redirect_now(url)` lève une exception interceptée par `RedirectMiddleware` : ce middleware
  doit être dans `MIDDLEWARE`.
- Les mixins `AsyncCheckSessionKey` et `redirect_now` sont pour des vues **async** ;
  `SyncMixinDispatch` refuse les vues async.
- `CustomFormHelper` rend `form_tag = False` : le formulaire crispy n'écrit pas la balise
  `<form>`, à écrire dans le template.
- Checkboxes / radios : stylés automatiquement (`bulma-checkbox.css` / `bulma-radio.css`
  chargés par `{% toolkit_assets %}`). Un `help_text` **par option** n'est pas prévu par
  Django : le contournement documenté (HTML `mark_safe` dans le libellé du choix) est un
  hack — texte statique uniquement, jamais de donnée utilisateur ; préférer le
  `help_text` du champ (détails dans `references/forms.md`).

## Références détaillées

Lire au moment où le besoin apparaît, pas avant :

- `references/templatetags.md` — tous les tags de template : signatures complètes, paramètres,
  défauts, exemples, comportement JS associé.
- `references/forms.md` — champs de formulaire, helpers crispy, validateurs, patchs
  automatiques (date, max_length), intégration CKEditor.
- `references/views-mixins.md` — mixins de vues, middleware, utilitaires session/date,
  captcha LiveIdentity, profils CKEditor par défaut.
