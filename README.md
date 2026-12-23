# Django Elixir Toolkit

**Django Elixir Toolkit** est une bibliothèque de composants UI réutilisables pour Django, basée sur le framework CSS **Bulma** et optimisée pour **Django Crispy Forms** avec **crispy-bulma**.

Copyright (C) 2026 Elixir Santé

---

## Installation

### 1. Installation via pip

* **Production (version spécifique) :**
```bash
pip install git+https://github.com/elixir-sante/django-elixir-toolkit.git@v0.25.8
```

* **Développement (dernières nouveautés) :**
```bash
pip install git+https://github.com/elixir-sante/django-elixir-toolkit.git@dev
```

### 2. Configuration Django

Ajoutez les applications nécessaires dans votre `settings.py` :

```python
INSTALLED_APPS = [
    ...
    'crispy_forms',
    'crispy_bulma',
    'elixir_toolkit',
    ...
]

CRISPY_ALLOWED_TEMPLATE_PACKS = "bulma"
CRISPY_TEMPLATE_PACK = "bulma"
```

### 3. Chargement des ressources

Dans votre template de base, chargez les CSS et JS nécessaires :

```html
{% load elixir_toolkit_tags %}
{% toolkit_assets %}
```

Ce tag charge automatiquement :
- Bulma CSS (via CDN)
- Font Awesome (via CDN)
- Selectize CSS/JS (via CDN)
- jQuery (via CDN)
- Tablesorter JS (via CDN)
- Tous les CSS/JS personnalisés du toolkit (dont le champ date, cf. [Champ Date](#champ-date), la limite de caractères, cf. [Limite de caractères](#limite-de-caractères), et la modale de confirmation, cf. [Modale de Confirmation de Soumission](#modale-de-confirmation-de-soumission))

---

## Accessibilité (WCAG 2.1 AA)

Les composants du toolkit sont conçus pour être conformes **WCAG 2.1 niveau AA** :

- **Clavier** : tous les contrôles interactifs sont utilisables au clavier (boutons réels, pas de `<div>`/`<span>` cliquables) ; la modale de confirmation piège le focus, y envoie le focus à l'ouverture et le rend à la fermeture ; indicateur de focus visible (y compris sur les cases à cocher / radios stylisées).
- **Lecteurs d'écran** : `aria-hidden` sur les icônes décoratives, `role="dialog"`/`aria-modal` sur la modale, `aria-pressed` sur les filtres, `aria-expanded`/`aria-controls` sur les lignes de tableau dépliables, `aria-sort` sur les en-têtes triables, `role="status"`/`role="alert"` sur les messages, `role="alert"` sur les erreurs d'upload, annonce du nombre de lignes après filtrage de tableau (région `aria-live`).
- **Formulaires** : chaque champ a un `<label for>` associé ; les erreurs sont reliées au champ (`aria-invalid` + `aria-describedby`) ; le compteur de limite de caractères est relié au champ ; un champ requis masqué par une dépendance est désactivé tant qu'il est caché.
- **Contraste (1.4.3 / 1.4.11)** : non modifié par le toolkit, il relève du thème du projet (voir ci-dessous).

**Côté projet**, pour une conformité AA complète :

- `<html lang="fr">` sur votre template de base ;
- un `<title>` unique par page (critère 2.4.2) ;
- un landmark `<main>` et un lien d'évitement « Aller au contenu principal » (critère 2.4.1) — cf. `test_views/templates/base.html` pour un exemple ;
- un thème Bulma dont les couleurs atteignent les ratios requis : 4.5:1 pour le texte (1.4.3, ex. `--bulma-primary` avec son `--bulma-primary-invert` sur les boutons primaires, textes d'erreur `is-danger`) et 3:1 pour les indicateurs non-textuels (1.4.11, ex. bordure des champs `#dbdbdb` = 1.38:1 à foncer).

---

## Skill pour agents de dev

Un skill permettant aux agents de développement (Claude Code, Mistral Vibe, ...) d'utiliser correctement la librairie est fourni dans [`skills/elixir-toolkit/`](skills/elixir-toolkit/).

Le skill est au format standard multi-agents : un fichier `SKILL.md` (règles d'utilisation, correspondance besoin → composant, pièges courants) et des références détaillées dans `references/` (tags de template, formulaires, vues et mixins).

### Installation dans un projet

Copiez le dossier du skill dans le répertoire des skills de votre agent, à la racine du projet utilisant la librairie :

* **Claude Code** :
```bash
mkdir -p .claude/skills
cp -r skills/elixir-toolkit .claude/skills/
```

* **Mistral Vibe** : même principe, copier le dossier dans le répertoire des skills de l'agent pour le projet.

### Installation globale (toutes les sessions)

Pour que le skill soit disponible dans tous vos projets, copiez-le dans le répertoire personnel de votre agent (ex. `~/.claude/skills/` pour Claude Code) :

```bash
mkdir -p ~/.claude/skills
cp -r skills/elixir-toolkit ~/.claude/skills/
```

Le skill est documenté pour la version courante du toolkit : pensez à le mettre à jour après une évolution de l'API (nouveaux composants, changements de paramètres).

---

## Structure du Projet

```
elixir_toolkit/
├── templatetags/
│   └── elixir_toolkit_tags.py    # Tags personnalisés pour les composants
├── templates/
│   └── elixir_toolkit/
│       ├── components/
│       │   ├── button.html        # Boutons
│       │   ├── chevron.html       # Icônes de direction
│       │   ├── collapsible.html   # Bloc repliable (afficher la suite)
│       │   ├── filter_bar.html     # Barre de filtres
│       │   ├── form_confirm_submit.html # Modale de confirmation de soumission
│       │   ├── list.html           # Liste d'éléments
│       │   ├── message.html        # Message
│       │   ├── select.html         # Sélecteur avec Selectize
│       │   ├── stepper.html        # Parcours en plusieurs étapes
│       │   ├── table.html          # Tableau
│       │   ├── tabs_scroll_hints.html # Indicateurs de défilement
│       │   ├── tag.html            # Badge/Tag
│       │   ├── td.html             # Cellule de tableau
│       │   ├── th.html             # En-tête de tableau
│       │   └── toolkit_assets.html   # Chargement des ressources (CSS/JS)
│       └── components/fields/
│           ├── file_input.html     # Champ de fichier
│           └── password_input.html # Champ mot de passe
├── static/
│   ├── css/toolkit/              # CSS personnalisés
│   │   ├── button.css
│   │   ├── bulma-list.css
│   │   ├── ckeditor.css
│   │   ├── date-input.css
│   │   ├── form_confirm_submit.css
│   │   ├── input.css
│   │   ├── selectize.css
│   │   ├── spinner.css
│   │   └── tabs.css
│   └── js/toolkit/               # JavaScript
│       ├── ckeditor-clipboard-manager.js
│       ├── ckeditor-load-external-plugins.js
│       ├── ckeditor-upload-adapter.js
│       ├── date-input.js
│       ├── fields-dependencies.js
│       ├── form_confirm_submit.js
│       ├── max-length.js
│       └── tabs-scroll-hints.js
├── apps.py                      # Patch de forms.DateInput (champ date natif)
└── forms.py                     # Champs et helpers
```

---

## Composants Disponibles

### Boutons

#### Bouton standard
```html
{% load elixir_toolkit_tags %}
{% ui_button text="Enregistrer" css_classes="is-success" %}
```

#### Bouton avec icône
```html
{% ui_button text="Voir la documentation" href="https://bulma.io" target="_blank" icon="fas fa-book" %}
```

#### Bouton avec icône à droite
```html
{% ui_button text="Suivant" icon="fas fa-arrow-right" icon_right=True %}
```

#### Bouton primaire
```html
{% ui_button_primary text="Valider" %}
```

#### Bouton secondaire (outlined)
```html
{% ui_button_secondary text="Annuler" %}
```

**Paramètres :**
- `text` : Texte du bouton (requis)
- `css_classes` : Classes CSS supplémentaires
- `icon` : Classe Font Awesome (ex: `fas fa-book`)
- `icon_right` : Icône à droite (booléen)
- `href` : URL pour un lien
- `target` : Cible du lien
- `type` : Type du bouton
- Autres attributs HTML via kwargs

---

### Sélecteur (Selectize)

#### Sélecteur simple
```html
{% ui_select name="category" options=[("1", "Catégorie 1"), ("2", "Catégorie 2")] %}
```

#### Sélecteur avec valeur présélectionnée
```html
{% ui_select name="status" options=[("active", "Actif")] selected="active" %}
```

#### Sélecteur multiple
```html
{% ui_select name="tags" options=[("1", "Tag 1")] multiple=True %}
```

**Paramètres :**
- `name` : Nom du champ (requis)
- `options` : Liste de tuples `(valeur, libellé)`
- `selected` : Valeur présélectionnée
- `multiple` : Mode multiple
- `placeholder` : Texte du placeholder
- `icon` : Classe Font Awesome
- `css_classes` : Classes CSS

---

### Barre de Filtres

#### Barre simple
```html
{% ui_filter_bar filters=[("active", "Actifs"), ("inactive", "Inactifs")] %}
```

#### Avec groupes
```html
{% ui_filter_bar filters=[[("a", "A"), ("b", "B")], [("x", "X"), ("y", "Y")]] %}
```

**Paramètres :**
- `filters` : Liste de tuples ou liste de listes
- `identifier` : Identifiant unique

---

### Liste d'Éléments

#### Liste simple
```html
{% ui_list items=object_list title_field="name" desc_field="description" %}
```

#### Avec icônes et tags
```html
{% ui_list items=projects title_field="title" icon_field="icon" tag_label_field="status" %}
```

**Paramètres :**
- `items` : Liste d'objets (requis)
- `title_field` : Champ pour le titre
- `desc_field` : Champ pour la description
- `icon_field` : Champ pour l'icône
- `tag_label_field` : Champ pour le tag
- `link_url_name` : Nom de l'URL Django

---

### Tableau

#### Tableau simple
```html
{% ui_table %}
    <thead>
        <tr>
            {% ui_th %}Nom{% end_ui_th %}
        </tr>
    </thead>
    <tbody>
        <tr>
            {% ui_td %}Valeur{% end_ui_td %}
        </tr>
    </tbody>
{% end_ui_table %}
```

#### Tableau expandable
```html
{% ui_table expandable=True css_classes="is-striped" %}
    ...
{% end_ui_table %}
```

#### Tableau avec tri (orderable)
```html
{% ui_table orderable=True css_classes="is-striped is-narrow" %}
    <thead>
        <tr>
            {% ui_th %}Produit{% end_ui_th %}
            {% ui_th %}Catégorie{% end_ui_th %}
            {% ui_th %}Prix{% end_ui_th %}
        </tr>
    </thead>
    <tbody>
        <tr>
            {% ui_td %}Produit 1{% end_ui_td %}
            {% ui_td %}Catégorie A{% end_ui_td %}
            {% ui_td %}10.00 €{% end_ui_td %}
        </tr>
        <tr>
            {% ui_td %}Produit 2{% end_ui_td %}
            {% ui_td %}Catégorie B{% end_ui_td %}
            {% ui_td %}20.00 €{% end_ui_td %}
        </tr>
    </tbody>
{% end_ui_table %}
```

#### Tableau avec filtrage
```html
<!-- Inclure jQuery et le script de filtrage -->
<script src="https://code.jquery.com/jquery-3.6.0.min.js"></script>
<script src="{% static 'elixir_toolkit/js/table-filter.js' %}"></script>

<!-- Champ de recherche -->
<input type="text" id="search-input" placeholder="Rechercher...">

<!-- Tableau avec filtrage -->
{% ui_table filterable=True filter_target="#search-input" filter_columns="0,1" %}
    <thead>
        <tr>
            {% ui_th %}Nom{% end_ui_th %}
            {% ui_th %}Description{% end_ui_th %}
        </tr>
    </thead>
    <tbody>
        <tr>
            {% ui_td %}Produit 1{% end_ui_td %}
            {% ui_td %}Description du produit 1{% end_ui_td %}
        </tr>
        <tr>
            {% ui_td %}Produit 2{% end_ui_td %}
            {% ui_td %}Description du produit 2{% end_ui_td %}
        </tr>
    </tbody>
{% end_ui_table %}
```

**Paramètres :**
- `css_classes` : Classes CSS
- `expandable` : Mode expandable
- `orderable` : Active le tri des colonnes avec des icônes Font Awesome (fa-sort, fa-sort-up, fa-sort-down)
- `filterable` : Active le filtrage côté client
- `filter_target` : Sélecteur jQuery du champ de formulaire (ex: "#search-input")
- `filter_columns` : Colonnes à filtrer (index 0-based, séparés par des virgules, ex: "0,1,2")
- `filter_id` : Identifiant unique pour le tableau (pour la méthode alternative de liaison)

**Fonctionnalités de filtrage :**
- **Champs texte** : Filtrage en temps réel sur toutes les colonnes ou colonnes spécifiées
- **Select** : Filtrage par sélection dans un menu déroulant
- **Checkboxes en groupe** : Logique OU entre les cases cochées du même groupe (ex: filtrer par "Commerce" OU "Restauration")
- **Checkbox unique** : Filtrage classique (cochée = filtre par sa valeur, décochée = affiche tout)
- **Attribut `data-search`** : Permet d'ajouter des données cachées pour le filtrage sur les lignes (`<tr data-search="valeur1 valeur2">`)
- **Combinaison multiple** : Logique ET entre différents types de filtres (texte + select + checkboxes)

---

### Tag / Badge

```html
{% ui_tag text="Actif" color="success" %}
{% ui_tag text="Validé" color="info" icon="fas fa-check" %}
```

**Paramètres :**
- `text` : Texte (requis)
- `color` : Couleur Bulma
- `icon` : Classe Font Awesome
- `dot` : Affiche un point (booléen)

---

### Chevron

```html
{% ui_chevron direction="right" %}
{% ui_chevron direction="down" size="small" %}
```

**Paramètres :**
- `direction` : `down`, `right`, `up`, `left`
- `size` : Taille

---

### Message

Composant Bulma pour afficher des messages stylisés, avec support des couleurs, titres, et contenu HTML.

#### Message simple
```html
{% ui_message content="Ceci est un message simple." %}
```

#### Message avec couleur
```html
{% ui_message content="Message d'erreur." color="danger" %}
{% ui_message_info content="Information importante." %}
{% ui_message_success content="Opération réussie !" %}
{% ui_message_warning content="Attention !" %}
```

#### Message avec titre
```html
{% ui_message title="Avertissement" content="Cette action est irréversible." color="warning" %}
```

#### Message avec contenu HTML
```html
{% ui_message content="<strong>Texte en gras</strong> et <em>italique</em>." is_safe=True %}
```

#### Message sécurisé (comportement par défaut)
Par défaut (`is_safe=False`), le contenu est échappé : les balises HTML sont affichées comme texte et ne sont jamais interprétées. C'est le comportement recommandé pour tout contenu provenant de l'utilisateur.
```html
{% ui_message content="<script>alert('XSS')</script>" %}
```

#### Message en Node Block
Pour un contenu riche, utilisez la forme block : le contenu est le template entre les tags (HTML et variables de contexte rendus naturellement, pas besoin de `is_safe`). Les tags inline restent inchangés.
```html
{% ui_message_block title="Attention" css_classes="mb-4" id="mon-message" %}
    <p>Contenu libre avec <strong>du gras</strong> et {{ variable }}.</p>
{% end_ui_message_block %}

{% ui_message_info_block %}Information.{% end_ui_message_info_block %}
```

**Paramètres (forme block) :** `title`, `color` (tag `ui_message_block` uniquement), `css_classes`, et tout attribut HTML via kwargs (`id`, `data-*`, etc.). Les arguments `content` et `is_safe` sont refusés avec une erreur de syntaxe.

**Variantes block :** `{% ui_message_block %}` (accepte `color=`), `{% ui_message_info_block %}`, `{% ui_message_success_block %}`, `{% ui_message_warning_block %}`, `{% ui_message_danger_block %}` — chacune avec son tag de fermeture `{% end_... %}` correspondant.

**Paramètres (forme inline) :**
- `content` (requis) : Contenu du message
- `color` : Couleur Bulma (`primary`, `info`, `success`, `warning`, `danger`) - défaut: `primary`
- `title` : Titre du message (affiché dans le header, toujours échappé)
- `css_classes` : Classes CSS supplémentaires
- `is_safe` : Si `True`, le contenu est rendu tel quel sans échappement (HTML de confiance uniquement) - défaut: `False`
- Autres attributs HTML via kwargs (`id`, `data-*`, etc.)

**Variantes rapides :**
- `{% ui_message_primary %}`
- `{% ui_message_info %}`
- `{% ui_message_success %}`
- `{% ui_message_warning %}`
- `{% ui_message_danger %}`

---

### Stepper

Représente un parcours en plusieurs étapes : pastilles numérotées reliées par un trait, étape active mise en avant, étapes complétées marquées d'une coche.

```python
# views.py
STEPS = ["Identification", "Question secrète", "Nouveau mot de passe"]

# Ou avec une description et une icône par étape
STEPS = [
    {"label": "Salarié", "description": "Identité"},
    {"label": "Coordonnées", "icon": "fas fa-address-card"},
]
```

```html
{% ui_stepper steps current=2 %}
{% ui_stepper steps current=3 completed="1,2" aria_label="Création de compte" css_classes="mb-5" %}
```

**Paramètres :**
- `steps` : Liste de libellés, ou de dicts `{"label", "description", "icon"}` (requis)
- `current` : Numéro de l'étape active, à partir de 1
- `completed` : Numéros des étapes complétées (liste ou `"1,2"`). Par défaut, les étapes qui précèdent `current`
- `aria_label` : Libellé accessible de la liste (défaut : `Progression`)
- `css_classes` : Classes CSS additionnelles

**Personnalisation (variables CSS sur `.ui-stepper`) :** `--ui-stepper-size`, `--ui-stepper-line-color`, `--ui-stepper-active-color`, `--ui-stepper-text-color`

---

### Indicateurs de Défilement pour Onglets

```html
<div class="tabs-scroll-wrapper">
    <div class="tabs">...</div>
    {% ui_tabs_scroll_hints %}
</div>
```

---

### Bloc repliable (afficher la suite)

```html
{% ui_collapsible css_classes="box content" max_height="10rem" %}
    {{ contenu_long|safe }}
{% end_ui_collapsible %}
```

Le bloc est replié à `max_height` (défaut `10rem`) avec un fondu, et un bouton « Afficher la suite / Réduire »
(`aria-expanded`, `aria-controls`) n'apparaît que si le contenu dépasse. Sans JS, le contenu reste entièrement visible ;
un lien caché qui reçoit le focus clavier déplie le bloc.
Options : `css_classes`, `max_height`, `label_more`, `label_less`. Après un swap HTMX, rappeler `loadCollapsibles()` côté JS.

---

## Champs de Formulaire

### Champ Date

Rien à importer : un `DateField` Django standard suffit.

```python
class MyForm(forms.Form):
    date_effet = forms.DateField(label="Date d'effet", required=False)
```

Dès que `elixir_toolkit` est dans `INSTALLED_APPS` et que `{% toolkit_assets %}` est chargé :
- `forms.DateInput` est rendu en `<input type="date">` natif, valeur au format ISO (`2024-02-01`) imposé par la spec HTML
- un `format=` explicite reste prioritaire : `forms.DateInput(format="%d/%m/%Y")`
- « jj/mm/aaaa » grisé tant que le champ est vide
- croix de réinitialisation à gauche de l'icône calendrier, masquée si le champ est vide, `disabled` ou `readonly`
- la croix vide le champ et déclenche `input` / `change` (filtres HTMX, validations...)
- fonctionne aussi pour un `<input type="date">` écrit à la main et pour le contenu injecté dynamiquement (HTMX)

`DateTimeInput` et `TimeInput` ne sont pas modifiés. Pour garder un champ texte, passer un widget explicite (`widget=forms.TextInput`).

**Libellé de la croix** (défaut : « Effacer la date ») :

```python
date_effet = forms.DateField(widget=forms.DateInput(attrs={"data-clear-label": "Effacer la date d'effet"}))
```

```html
<input type="date" name="date_fin" data-clear-label="Effacer la date de fin">
```

---

### Limite de caractères

Bloque la saisie d'un champ à n caractères, avec compteur et validation serveur équivalente. Fonctionne pour les `input`, les `textarea` et les éditeurs CKEditor (`CKEditor5Field`).

Rien de spécifique à retenir : le `max_length` standard de Django suffit (`forms.CharField` est patché au démarrage de l'app, cf. `elixir_toolkit/apps.py`).

```python
# Sur le modèle : repris automatiquement par les ModelForm
class Insurer(models.Model):
    config_first_login_message_content = CKEditor5Field(max_length=400, blank=True)
    note = models.TextField(max_length=400, blank=True)

# ou directement dans le formulaire
class MyForm(forms.Form):
    message = forms.CharField(max_length=400, widget=forms.Textarea)
```

`max_length` sur un `TextField` / `CKEditor5Field` génère une migration, sans effet sur la base.

**Limite dynamique** (connue seulement à l'init du formulaire) :

```python
from elixir_toolkit.forms import limit_length

class MyForm(forms.Form):
    message = forms.CharField(widget=forms.Textarea)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        limit_length(self.fields["message"], self.get_limit())
```

Avec `{% toolkit_assets %}` chargé :
- `input` / `textarea` : attribut `maxlength` natif, et compteur « n / 400 caractères » sous les `textarea`
- CKEditor : frappe bloquée à la limite, texte collé tronqué, compteur sous l'éditeur (remplace le compteur mots / caractères de django_ckeditor_5). Seul le texte visible est compté : balises ignorées, entité (`&amp;`) = 1 caractère
- compteur en rouge une fois la limite atteinte
- contenu déjà trop long (valeur en base, glisser-déposer) : message d'erreur et boutons submit du formulaire désactivés jusqu'à correction
- validation serveur : le `MaxLengthValidator` de Django est remplacé par `RichTextMaxLengthValidator` (CKEditor) ou `TextMaxLengthValidator` (retour à la ligne = 1 caractère, comme `maxlength`), choisi selon le widget du champ

**Messages d'erreur** (navigateur, défaut : « Ce champ est limité à 400 caractères. » ; serveur : message Django `max_length`) :

```python
message = forms.CharField(
    max_length=400,
    widget=forms.Textarea(attrs={"data-max-length-message": "Le message est limité à 400 caractères."}),
    error_messages={"max_length": "Le message est limité à 400 caractères."},
)
```

**HTML saisi dans CKEditor : ne jamais afficher avec `|safe`.** La sanitisation du navigateur ne protège pas d'un POST direct.

```python
from elixir_toolkit.fields import SanitizedCKEditor5Field

content = SanitizedCKEditor5Field(blank=True)  # nettoyé à la validation (ModelForm, full_clean)
```

```django
{% load ckeditor_tags %}
{{ page.content|safe_html }}  {# couvre aussi les données déjà en base #}
```

`save()` et `create()` ne valident pas : hors formulaire (import, script), appeler `full_clean()` ou `elixir_toolkit.html_sanitizer.sanitize_html`. Attributs propres au projet : setting `ELIXIR_SANITIZER_EXTRA_ATTRIBUTES = {"div": {"data-categorie"}}`.

**Brancher un script sur les éditeurs CKEditor** : `ckeditorRegisterCallback` de django_ckeditor_5 ne garde qu'un callback par éditeur, déjà utilisé par le toolkit. Utiliser plutôt :

```js
window.elixirOnCkeditorReady(function (editor) {
    // appelé une fois pour chaque éditeur, existant ou créé plus tard (HTMX)
});
```

**Compteur sur un `input`** : par défaut le compteur n'apparaît que sous les `textarea` et CKEditor. Pour un `input`, ajouter `data-max-length-counter` sur le widget ; `data-max-length-ignore-spaces` exclut les espaces du décompte (sans `maxlength` natif, qui les compterait).

---

### Champ IBAN

```python
from elixir_toolkit.forms import IBANField
from elixir_toolkit.validators import FrenchIBANValidator

class PaymentForm(forms.Form):
    iban = IBANField(label="IBAN", required=False)
    # IBAN français uniquement :
    # iban = IBANField(validators=[FrenchIBANValidator()])
```

- espaces de présentation acceptés à la saisie (« FR76 3000 6000 ... ») ;
- valeur nettoyée : espaces et tirets retirés, majuscules (`cleaned_data["iban"] == "FR7630006000..."`) ;
- validé par `IBANValidator` (structure, longueur du pays, MOD-97) ;
- compteur « n / 34 caractères » sous le champ, espaces non comptés. Ne pas écrire de JS de compteur ni de `help_text` « 0/34 ».

---

### Champ de Fichier avec Upload

```python
from elixir_toolkit.forms import FileUpload, ToolkitFileField

class MyForm(forms.Form):
    document = ToolkitFileField(
        max_size=10 * 1024 * 1024,  # 10 Mo
        allowed_extensions=['pdf', 'png', 'jpg']
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            FileUpload('document'),
        )
```

**Paramètres de `ToolkitFileField` :**
- `max_size` : Taille maximale par fichier (défaut: 5 Mo)
- `allowed_extensions` : Extensions autorisées (défaut: `['pdf', 'png', 'jpg', 'jpeg']`)
- `help_text` : Si non renseigné, un help_text est généré automatiquement à partir des
  paramètres d'appel du champ :
  - `ToolkitFileField` : « {taille max} maximum. Formats acceptés : {extensions}. »
    ex. « 5 Mo maximum. Formats acceptés : PDF, PNG, JPG, JPEG. »
  - `MultipleFileField` : « {nb fichiers} fichiers maximum. {taille max} maximum par fichier
    ({taille totale} au total). Formats acceptés : {extensions}. »
    ex. « 5 fichiers maximum. 5 Mo maximum par fichier (5 Mo au total). Formats acceptés : PDF, PNG, JPG, JPEG. »

  Le texte suit donc les valeurs réellement passées (`max_size`, `allowed_extensions`,
  `max_files`, `max_total_size`) et se met à jour si elles changent. Passer `help_text`
  explicitement écrase totalement le texte généré.

---

### Champ Mot de Passe avec Toggle

```python
from elixir_toolkit.forms import PasswordWithIconField

class MyForm(forms.Form):
    password = forms.CharField(widget=forms.PasswordInput())

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            PasswordWithIconField('password'),
        )
```

Affiche une icône de cadenas à gauche et un bouton toggle à droite.

---

### Sélecteur avec Crispy Forms

```python
from elixir_toolkit.forms import ToolkitSelectField

class MyForm(forms.Form):
    category = forms.ChoiceField(choices=[('1', 'Catégorie 1')])

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.layout = Layout(
            ToolkitSelectField('category', icon='fas fa-tag'),
        )
```

Un bouton `type="reset"` du formulaire remet le sélecteur à sa valeur initiale
(`{% ui_button text="Réinitialiser" type="reset" %}`) : aucun script à ajouter.

---

### Checkboxes et Radios stylés

`{% toolkit_assets %}` charge `bulma-checkbox.css` et `bulma-radio.css` : toutes les
`<label class="checkbox">` et `<label class="radio">` — y compris le rendu crispy-forms —
sont stylées automatiquement (case carrée avec coche, pastille ronde pour les radios,
états focus / survol / désactivé). Aucun markup spécifique à écrire.

Couleurs et tailles via les classes Bulma sur le `<label>` :
`is-primary`, `is-success`, ..., `is-small`, `is-medium`, `is-large`.

La couleur primaire (état par défaut et `is-primary`) suit la variable Bulma
`var(--bulma-primary)` — une personnalisation du primaire dans votre thème
s'applique automatiquement aux cases cochées (fallback hex si la variable
n'existe pas, Bulma < 1.x).

Le `help_text` du champ fonctionne nativement (rendu par crispy sous le champ) :

```python
newsletter = forms.BooleanField(
    label="J'accepte de recevoir la newsletter",
    required=False,
    help_text="Vous pourrez vous désinscrire à tout moment.",
)
```

#### Hack : help_text par option (non standard)

Django ne prévoit pas de `help_text` par option d'un champ à choix multiples.
Si vous y tenez vraiment, le contournement est d'injecter du HTML **sûr** dans le
libellé du choix — le CSS du toolkit affiche alors l'aide sous le libellé :

```python
from django.utils.safestring import mark_safe

checkboxes = forms.MultipleChoiceField(
    label="Options à cocher",
    choices=(
        ("red", mark_safe("<span>Red</span>"
                          '<span class="help">Couleur chaude et énergique</span>')),
        ("green", "Green"),
        ("blue", mark_safe("<span>Blue</span>"
                           '<span class="help">Couleur froide et apaisante</span>')),
    ),
    widget=forms.CheckboxSelectMultiple(),
)
```

> **Attention : c'est un hack.** Le HTML n'est échappé nulle part — n'y mettez que
> du texte statique écrit par vous, jamais de donnée utilisateur ou de variable de
> base de données. Pour une aide qui porte sur tout le champ, utilisez le
> `help_text` standard du champ, qui reste échappé et rendu par crispy.
> Le même contournement fonctionne pour les radios (`<label class="radio">`).

---

### Modale de Confirmation de Soumission

Composant pour afficher une modale de confirmation avant la soumission d'un formulaire. Valide automatiquement les champs obligatoires (HTML5) avant d'ouvrir la modale.

```html
{% load elixir_toolkit_tags %}

<!-- Contenu de la modale (optionnel, caché) -->
<div id="my-modal-content" style="display: none;">
    <p>Êtes-vous sûr de vouloir soumettre ce formulaire ?</p>
    <p class="has-text-danger">Cette action est irréversible.</p>
</div>

<!-- Formulaire -->
<form id="my-form" method="post" action="#">
    {% csrf_token %}
    <div class="field">
        <label class="label">Nom</label>
        <div class="control">
            <input class="input" type="text" name="name" required>
        </div>
    </div>
    
    <!-- Bouton de soumission avec confirmation -->
    <button type="button" class="button is-primary js-form-confirm" data-form-confirm="my-form">
        Soumettre
    </button>
</form>

<!-- Modale de confirmation -->
{% ui_form_confirm_submit 
    form_id="my-form" 
    content_id="my-modal-content"
    modal_title="Confirmation de soumission"
    submit_text="Confirmer"
    cancel_text="Annuler"
    modal_size="is-medium"
%}
```

**Fonctionnalités :**
- Validation HTML5 native avant l'affichage de la modale
- Mise en évidence des champs invalides avec la classe `is-danger` de Bulma
- Personnalisation du titre, du contenu, et des textes des boutons
- Taille de modale personnalisable (`is-small`, `is-medium`, `is-large`)
- Design responsive (boutons empilés sur mobile)
- Fermeture par : clic sur le fond, bouton Fermer (✕), touche Escape, bouton Annuler
- État `is-loading` sur le bouton de soumission pendant l'envoi
- API JavaScript exposée via `window.FormConfirmSubmit` pour une utilisation programmatique

**Paramètres :**
- `form_id` (requis) : ID du formulaire à intercepter
- `content_id` (optionnel) : ID de l'élément contenant le contenu personnalisé de la modale
- `modal_title` (optionnel) : Titre de la modale (défaut: "Confirmation")
- `submit_text` (optionnel) : Texte du bouton de soumission (défaut: "Envoyer")
- `cancel_text` (optionnel) : Texte du bouton d'annulation (défaut: "Retour")
- `modal_size` (optionnel) : Taille de la modale (`is-small`, `is-medium`, `is-large`)

**Intégration avec le bouton de soumission :**

Le bouton de soumission du formulaire doit utiliser `type="button"` (et non `type="submit"`) avec soit :
- La classe `js-form-confirm`
- Ou l'attribut `data-form-confirm="ID_DU_FORMULAIRE"`

**Utilisation programmatique (JavaScript) :**

```javascript
// Ouvrir la modale manuellement
FormConfirmSubmit.openModal(document.querySelector('.modal[data-form-id="my-form"]'));

// Fermer toutes les modales
FormConfirmSubmit.closeAllModals();

// Mettre en évidence les champs invalides
FormConfirmSubmit.highlightInvalidFields(document.getElementById('my-form'));
```

---

### Grille Bulma standard (constantes de grille)

Pour arrêter de répéter les classes CSS Bulma dans chaque formulaire, le toolkit fournit
les constantes de la grille standard, à utiliser avec des `Div` crispy :

```python
from crispy_forms.layout import Div, Layout
from elixir_toolkit.forms import (
    ROW_CLASS,
    COLUMN_FULL_CLASS,
    COLUMN_HALF_CLASS,
    COLUMN_THIRD_CLASS,
    COLUMN_QUARTER_CLASS,
)

self.helper.layout = Layout(
    Div(
        Div("nom", css_class=COLUMN_HALF_CLASS),
        Div("email", css_class=COLUMN_HALF_CLASS),
        css_class=ROW_CLASS,
    ),
    Div(
        Div("code_naf", css_class=COLUMN_THIRD_CLASS),
        Div("siren", css_class=COLUMN_THIRD_CLASS),
        Div("siret", css_class=COLUMN_THIRD_CLASS),
        css_class=ROW_CLASS,
    ),
    Div("message", css_class=COLUMN_FULL_CLASS),
)
```

**Constantes disponibles :**

| Constante             | Usage                  | Classes CSS                                 |
|-----------------------|------------------------|---------------------------------------------|
| `ROW_CLASS`           | Conteneur de ligne     | `columns is-multiline`                      |
| `COLUMN_FULL_CLASS`   | 1 colonne par ligne    | `column`                               |
| `COLUMN_HALF_CLASS`   | 2 colonnes par ligne   | `column is-12-mobile is-6-tablet`           |
| `COLUMN_THIRD_CLASS`  | 3 colonnes par ligne   | `column is-6-tablet is-4-desktop`           |
| `COLUMN_QUARTER_CLASS`| 4 colonnes par ligne   | `column is-12-mobile is-3-tablet`           |

Ne jamais écrire ces classes CSS à la main dans les formulaires : toujours importer
les constantes depuis `elixir_toolkit.forms`, pour que la grille reste identique
partout et évolue au même endroit.

### Helpers de Formulaire

#### SuperFormHelper

```python
from elixir_toolkit.forms import SuperFormHelper

class MyForm(forms.Form):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = SuperFormHelper()
        self.helper.enable_form_validator = True  # Validation visuelle
        self.helper.enable_submit_button_loading = True  # is-loading au submit
```

#### CustomFormHelper

`CustomFormHelper` est un **mixin de formulaire** (pas un `FormHelper`) : il fournit
une propriété `helper` prête à l'emploi (`SuperFormHelper`, validation + loading activés,
`form_tag = False` → balise `<form>` à écrire dans le template).

```python
from crispy_forms.layout import Layout
from elixir_toolkit.forms import CustomFormHelper

class MyForm(CustomFormHelper, forms.Form):
    name = forms.CharField(label="Nom")

    layout = Layout("name")   # attribut ou propriété : repris par le helper
```

Pour personnaliser le helper, surcharger la propriété :

```python
class MyForm(CustomFormHelper, forms.Form):
    @property
    def helper(self):
        helper = super().helper
        helper.layout = Layout("name")
        return helper
```

Ne pas écrire `helper = CustomFormHelper()` ni `self.helper = CustomFormHelper()` : ce n'est
pas un `FormHelper`, crispy ne sait pas le rendre.

Les scripts (validation, loading) marchent aussi pour un formulaire chargé par HTMX et ne
visent que le `<form>` qui les contient. Sur un formulaire HTMX, le bouton sort du loading si
la requête échoue ou ne redirige pas (`HX-Redirect`, `HX-Location`, `HX-Refresh`).

---

## Validateurs

```python
from elixir_toolkit.validators import (
    MaxFileSizeValidator,
    MaxTotalSizeValidator,
    AllowedExtensionsValidator,
    MaxFilesValidator,
    TextMaxLengthValidator,
    RichTextMaxLengthValidator,
    FrenchPhoneNumberValidator,
    normalize_french_phone_number,
    FRENCH_PHONE_INPUT_PATTERN,
)

class MyForm(forms.Form):
    file = forms.FileField(
        validators=[
            MaxFileSizeValidator(10 * 1024 * 1024),
            AllowedExtensionsValidator(['pdf', 'png']),
        ]
    )
```

---

## Exemple Complet

### Template
```html
{% load elixir_toolkit_tags %}
{% toolkit_assets %}

<div class="container">
    <h1 class="title">Bienvenue</h1>
    
    <div class="buttons">
        {% ui_button_primary text="Ajouter" icon="fas fa-plus" %}
        {% ui_button_secondary text="Exporter" icon="fas fa-download" %}
    </div>
    
    {% ui_filter_bar filters=[("all", "Tous"), ("active", "Actifs")] %}
    
    {% ui_list items=projects title_field="name" desc_field="description" %}
    
    {% ui_table css_classes="is-striped" %}
        <thead>
            <tr>
                {% ui_th %}Nom{% end_ui_th %}
                {% ui_th %}Statut{% end_ui_th %}
            </tr>
        </thead>
        <tbody>
            {% for item in items %}
            <tr>
                {% ui_td %}{{ item.name }}{% end_ui_td %}
                {% ui_td %}{% ui_tag text=item.status color="success" %}{% end_ui_td %}
            </tr>
            {% endfor %}
        </tbody>
    {% end_ui_table %}
</div>
```

### Formulaire
```python
from django import forms
from elixir_toolkit.forms import CustomFormHelper, FileUpload, ToolkitFileField
from crispy_forms.layout import Layout

class MyForm(CustomFormHelper, forms.Form):
    name = forms.CharField(label="Nom")
    document = ToolkitFileField(label="Document")

    layout = Layout(
        'name',
        FileUpload('document'),
    )
```

```html
<form method="post" enctype="multipart/form-data">
    {% csrf_token %}
    {% crispy form %}
    {% ui_button_primary text="Enregistrer" type="submit" %}
</form>
```

---

## Dépendances

- Django 3.2+
- django-crispy-forms
- crispy-bulma
- Bulma CSS
- Font Awesome
- jQuery
- Selectize.js

---

## Historique des Versions

- **v0.26.0** : Ajout du composant de modale de confirmation de soumission de formulaire avec validation HTML5
- **v0.18.0** : Ajout des icon dans le composant ui_tag
- **v0.17.9** : Correction de la date dans le format de date
- **v0.17.8** : Fix du bug Selectize avec HTMX beforeSwap
- **v0.17.7** : Amélioration de Selectize pour HTMX
- **v0.17.6** : Correction des messages d'erreur pour les gros fichiers
- **v0.17.5** : Nouvelle version après fix fileupload

---

## Publication d'une version (Release)

La version du paquet n'est **pas** gérée à la main dans `pyproject.toml` : elle est dérivée du **tag git** par [setuptools-scm](https://github.com/pypa/setuptools-scm) au moment du build. Le tag est donc l'unique source de vérité de la version.

Pour publier une nouvelle version :

1. Merger vos changements sur `main` (la CI doit passer)
2. Récupérer `main` à jour et poser un tag sur le commit de merge :

```bash
git checkout main && git pull
git tag v0.28.7
git push origin v0.28.7
```

Le push du tag (`v*`) déclenche automatiquement le workflow `.github/workflows/django.yml` :
- le job `test` exécute les tests Django ;
- le job `publish-release` construit le paquet (wheel/sdist versionné depuis le tag, ex. `0.28.7`) et crée la GitHub Release avec les artifacts et les notes générées.

**À respecter :**
- Ne jamais éditer `version` dans `pyproject.toml` (la section `[project]` utilise `dynamic = ["version"]`)
- Numérotation [SemVer](https://semver.org/lang/fr/) : `vMAJOR.MINOR.PATCH` (ex. `v0.29.0` pour une nouvelle fonctionnalité, `v0.28.7` pour un correctif)
- Ne pas merger de nouveau commit entre le tag et la publication ; sinon le paquet serait versionné `0.28.7.devN+...`

---

## Contribution

Pour contribuer au projet :

1. Forker le dépôt
2. Créer une branche pour votre fonctionnalité (`git checkout -b feature/ma-fonctionnalite`)
3. Commiter vos changements (`git commit -m 'Ajout de ma fonctionnalité'`)
4. Pousser vers la branche (`git push origin feature/ma-fonctionnalite`)
5. Ouvrir une Pull Request

---

## Licence

Ce projet est sous **licence LGPL-3.0** (GNU Lesser General Public License version 3).

**Points essentiels de la LGPL :**
- **Liberté d'utilisation** : Vous pouvez utiliser, modifier et distribuer le code
- **Obligation de mention** : Vous devez conserver les mentions de copyright et de licence
- **Modifications ouvertes** : Si vous modifiez le code source, vous devez publier vos modifications sous LGPL
- **Lien dynamique autorisé** : Vous pouvez lier cette bibliothèque à des logiciels propriétaires sans ouvrir leur code
- **Pas de contrainte sur l'application finale** : Votre application utilisant cette bibliothèque n'est pas obligée d'être open source

Voir le fichier [LICENSE](LICENSE) pour le texte complet de la licence.

---

## Support

Pour toute question ou problème, veuillez ouvrir une issue sur GitHub.
