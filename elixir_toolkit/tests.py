import re
from datetime import date

from django.test import SimpleTestCase, TestCase
from django.template import Context, Template, TemplateSyntaxError
from django import forms
from django.core import validators
from django.core.exceptions import ValidationError
from django_ckeditor_5.fields import CKEditor5Field

from crispy_forms.helper import FormHelper
from elixir_toolkit.forms import (
    IBANField,
    limit_length,
    MultipleFileField,
    ToolkitFileField,
    ROW_CLASS,
    COLUMN_FULL_CLASS,
    COLUMN_HALF_CLASS,
    COLUMN_THIRD_CLASS,
)
from elixir_toolkit.validators import (
    FrenchIBANValidator,
    FrenchPhoneNumberValidator,
    normalize_french_phone_number,
    FRENCH_PHONE_INPUT_PATTERN,
)
from elixir_toolkit.utils import as_dict_list, make_links_relative, replace_link_prefix
from elixir_toolkit.fields import SanitizedCKEditor5Field
from elixir_toolkit.html_sanitizer import sanitize_html

class ToolkitBaseTest(TestCase):
    """Classe de base pour partager la logique de rendu des templates."""
    def render_template(self, string, context=None):
        context = Context(context or {})
        return Template(string).render(context)

class ToolkitButtonsTest(ToolkitBaseTest):
    def test_ui_button_basic_render(self):
        """Vérifie qu'un bouton simple a les bonnes classes et le texte"""
        template = "{% load elixir_toolkit_tags %}{% ui_button text='Mon Bouton' %}"
        rendered = self.render_template(template)
        
        self.assertIn('class="button "', rendered)
        self.assertIn('<span>Mon Bouton</span>', rendered)

    def test_ui_button_primary_inheritance(self):
        """Vérifie que ui_button_primary ajoute bien 'is-primary'"""
        template = "{% load elixir_toolkit_tags %}{% ui_button_primary text='Valider' %}"
        rendered = self.render_template(template)
        
        self.assertIn('is-primary', rendered)

    def test_attribute_transformation(self):
        """Vérifie que l'underscore devient un tiret (data_id -> data-id)"""
        template = "{% load elixir_toolkit_tags %}{% ui_button text='Outil' data_id='123' %}"
        rendered = self.render_template(template)
        
        self.assertIn('data-id="123"', rendered)
        self.assertNotIn('data_id', rendered)

    def test_icon_rendering(self):
        """Vérifie que l'icône est présente si demandée"""
        template = "{% load elixir_toolkit_tags %}{% ui_button text='Email' icon='fas fa-envelope' %}"
        rendered = self.render_template(template)
        
        self.assertIn('<i class="fas fa-envelope"></i>', rendered)
        self.assertIn('<span class="icon" aria-hidden="true">', rendered)


class ToolkitValidationTest(ToolkitBaseTest):
    def test_file_input_error_bulma_styling(self):
        class MockForm(forms.Form):
            file_field = forms.FileField(label="CV", help_text="PDF uniquement", required=True)

        form = MockForm(data={})
        field = form['file_field']
        
        template = '{% include "elixir_toolkit/components/fields/file_input.html" with field=field %}'
        rendered = self.render_template(template, {'field': field})

        self.assertIn('is-danger', rendered)
        self.assertIn('class="help is-danger"', rendered)
        self.assertIn(field.errors[0], rendered)
        self.assertIn('PDF uniquement', rendered)

    def test_file_input_shows_initial_file(self):
        """Le fichier déjà enregistré (data-initial-name / data-initial-url) est affiché,
        ouvrable, et le retirer coche la case `<champ>-clear`."""
        class MockForm(forms.Form):
            file_field = forms.FileField(
                required=False,
                widget=forms.FileInput(attrs={"data-initial-name": "mandat.pdf", "data-initial-url": "/docs/1/"}),
            )

        field = MockForm()['file_field']
        template = '{% include "elixir_toolkit/components/fields/file_input.html" with field=field %}'
        rendered = self.render_template(template, {'field': field})

        self.assertIn('data-initial-name="mandat.pdf"', rendered)
        self.assertIn('data-initial-url="/docs/1/"', rendered)
        self.assertIn('id="id_file_field-clear_id"', rendered)
        self.assertIn("fileInput.dataset.initialName", rendered)
        self.assertIn("fileInput.dataset.initialUrl", rendered)
        self.assertIn("clearCheckbox.checked = true", rendered)

    def test_ui_select_manual_options(self):
        template = """
            {% load elixir_toolkit_tags %}
            {% ui_select name="test" options="[('A', 'Alpha'), ('B', 'Beta')]" selected="A" %}
        """
        rendered = self.render_template(template)
        
        self.assertIn('value="A"', rendered)
        self.assertIn('selected', rendered)
        self.assertIn('Alpha', rendered)

    def test_ui_select_on_initialize_does_not_use_instance_before_assignment(self):
        """onInitialize s'exécute pendant `$el.selectize(config)`, avant l'affectation
        de `var instance` : y lire `instance.$control` lève une TypeError qui interrompt
        l'init (handler de reset non branché, classe `input` absente)."""
        rendered = self.render_template(
            "{% load elixir_toolkit_tags %}{% ui_select name='test' options=\"[('A', 'Alpha')]\" %}"
        )
        on_initialize = rendered[rendered.index('onInitialize:'):rendered.index('onDropdownOpen:')]

        self.assertNotIn('instance.', on_initialize)
        self.assertIn('self.$control', on_initialize)


class ToolkitSelectizeTest(ToolkitBaseTest):
    def test_ui_select_tag_parsing(self):
        """Vérifie que le tag ui_select transforme bien une string d'options en HTML"""
        template = """
            {% load elixir_toolkit_tags %}
            {% ui_select name="color" options="[('red', 'Rouge'), ('blue', 'Bleu')]" selected="red" %}
        """
        rendered = self.render_template(template)
        
        self.assertIn('id="id_color"', rendered)
        self.assertIn('value="red"', rendered)
        self.assertIn('selected', rendered)
        # CORRECTION : On cherche la classe sans le préfixe 'class=' pour éviter les erreurs d'espaces
        self.assertIn('selectize-control', rendered)

    def test_ui_select_form_integration(self):
        """Vérifie le rendu du select lorsqu'il est lié à un champ Django"""
        class MockSelectForm(forms.Form):
            choice = forms.ChoiceField(
                choices=[('A', 'Option A')],
                help_text="Besoin d'aide ?",
                required=True
            )

        form = MockSelectForm(data={})
        field = form['choice']
        
        template = '{% include "elixir_toolkit/components/select.html" with field=field name="choice" element_id="id_choice" %}'
        rendered = self.render_template(template, {'field': field})

        self.assertIn("Besoin d'aide ?", rendered)

    def test_ui_select_icon_rendering(self):
        """Vérifie que l'icône Bulma est bien injectée dans le select"""
        template = """
            {% load elixir_toolkit_tags %}
            {% ui_select name="test" options="[]" icon="fa-user" %}
        """
        rendered = self.render_template(template)
        
        self.assertIn('has-icons-left', rendered)
        self.assertIn('fa-user', rendered)
        

class ToolkitFilterBarTest(ToolkitBaseTest):
    def test_filter_bar_basic_render(self):
        filters = [('active', 'Actifs'), ('closed', 'Fermés')]
        template = "{% load elixir_toolkit_tags %}{% ui_filter_bar filters=filters %}"
        rendered = self.render_template(template, {'filters': filters})
        
        self.assertIn('Tout', rendered)
        self.assertIn('data-filter="active"', rendered)
        self.assertIn('Actifs', rendered)

    def test_filter_bar_identifier(self):
        filters = [('1', 'Un')]
        template = "{% load elixir_toolkit_tags %}{% ui_filter_bar filters=filters identifier='projects' %}"
        rendered = self.render_template(template, {'filters': filters})
        
        self.assertIn('id="filter-system-projects"', rendered)
        self.assertIn("getElementById('filter-system-projects')", rendered)
        self.assertIn("identifier: 'projects'", rendered)

    def test_filter_bar_default_identifier(self):
        filters = []
        template = "{% load elixir_toolkit_tags %}{% ui_filter_bar filters=filters %}"
        rendered = self.render_template(template, {'filters': filters})
        
        self.assertIn('id="filter-system-default"', rendered)

    def test_filter_bar_simple_list_normalization(self):
        """Vérifie la conversion d'une liste simple en data-group=0"""
        filters = [('red', 'Rouge')]
        template = "{% load elixir_toolkit_tags %}{% ui_filter_bar filters=filters %}"
        rendered = self.render_template(template, {'filters': filters})
        
        self.assertIn('data-filter="red"', rendered)
        self.assertIn('data-group="0"', rendered)

    def test_filter_bar_multi_list_rendering(self):
        """Vérifie la gestion des groupes multiples (listes de listes)"""
        multi_filters = [
            [('red', 'Rouge')],
            [('small', 'Petit')]
        ]
        template = "{% load elixir_toolkit_tags %}{% ui_filter_bar filters=filters identifier='multi' %}"
        rendered = self.render_template(template, {'filters': multi_filters})

        self.assertIn('data-filter="red"', rendered)
        self.assertIn('data-group="0"', rendered)
        self.assertIn('data-filter="small"', rendered)
        self.assertIn('data-group="1"', rendered)

    def test_filter_bar_empty_list(self):
        """Vérifie que le composant reste stable si vide"""
        template = "{% load elixir_toolkit_tags %}{% ui_filter_bar filters=filters %}"
        rendered = self.render_template(template, {'filters': []})
        
        self.assertIn('Tout', rendered)
        self.assertNotIn('data-group="0"', rendered)
        

class ToolkitListTest(ToolkitBaseTest):
    def test_ui_list_basic_rendering(self):
        """Vérifie que la liste affiche le titre, la description et l'extra"""
        items = [{
            'id': 10,
            'name': 'Consultation',
            'info': '12/03/2024',
            'price': '25€'
        }]
        # On précise bien les noms de champs correspondants au dictionnaire
        template = "{% load elixir_toolkit_tags %}{% ui_list items=items title_field='name' desc_field='info' extra_field='price' %}"
        rendered = self.render_template(template, {'items': items})
        
        self.assertIn('Consultation', rendered)
        self.assertIn('12/03/2024', rendered)
        self.assertIn('25€', rendered)
        self.assertIn('fa-angle-right', rendered)

    def test_ui_list_tag_and_icon(self):
        """Vérifie le rendu du badge (tag) et de l'icône principale"""
        items = [{
            'name': 'Test',
            'patient': 'Jean Dupont',
            'type': 'pills'
        }]
        template = """
            {% load elixir_toolkit_tags %}
            {% ui_list items=items title_field='name' tag_label_field='patient' icon_field='type' %}
        """
        rendered = self.render_template(template, {'items': items})
        
        self.assertIn('Jean Dupont', rendered)
        self.assertIn('fa-pills', rendered)
        self.assertIn('tag is-primary', rendered)

    def test_ui_list_accessible_without_link_url(self):
        """Sans link_url_name : pas de lien factice href="#" ni de container cliquable
        (WCAG 2.1.1 / 4.1.2) — le titre est alors du texte simple."""
        items = [{'id': 1, 'name': 'Lien Test'}]
        template = "{% load elixir_toolkit_tags %}{% ui_list items=items title_field='name' %}"
        rendered = self.render_template(template, {'items': items})

        self.assertNotIn('href="#"', rendered)
        self.assertNotIn('is-clickable-container', rendered)
        self.assertIn('Lien Test', rendered)
        # Icônes décoratives masquées aux lecteurs d'écran (1.1.1)
        self.assertIn('aria-hidden="true"', rendered)

    def test_ui_list_empty_state(self):
        """Vérifie le message si la liste est vide"""
        template = "{% load elixir_toolkit_tags %}{% ui_list items=items %}"
        rendered = self.render_template(template, {'items': []})
        
        self.assertIn('Aucun élément à afficher', rendered)
        

class ToolkitTableTest(ToolkitBaseTest):
    def test_ui_table_structure_and_tags(self):
        """Vérifie que le nouveau ui_table génère bien le conteneur Bulma et intègre les sous-composants"""
        template = """
            {% load elixir_toolkit_tags %}
            {% ui_table css_classes="is-striped" %}
                <thead>
                    <tr><th>Nom</th><th>Statut</th></tr>
                </thead>
                <tbody>
                    <tr>
                        <td>Test</td>
                        <td>{% ui_tag text="OK" color="success" %}</td>
                    </tr>
                </tbody>
            {% end_ui_table %}
        """
        rendered = self.render_template(template)
        
        # Vérifie la présence du conteneur responsive et des classes Bulma
        self.assertIn('class="table-container"', rendered)
        self.assertIn('class="table is-fullwidth is-hoverable is-striped"', rendered)
        # Vérifie que le sous-composant tag s'est bien rendu à l'intérieur
        self.assertIn('tag is-success is-light', rendered)
        self.assertIn('OK', rendered)

    def test_ui_table_filterable_basic(self):
        """Vérifie que le ui_table avec filtrage génère les bons attributs data"""
        template = """
            {% load elixir_toolkit_tags %}
            {% ui_table css_classes="is-striped" filterable=True %}
                <thead>
                    <tr><th>Nom</th><th>Statut</th></tr>
                </thead>
                <tbody>
                    <tr><td>Test</td><td>OK</td></tr>
                </tbody>
            {% end_ui_table %}
        """
        rendered = self.render_template(template)
        
        # Vérifie la présence des attributs de filtrage
        self.assertIn('data-filterable="true"', rendered)
        self.assertIn('class="table-container"', rendered)

    def test_ui_table_filterable_with_columns(self):
        """Vérifie que le ui_table avec filtrage sur colonnes spécifiques génère les bons attributs"""
        template = """
            {% load elixir_toolkit_tags %}
            {% ui_table css_classes="is-striped" filterable=True filter_columns="0,2" %}
                <thead>
                    <tr><th>Nom</th><th>Statut</th><th>Email</th></tr>
                </thead>
                <tbody>
                    <tr><td>Test</td><td>OK</td><td>test@example.com</td></tr>
                </tbody>
            {% end_ui_table %}
        """
        rendered = self.render_template(template)
        
        # Vérifie la présence des attributs de filtrage avec colonnes
        self.assertIn('data-filterable="true"', rendered)
        self.assertIn('data-filter-columns="0,2"', rendered)

    def test_ui_table_filterable_with_target(self):
        """Vérifie que le ui_table avec filtrage et cible spécifique génère les bons attributs"""
        template = """
            {% load elixir_toolkit_tags %}
            {% ui_table css_classes="is-striped" filterable=True filter_target="#search-input" %}
                <thead>
                    <tr><th>Nom</th><th>Statut</th></tr>
                </thead>
                <tbody>
                    <tr><td>Test</td><td>OK</td></tr>
                </tbody>
            {% end_ui_table %}
        """
        rendered = self.render_template(template)
        
        # Vérifie la présence des attributs de filtrage avec cible
        self.assertIn('data-filterable="true"', rendered)
        self.assertIn('data-filter-target="#search-input"', rendered)

    def test_ui_table_filterable_with_id(self):
        """Vérifie que le ui_table avec filtrage et identifiant personnalisé génère les bons attributs"""
        template = """
            {% load elixir_toolkit_tags %}
            {% ui_table css_classes="is-striped" filterable=True filter_id="my-custom-table" filter_columns="1" %}
                <thead>
                    <tr><th>Nom</th><th>Statut</th></tr>
                </thead>
                <tbody>
                    <tr><td>Test</td><td>OK</td></tr>
                </tbody>
            {% end_ui_table %}
        """
        rendered = self.render_template(template)
        
        # Vérifie la présence des attributs de filtrage avec identifiant
        self.assertIn('data-filterable="true"', rendered)
        self.assertIn('data-filter-id="my-custom-table"', rendered)
        self.assertIn('data-filter-columns="1"', rendered)

    def test_ui_table_with_id_attribute(self):
        """Vérifie que le ui_table avec id génère bien l'attribut id sur le tableau"""
        template = """
            {% load elixir_toolkit_tags %}
            {% ui_table id="my-table-id" css_classes="is-striped" %}
                <thead>
                    <tr><th>Nom</th><th>Statut</th></tr>
                </thead>
                <tbody>
                    <tr><td>Test</td><td>OK</td></tr>
                </tbody>
            {% end_ui_table %}
        """
        rendered = self.render_template(template)
        
        # Vérifie que l'id est bien appliqué sur la balise table
        self.assertIn('id="my-table-id"', rendered)

    def test_ui_table_with_id_and_filter_id_separate(self):
        """Vérifie que id et filter_id peuvent être différents"""
        template = """
            {% load elixir_toolkit_tags %}
            {% ui_table id="table-id" css_classes="is-striped" filterable=True filter_id="filter-id" filter_columns="0,1" %}
                <thead>
                    <tr><th>Nom</th><th>Statut</th></tr>
                </thead>
                <tbody>
                    <tr><td>Test</td><td>OK</td></tr>
                </tbody>
            {% end_ui_table %}
        """
        rendered = self.render_template(template)
        
        # Vérifie que l'id est sur le tableau
        self.assertIn('id="table-id"', rendered)
        # Vérifie que filter_id reste indépendant
        self.assertIn('data-filter-id="filter-id"', rendered)
        self.assertIn('data-filter-columns="0,1"', rendered)


class ToolkitMessageBlockTest(ToolkitBaseTest):
    def test_block_basic_render(self):
        """Le contenu du block devient le corps du message, HTML préservé"""
        template = (
            "{% load elixir_toolkit_tags %}"
            "{% ui_message_block %}Du <strong>HTML</strong> libre.{% end_ui_message_block %}"
        )
        rendered = self.render_template(template)

        self.assertIn('class="message is-primary "', rendered)
        self.assertIn('<div class="message-body">', rendered)
        self.assertIn("Du <strong>HTML</strong> libre.", rendered)

    def test_block_title_and_header(self):
        template = (
            "{% load elixir_toolkit_tags %}"
            "{% ui_message_block title='Information' %}Corps.{% end_ui_message_block %}"
        )
        rendered = self.render_template(template)

        self.assertIn('<div class="message-header">', rendered)
        self.assertIn("Information", rendered)

    def test_block_title_is_escaped(self):
        template = (
            "{% load elixir_toolkit_tags %}"
            "{% ui_message_block title='<b>Gras</b>' %}Corps.{% end_ui_message_block %}"
        )
        rendered = self.render_template(template)

        self.assertIn("&lt;b&gt;Gras&lt;/b&gt;", rendered)
        self.assertNotIn("<b>Gras</b>", rendered)

    def test_block_color_variants(self):
        for tag_name, color_class in [
            ("ui_message_info_block", "is-info"),
            ("ui_message_success_block", "is-success"),
            ("ui_message_warning_block", "is-warning"),
            ("ui_message_danger_block", "is-danger"),
        ]:
            with self.subTest(tag_name=tag_name):
                template = (
                    "{% load elixir_toolkit_tags %}"
                    f"{{% {tag_name} %}}Corps.{{% end_{tag_name} %}}"
                )
                rendered = self.render_template(template)
                self.assertIn(f'class="message {color_class} "', rendered)

    def test_block_color_parameter(self):
        template = (
            "{% load elixir_toolkit_tags %}"
            "{% ui_message_block color='danger' %}Corps.{% end_ui_message_block %}"
        )
        rendered = self.render_template(template)

        self.assertIn('class="message is-danger "', rendered)

    def test_block_css_classes_and_html_attributes(self):
        template = (
            "{% load elixir_toolkit_tags %}"
            "{% ui_message_block css_classes='mb-4' id='mon-message' data_severity='high' %}"
            "Corps.{% end_ui_message_block %}"
        )
        rendered = self.render_template(template)

        self.assertIn('class="message is-primary mb-4"', rendered)
        self.assertIn('id="mon-message"', rendered)
        self.assertIn('data-severity="high"', rendered)

    def test_block_context_variables_rendered_and_escaped(self):
        template = (
            "{% load elixir_toolkit_tags %}"
            "{% ui_message_block %}Bonjour {{ nom }}{{ script }}{% end_ui_message_block %}"
        )
        rendered = self.render_template(template, {"nom": "Alice", "script": "<script>alert(1)</script>"})

        self.assertIn("Bonjour Alice", rendered)
        self.assertIn("&lt;script&gt;", rendered)
        self.assertNotIn("<script>", rendered)

    def test_block_rejects_inline_arguments(self):
        template = (
            "{% load elixir_toolkit_tags %}"
            "{% ui_message_block content='Texte' %}Corps.{% end_ui_message_block %}"
        )
        with self.assertRaises(TemplateSyntaxError):
            self.render_template(template)

    def test_inline_tags_still_work(self):
        """Compatibilité : les tags inline ui_message restent inchangés"""
        template = "{% load elixir_toolkit_tags %}{% ui_message content='Mon message' %}"
        rendered = self.render_template(template)

        self.assertIn('class="message is-primary "', rendered)
        self.assertIn("Mon message", rendered)


class ToolkitCollapsibleTest(ToolkitBaseTest):
    def test_collapsible_basic_render(self):
        """Contenu HTML préservé, bouton relié au contenu, caché tant que le JS n'a pas mesuré le débordement"""
        rendered = self.render_template(
            "{% load elixir_toolkit_tags %}"
            "{% ui_collapsible css_classes='box content' %}Du <strong>HTML</strong>{% end_ui_collapsible %}"
        )
        self.assertIn('class="collapsible box content" data-collapsible', rendered)
        self.assertIn("--collapsible-max-height: 10rem", rendered)
        self.assertIn("Du <strong>HTML</strong>", rendered)
        content_id = re.search(r'class="collapsible-content" id="([^"]+)"', rendered).group(1)
        self.assertIn(f'aria-controls="{content_id}"', rendered)
        self.assertIn('aria-expanded="false"', rendered)
        self.assertIn("collapsible-toggle is-hidden", rendered)
        self.assertIn("Afficher la suite", rendered)

    def test_collapsible_options(self):
        rendered = self.render_template(
            "{% load elixir_toolkit_tags %}"
            "{% ui_collapsible max_height='5rem' label_more='Lire plus' label_less='Lire moins' %}"
            "Texte{% end_ui_collapsible %}"
        )
        self.assertIn("--collapsible-max-height: 5rem", rendered)
        self.assertIn('data-label-more="Lire plus" data-label-less="Lire moins"', rendered)

    def test_collapsible_variables_escaped(self):
        """Les variables du bloc restent auto-échappées, le HTML du bloc n'est pas ré-échappé"""
        rendered = self.render_template(
            "{% load elixir_toolkit_tags %}{% ui_collapsible %}<p>{{ value }}</p>{% end_ui_collapsible %}",
            {"value": "<script>"},
        )
        self.assertIn("<p>&lt;script&gt;</p>", rendered)

    def test_collapsible_unique_ids(self):
        rendered = self.render_template(
            "{% load elixir_toolkit_tags %}"
            "{% ui_collapsible %}A{% end_ui_collapsible %}{% ui_collapsible %}B{% end_ui_collapsible %}"
        )
        ids = re.findall(r'class="collapsible-content" id="([^"]+)"', rendered)
        self.assertEqual(len(set(ids)), 2)

    def test_collapsible_assets_loaded(self):
        rendered = self.render_template("{% load elixir_toolkit_tags %}{% toolkit_assets %}")
        self.assertIn("elixir_toolkit/js/collapsible.js", rendered)
        self.assertIn("elixir_toolkit/css/collapsible.css", rendered)


class ToolkitStepperTest(ToolkitBaseTest):
    STEPS = ["Identification", "Question secrète", "Nouveau mot de passe"]

    def render_stepper(self, arguments="", **context):
        template = "{% load elixir_toolkit_tags %}{% ui_stepper steps " + arguments + " %}"
        return self.render_template(template, {"steps": self.STEPS, **context})

    def test_stepper_basic_render(self):
        """Vérifie la liste ordonnée, les numéros et les libellés"""
        rendered = self.render_stepper()

        self.assertIn('<ol class="ui-stepper " aria-label="Progression">', rendered)
        self.assertEqual(rendered.count('class="ui-stepper-step"'), 3)
        for label in self.STEPS:
            self.assertIn(f'<span class="ui-stepper-label">{label}</span>', rendered)
        self.assertNotIn('aria-current', rendered)
        self.assertNotIn('fa-check', rendered)

    def test_stepper_current_marks_previous_steps_done(self):
        """Par défaut, les étapes avant l'étape active sont complétées"""
        rendered = self.render_stepper("current=3")

        self.assertEqual(rendered.count('class="ui-stepper-step is-done"'), 2)
        self.assertIn('class="ui-stepper-step is-current" aria-current="step"', rendered)
        self.assertEqual(rendered.count('fa-check'), 2)
        self.assertIn('Étape 2 terminée', rendered)

    def test_stepper_explicit_completed(self):
        """Les étapes complétées peuvent être passées explicitement"""
        rendered = self.render_stepper('current=1 completed="2,3"')

        self.assertIn('class="ui-stepper-step is-current"', rendered)
        self.assertEqual(rendered.count('class="ui-stepper-step is-done"'), 2)

        rendered = self.render_stepper("current=2 completed=done", done=[])
        self.assertNotIn('is-done', rendered)

    def test_stepper_dict_steps(self):
        """Les étapes acceptent une description et une icône"""
        steps = [
            {"label": "Salarié", "description": "Identité", "icon": "fas fa-user"},
            {"label": "Observations"},
        ]
        rendered = self.render_stepper("current=2 css_classes='mb-0'", steps=steps)

        self.assertIn('<ol class="ui-stepper mb-0"', rendered)
        self.assertIn('<span class="ui-stepper-description">Identité</span>', rendered)
        # Étape complétée : la coche remplace l'icône
        self.assertNotIn('fas fa-user', rendered)

        rendered = self.render_stepper("current=1", steps=steps)
        self.assertIn('<i class="fas fa-user" aria-hidden="true"></i>', rendered)


class ToolkitDateInputTest(ToolkitBaseTest):
    """`ElixirToolkitConfig.ready()` patche `forms.DateInput` au démarrage : le
    `DateField` standard de Django suffit, sans widget spécifique à retenir.
    """

    def _form(self, data=None, initial=None):
        class DateForm(forms.Form):
            date_effet = forms.DateField(label="Date d'effet", required=False)

        return DateForm(data=data, initial=initial)

    def test_plain_date_field_renders_native_input(self):
        rendered = str(self._form()["date_effet"])

        self.assertIn('type="date"', rendered)
        self.assertIn('name="date_effet"', rendered)

    def test_plain_date_field_uses_iso_format(self):
        rendered = str(self._form(initial={"date_effet": date(2024, 2, 1)})["date_effet"])

        self.assertIn('value="2024-02-01"', rendered)

    def test_explicit_date_input_widget_is_native_too(self):
        class DateForm(forms.Form):
            date_effet = forms.DateField(widget=forms.DateInput(attrs={"type": "date"}))

        rendered = str(DateForm(initial={"date_effet": date(2024, 2, 1)})["date_effet"])

        self.assertIn('type="date"', rendered)
        self.assertIn('value="2024-02-01"', rendered)

    def test_explicit_format_stays_prioritary(self):
        rendered = forms.DateInput(format="%d/%m/%Y").render("date_fin", date(2024, 2, 1))

        self.assertIn('value="01/02/2024"', rendered)

    def test_date_field_cleans_iso_value(self):
        form = self._form(data={"date_effet": "2024-02-01"})

        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["date_effet"], date(2024, 2, 1))

    def test_datetime_and_time_inputs_are_untouched(self):
        self.assertNotIn('type="date"', forms.DateTimeInput().render("d", None))
        self.assertNotIn('type="date"', forms.TimeInput().render("t", None))

    def test_explicit_widget_override_still_wins(self):
        class DateForm(forms.Form):
            date_effet = forms.DateField(widget=forms.TextInput)

        self.assertIn('type="text"', str(DateForm()["date_effet"]))

    def test_toolkit_assets_loads_date_input_css_and_js(self):
        rendered = self.render_template("{% load elixir_toolkit_tags %}{% toolkit_assets %}")

        self.assertIn('elixir_toolkit/css/date-input.css', rendered)
        self.assertIn('elixir_toolkit/js/date-input.js', rendered)

    def test_date_input_js_dispatches_events_on_form_reset(self):
        """Le reset natif ne déclenche ni `input` ni `change` : date-input.js doit
        les émettre sur les champs date restaurés pour que les écouteurs
        (filtres de tableau, HTMX...) se réappliquent."""
        import pathlib
        js = pathlib.Path('elixir_toolkit/static/elixir_toolkit/js/date-input.js').read_text(encoding='utf-8')
        reset_handler = js[js.index("addEventListener('reset'"):js.index('function start()')]

        self.assertIn("new Event('input', { bubbles: true })", reset_handler)
        self.assertIn("new Event('change', { bubbles: true })", reset_handler)
        # uniquement si la valeur a changé (pas de requête HTMX inutile)
        self.assertIn('input.value === before[i]', reset_handler)

    def test_toolkit_assets_loads_bulma_checkbox_css(self):
        rendered = self.render_template("{% load elixir_toolkit_tags %}{% toolkit_assets %}")

        self.assertIn("elixir_toolkit/css/bulma-checkbox.css", rendered)

    def test_toolkit_assets_loads_bulma_radio_css(self):
        rendered = self.render_template("{% load elixir_toolkit_tags %}{% toolkit_assets %}")

        self.assertIn("elixir_toolkit/css/bulma-radio.css", rendered)

    def test_toolkit_assets_loads_fieldset_css(self):
        rendered = self.render_template("{% load elixir_toolkit_tags %}{% toolkit_assets %}")

        self.assertIn("elixir_toolkit/css/fieldset.css", rendered)


class ToolkitMaxLengthTest(ToolkitBaseTest):
    """`max_length` d'un `forms.CharField` (patché dans `apps.py`) : blocage
    navigateur via `data-max-length` (max-length.js) et validation serveur
    équivalente.
    """

    def _form(self, data=None, widget=None, max_length=10):
        class MessageForm(forms.Form):
            message = forms.CharField(required=False, max_length=max_length, widget=widget or forms.Textarea)

        return MessageForm(data=data)

    def _rich_widget(self):
        # Classe posée par django_ckeditor_5.widgets.CKEditor5Widget
        return forms.Textarea(attrs={"class": "django_ckeditor_5"})

    def test_text_field_gets_native_maxlength_and_data_attribute(self):
        rendered = str(self._form()["message"])

        self.assertIn('maxlength="10"', rendered)
        self.assertIn('data-max-length="10"', rendered)

    def test_field_without_max_length_is_untouched(self):
        rendered = str(self._form(max_length=None)["message"])

        self.assertNotIn('maxlength', rendered)
        self.assertNotIn('data-max-length', rendered)

    def test_text_field_rejects_too_long_value(self):
        form = self._form(data={"message": "x" * 11})

        self.assertFalse(form.is_valid())
        self.assertEqual(len(form.errors["message"]), 1)

    def test_text_field_counts_crlf_as_one_char(self):
        form = self._form(data={"message": "12345\r\n789"})

        self.assertTrue(form.is_valid())

    def test_rich_text_field_has_no_native_maxlength(self):
        rendered = str(self._form(widget=self._rich_widget())["message"])

        self.assertNotIn('maxlength=', rendered)
        self.assertIn('data-max-length="10"', rendered)

    def test_rich_text_field_counts_visible_text_only(self):
        form = self._form(data={"message": "<p><strong>" + "&amp;" * 10 + "</strong></p>"}, widget=self._rich_widget())

        self.assertTrue(form.is_valid())

    def test_rich_text_field_rejects_too_long_visible_text(self):
        form = self._form(data={"message": "<p>" + "x" * 11 + "</p>"}, widget=self._rich_widget())

        self.assertFalse(form.is_valid())
        self.assertIn("message", form.errors)

    def test_widget_replaced_after_init_uses_matching_validator(self):
        form = self._form(data={"message": "<p>" + "x" * 10 + "</p>"})
        form.fields["message"].widget = self._rich_widget()

        self.assertTrue(form.is_valid())

    def test_max_length_error_reported_with_other_errors(self):
        class MessageForm(forms.Form):
            message = forms.CharField(max_length=5, validators=[validators.RegexValidator(r"^\d+$")])

        form = MessageForm(data={"message": "abcdefgh"})

        self.assertFalse(form.is_valid())
        self.assertEqual(len(form.errors["message"]), 2)

    def test_custom_max_length_error_message(self):
        class MessageForm(forms.Form):
            message = forms.CharField(max_length=5, error_messages={"max_length": "Trop long."})

        form = MessageForm(data={"message": "x" * 6})

        self.assertEqual(form.errors["message"], ["Trop long."])

    def test_explicit_max_length_validator_is_kept(self):
        class MessageForm(forms.Form):
            message = forms.CharField(max_length=10, validators=[validators.MaxLengthValidator(3)])

        self.assertFalse(MessageForm(data={"message": "x" * 4}).is_valid())

    def test_ckeditor_model_field_max_length_reaches_form(self):
        form_field = CKEditor5Field(max_length=10).formfield()

        self.assertEqual(form_field.widget.attrs["data-max-length"], "10")
        self.assertNotIn("maxlength", form_field.widget.attrs)
        with self.assertRaises(ValidationError):
            form_field.clean("<p>" + "x" * 11 + "</p>")
        self.assertEqual(form_field.clean("<p>" + "x" * 10 + "</p>"), "<p>" + "x" * 10 + "</p>")

    def test_limit_length_changes_limit_after_init(self):
        form = self._form(data={"message": "x" * 11})
        limit_length(form.fields["message"], 20)

        self.assertIn('maxlength="20"', str(form["message"]))
        self.assertTrue(form.is_valid())

    def test_toolkit_assets_loads_max_length_js_after_ckeditor_loader(self):
        rendered = self.render_template("{% load elixir_toolkit_tags %}{% toolkit_assets %}")

        self.assertIn('elixir_toolkit/js/max-length.js', rendered)
        self.assertLess(
            rendered.index('elixir_toolkit/js/ckeditor-load-external-plugins.js'),
            rendered.index('elixir_toolkit/js/max-length.js'),
        )


class ToolkitDigitsOnlyTest(ToolkitBaseTest):
    """`data-digits-only` sur un champ : digits-only.js retire à la saisie tout
    caractère autre qu'un chiffre."""

    def test_toolkit_assets_loads_digits_only_js(self):
        rendered = self.render_template("{% load elixir_toolkit_tags %}{% toolkit_assets %}")

        self.assertIn('elixir_toolkit/js/digits-only.js', rendered)

    def test_digits_only_js_filters_non_digits_on_input(self):
        import pathlib
        js = pathlib.Path('elixir_toolkit/static/elixir_toolkit/js/digits-only.js').read_text(encoding='utf-8')

        # Délégation sur document : couvre aussi le contenu chargé en HTMX
        self.assertIn("document.addEventListener('input'", js)
        self.assertIn("[data-digits-only]", js)
        self.assertIn("/\\D/g", js)


class ToolkitIBANFieldTest(ToolkitBaseTest):
    """`IBANField` : valeur normalisée, `IBANValidator` et compteur de saisie
    (max-length.js) compté hors espaces de présentation."""

    def _form(self, data=None, **kwargs):
        class PaymentForm(forms.Form):
            iban = IBANField(required=False, **kwargs)

        return PaymentForm(data=data)

    def test_renders_counter_without_native_maxlength(self):
        rendered = str(self._form()["iban"])

        self.assertIn('data-max-length="34"', rendered)
        self.assertIn("data-max-length-counter", rendered)
        self.assertIn("data-max-length-ignore-spaces", rendered)
        # Les espaces de présentation ne doivent pas buter sur un maxlength natif
        self.assertNotIn("maxlength=", rendered)

    def test_cleans_presentation_spaces_and_case(self):
        form = self._form(data={"iban": "fr14 2004 1010 0505 0001 3m02 606"})

        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.cleaned_data["iban"], "FR1420041010050500013M02606")

    def test_rejects_invalid_iban(self):
        form = self._form(data={"iban": "FR14 2004 1010 0505 0001 3M02 607"})

        self.assertFalse(form.is_valid())
        self.assertIn("iban", form.errors)

    def test_spaces_do_not_count_in_max_length(self):
        # 27 caractères utiles + 6 espaces : sous la limite de 34 une fois normalisé
        form = self._form(data={"iban": "  FR14 2004 1010 0505 0001 3M02 606  "})

        self.assertTrue(form.is_valid(), form.errors)

    def test_rejects_value_over_34_chars(self):
        form = self._form(data={"iban": "FR" + "1" * 33})

        self.assertFalse(form.is_valid())

    def test_empty_value_not_validated(self):
        form = self._form(data={"iban": ""})

        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["iban"], "")

    def test_validators_overridable(self):
        form = self._form(data={"iban": "BE68 5390 0754 7034"}, validators=[FrenchIBANValidator()])

        self.assertFalse(form.is_valid())

    def test_max_length_js_counts_inputs_opt_in_and_ignores_spaces(self):
        import pathlib
        js = pathlib.Path('elixir_toolkit/static/elixir_toolkit/js/max-length.js').read_text(encoding='utf-8')

        self.assertIn("input[data-max-length][data-max-length-counter]", js)
        self.assertIn("data-max-length-ignore-spaces", js)

    def test_max_length_js_blocks_overflow_without_native_maxlength(self):
        import pathlib
        js = pathlib.Path('elixir_toolkit/static/elixir_toolkit/js/max-length.js').read_text(encoding='utf-8')

        # Sans `maxlength` natif (IBANField), frappe et collage bloqués en JS
        self.assertIn("if (!field.hasAttribute('maxlength')) blockOverflow(", js)
        self.assertIn("addEventListener('beforeinput'", js)

    def test_renders_browser_check_attribute(self):
        self.assertIn("data-iban", str(self._form()["iban"]))

    def test_hidden_widget_has_no_browser_check(self):
        class PaymentForm(forms.Form):
            iban = IBANField(required=False, widget=forms.HiddenInput)

        self.assertNotIn("data-iban", str(PaymentForm()["iban"]))

    def test_toolkit_assets_loads_iban_js(self):
        rendered = self.render_template("{% load elixir_toolkit_tags %}{% toolkit_assets %}")

        self.assertIn('elixir_toolkit/js/iban.js', rendered)

    def test_iban_js_blocks_submission_with_message_under_field(self):
        import pathlib
        js = pathlib.Path('elixir_toolkit/static/elixir_toolkit/js/iban.js').read_text(encoding='utf-8')

        # Délégation sur document (contenu HTMX), clé MOD-97, validité native du champ
        self.assertIn("document.addEventListener('input'", js)
        self.assertIn("input[data-iban]", js)
        self.assertIn("% 97", js)
        self.assertIn("setCustomValidity(message)", js)
        # Message sous le champ, relié au champ, affiché à l'échec de checkValidity / reportValidity
        self.assertIn("document.addEventListener('invalid'", js)
        self.assertIn("aria-describedby", js)
        self.assertIn("Les chiffres de contrôle de l'IBAN sont invalides.", js)


class ToolkitFileUploadHelpTextTest(ToolkitBaseTest):
    """help_text généré automatiquement à partir des propriétés du champ,
    écrasé totalement si `help_text` est transmis explicitement."""

    def test_toolkit_file_field_default_help_text(self):
        field = ToolkitFileField()

        self.assertEqual(
            field.help_text,
            "5 Mo maximum. Formats acceptés : PDF, PNG, JPG, JPEG."
        )

    def test_multiple_file_field_default_help_text(self):
        field = MultipleFileField()

        self.assertEqual(
            field.help_text,
            "5 fichiers maximum. 5 Mo maximum par fichier (5 Mo au total). "
            "Formats acceptés : PDF, PNG, JPG, JPEG."
        )

    def test_help_text_reflects_custom_properties(self):
        field = MultipleFileField(
            max_size=2 * 1024 * 1024,
            max_total_size=10 * 1024 * 1024,
            allowed_extensions=['pdf'],
            max_files=3,
        )

        self.assertEqual(
            field.help_text,
            "3 fichiers maximum. 2 Mo maximum par fichier (10 Mo au total). "
            "Formats acceptés : PDF."
        )

    def test_help_text_formats_sub_megabyte_sizes(self):
        field = ToolkitFileField(max_size=512 * 1024)

        self.assertIn("512 Ko maximum", field.help_text)

    def test_explicit_help_text_overrides_generated(self):
        single = ToolkitFileField(help_text="Mon texte personnalisé")
        multiple = MultipleFileField(help_text="Autre texte")

        self.assertEqual(single.help_text, "Mon texte personnalisé")
        self.assertEqual(multiple.help_text, "Autre texte")


class ToolkitFileUploadWidgetAttrsTest(ToolkitBaseTest):
    """Attributs data-* et accept transmis au widget pour le JS de file_input.html."""

    def test_toolkit_file_field_widget_attrs(self):
        field = ToolkitFileField(max_size=10 * 1024 * 1024, allowed_extensions=["pdf", "png"])
        attrs = field.widget_attrs(field.widget)

        self.assertEqual(attrs["data-max-size"], 10 * 1024 * 1024)
        self.assertEqual(attrs["data-max-total-size"], 10 * 1024 * 1024)
        self.assertEqual(attrs["accept"], ".pdf,.png")

    def test_multiple_file_field_widget_attrs(self):
        field = MultipleFileField(
            max_size=2 * 1024 * 1024,
            max_total_size=10 * 1024 * 1024,
            allowed_extensions=["pdf"],
        )
        attrs = field.widget_attrs(field.widget)

        self.assertEqual(attrs["data-max-total-size"], 10 * 1024 * 1024)
        self.assertEqual(attrs["accept"], ".pdf")


class AsDictListTest(TestCase):
    """Normalisation des balises XML répétables (voir `as_dict_list`)."""

    def test_dict_unique_devient_liste(self):
        self.assertEqual(as_dict_list({"id": "1"}), [{"id": "1"}])

    def test_liste_conserve_les_dicts(self):
        items = [{"id": "1"}, {"id": "2"}]
        self.assertEqual(as_dict_list(items), items)

    def test_liste_filtre_les_non_dicts(self):
        self.assertEqual(as_dict_list([{"id": "1"}, "bruit", 42]), [{"id": "1"}])

    def test_none_ou_vide_renvoie_liste_vide(self):
        self.assertEqual(as_dict_list(None), [])
        self.assertEqual(as_dict_list(""), [])
        self.assertEqual(as_dict_list("texte"), [])


class FrenchPhoneNumberValidatorTest(TestCase):
    """Validateur et normalisation des numéros de téléphone français."""

    def test_accepts_national_format(self):
        validator = FrenchPhoneNumberValidator()
        validator("0612345678")
        validator("01 23 45 67 89")
        validator("04-56-78-90-12")
        validator("05.67.89.01.23")

    def test_accepts_international_format(self):
        validator = FrenchPhoneNumberValidator()
        validator("+33612345678")
        validator("+33 6 12 34 56 78")
        validator("0033 6 12 34 56 78")
        validator("0033612345678")

    def test_accepts_33_prefix_without_plus(self):
        validator = FrenchPhoneNumberValidator()
        validator("33612345678")

    def test_empty_values_are_not_validated(self):
        validator = FrenchPhoneNumberValidator()
        validator(None)
        validator("")

    def test_rejects_invalid_numbers(self):
        validator = FrenchPhoneNumberValidator()
        for value in ("1234567890", "061234567", "06123456789", "+3312345678", "hello", "+441234567890"):
            with self.assertRaises(ValidationError):
                validator(value)

    def test_normalize_rewrites_international_to_national(self):
        self.assertEqual(normalize_french_phone_number("+33 6 12 34 56 78"), "0612345678")
        self.assertEqual(normalize_french_phone_number("+33612345678"), "0612345678")
        self.assertEqual(normalize_french_phone_number("0033 6 12 34 56 78"), "0612345678")
        self.assertEqual(normalize_french_phone_number("33612345678"), "0612345678")

    def test_normalize_keeps_national_format_without_separators(self):
        self.assertEqual(normalize_french_phone_number("06 12 34 56 78"), "0612345678")
        self.assertEqual(normalize_french_phone_number("01-23-45-67-89"), "0123456789")

    def test_normalize_returns_none_for_empty_values(self):
        self.assertIsNone(normalize_french_phone_number(None))
        self.assertIsNone(normalize_french_phone_number(""))

    def test_normalize_rejects_invalid_numbers(self):
        with self.assertRaises(ValidationError):
            normalize_french_phone_number("+44 20 7946 0958")

    def test_input_pattern_matches_same_formats_as_validator(self):
        import re
        pattern = re.compile(FRENCH_PHONE_INPUT_PATTERN)
        validator = FrenchPhoneNumberValidator()
        valid = ["0612345678", "01 23 45 67 89", "04-56-78-90-12", "+33612345678",
                 "+33 6 12 34 56 78", "0033 6 12 34 56 78", "33612345678"]
        invalid = ["1234567890", "061234567", "06123456789", "+3312345678", "+441234567890"]
        for value in valid:
            validator(value)
            self.assertIsNotNone(pattern.fullmatch(value), value)
        for value in invalid:
            with self.assertRaises(ValidationError):
                validator(value)
            self.assertIsNone(pattern.fullmatch(value), value)

    def test_validator_in_form_field(self):
        class PhoneForm(forms.Form):
            phone = forms.CharField(validators=[FrenchPhoneNumberValidator()])

        self.assertTrue(PhoneForm(data={"phone": "+33 6 12 34 56 78"}).is_valid())
        self.assertFalse(PhoneForm(data={"phone": "06 12 34"}).is_valid())

class ToolkitLayoutColumnsTest(TestCase):
    """Constantes de grille Bulma standard pour les Layouts crispy."""

    def test_columns_constants_values(self):
        from elixir_toolkit import forms as toolkit_forms
        self.assertEqual(toolkit_forms.ROW_CLASS, "columns is-multiline")
        self.assertEqual(toolkit_forms.COLUMN_THIRD_CLASS, "column is-6-tablet is-4-desktop")
        self.assertEqual(toolkit_forms.COLUMN_HALF_CLASS, "column is-12-mobile is-6-tablet")
        self.assertEqual(toolkit_forms.COLUMN_QUARTER_CLASS, "column is-12-mobile is-3-tablet")
        self.assertEqual(toolkit_forms.COLUMN_FULL_CLASS, "column")

    def test_layout_renders_standard_grid(self):
        from crispy_forms.layout import Div, Layout
        from crispy_forms.helper import FormHelper
        from crispy_forms.utils import render_crispy_form
        from elixir_toolkit.forms import (
            ROW_CLASS,
            COLUMN_FULL_CLASS,
            COLUMN_HALF_CLASS,
            COLUMN_THIRD_CLASS,
        )

        class FakeForm(forms.Form):
            name = forms.CharField(label="Nom")
            email = forms.EmailField(label="Email")
            message = forms.CharField(label="Message")

            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                self.helper = FormHelper()
                self.helper.form_tag = False
                self.helper.layout = Layout(
                    Div(
                        Div("name", css_class=COLUMN_HALF_CLASS),
                        Div("email", css_class=COLUMN_HALF_CLASS),
                        css_class=ROW_CLASS,
                    ),
                    Div(
                        Div("name", css_class=COLUMN_THIRD_CLASS),
                        Div("email", css_class=COLUMN_THIRD_CLASS),
                        Div("message", css_class=COLUMN_THIRD_CLASS),
                        css_class=ROW_CLASS,
                    ),
                    Div("message", css_class=COLUMN_FULL_CLASS),
                )

        html = render_crispy_form(FakeForm())
        self.assertIn("columns is-multiline", html)
        self.assertIn(COLUMN_HALF_CLASS, html)
        self.assertIn(COLUMN_THIRD_CLASS, html)
        self.assertIn(COLUMN_FULL_CLASS, html)


class ToolkitFormHelperTest(TestCase):
    """`SuperFormHelper` / `CustomFormHelper` : scripts de validation et de loading."""

    def make_form_class(self):
        from crispy_forms.layout import Layout
        from elixir_toolkit.forms import CustomFormHelper

        class FakeForm(CustomFormHelper, forms.Form):
            name = forms.CharField(label="Nom")
            layout = Layout("name")  # layout de classe, partagé par toutes les instances

        return FakeForm

    def render(self, form):
        from crispy_forms.utils import render_crispy_form
        return render_crispy_form(form)

    def test_custom_form_helper_defaults(self):
        from elixir_toolkit.forms import SuperFormHelper

        helper = self.make_form_class()().helper

        self.assertIsInstance(helper, SuperFormHelper)
        self.assertFalse(helper.form_tag)
        self.assertTrue(helper.enable_form_validator)
        self.assertTrue(helper.enable_submit_button_loading)

    def test_scripts_work_for_htmx_loaded_forms(self):
        """Formulaire injecté par HTMX : DOMContentLoaded est passé, les scripts s'exécutent tout de suite."""
        html = self.render(self.make_form_class()())

        self.assertIn('id="id_name"', html)
        self.assertEqual(html.count("document.currentScript"), 2)
        self.assertIn("document.readyState === 'loading'", html)
        self.assertIn("is-loading", html)
        self.assertIn("input-error", html)
        # Loading retiré si la requête HTMX échoue ou ne redirige pas.
        self.assertIn("htmx:afterRequest", html)

    def test_layout_not_mutated_by_rendering(self):
        """Rendus successifs : les scripts ne s'accumulent pas dans le layout partagé."""
        form_class = self.make_form_class()
        fields_before = len(form_class.layout.fields)

        self.render(form_class())
        html = self.render(form_class())

        self.assertEqual(len(form_class.layout.fields), fields_before)
        self.assertEqual(html.count("<script>"), 2)

    def test_super_form_helper_without_options_adds_no_script(self):
        from crispy_forms.layout import Layout
        from elixir_toolkit.forms import SuperFormHelper

        class FakeForm(forms.Form):
            name = forms.CharField(label="Nom")

            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                self.helper = SuperFormHelper()
                self.helper.form_tag = False
                self.helper.layout = Layout("name")

        self.assertNotIn("<script>", self.render(FakeForm()))

    def test_custom_form_helper_setter_overrides_helper(self):
        form = self.make_form_class()()
        custom = FormHelper()

        form.helper = custom

        self.assertIs(form.helper, custom)

    def test_custom_form_helper_property_override(self):
        """Personnalisation par surcharge de la propriété `helper` (`super().helper`)."""
        form_class = self.make_form_class()

        class OverriddenForm(form_class):
            @property
            def helper(self):
                helper = super().helper
                helper.enable_submit_button_loading = False
                return helper

        html = self.render(OverriddenForm())

        self.assertIn("input-error", html)
        self.assertNotIn("is-loading", html)


class ToolkitAccessibilityTest(ToolkitBaseTest):
    """Conformité WCAG 2.1 AA des composants rendus (revue accessibilité)."""

    def test_button_icon_is_aria_hidden(self):
        """1.1.1 : l'icône décorative d'un bouton est masquée aux lecteurs d'écran"""
        rendered = self.render_template(
            "{% load elixir_toolkit_tags %}{% ui_button text='Supprimer' icon='fas fa-trash' %}"
        )
        self.assertIn('<span class="icon" aria-hidden="true">', rendered)

    def test_chevron_and_tag_icons_aria_hidden(self):
        rendered = self.render_template("{% load elixir_toolkit_tags %}{% ui_chevron direction='right' %}")
        self.assertIn('aria-hidden="true"', rendered)
        rendered = self.render_template(
            "{% load elixir_toolkit_tags %}{% ui_tag text='Actif' icon='fas fa-check' %}"
        )
        self.assertIn('aria-hidden="true"', rendered)

    def test_ui_th_has_scope_col(self):
        """1.3.1 : les en-têtes de tableau ont scope="col" """
        rendered = self.render_template(
            "{% load elixir_toolkit_tags %}{% ui_th %}Nom{% end_ui_th %}"
        )
        self.assertIn('scope="col"', rendered)

    def test_filter_bar_buttons_have_aria_pressed(self):
        """4.1.2 / 1.4.1 : boutons à bascule avec aria-pressed (état non couleur seul)"""
        filters = [('active', 'Actifs'), ('closed', 'Fermés')]
        rendered = self.render_template(
            "{% load elixir_toolkit_tags %}{% ui_filter_bar filters=filters %}",
            {'filters': filters},
        )
        self.assertIn('aria-pressed="true"', rendered)   # bouton « Tout » actif
        self.assertEqual(rendered.count('aria-pressed="false"'), 2)
        self.assertIn("setPressed(this, true)", rendered)  # synchro JS de l'état

    def test_form_confirm_submit_modal_is_a_dialog(self):
        """4.1.2 : élément <dialog> natif (sans role="dialog") + aria-modal + aria-labelledby, fermeture « Fermer » (3.1.1)"""
        rendered = self.render_template(
            "{% load elixir_toolkit_tags %}{% ui_form_confirm_submit form_id='my-form' modal_title='Confirmer' %}"
        )
        self.assertIn('<dialog', rendered)
        self.assertNotIn('role="dialog"', rendered)
        self.assertIn('aria-modal="true"', rendered)
        self.assertIn('aria-labelledby="form-confirm-title-my-form"', rendered)
        self.assertIn('id="form-confirm-title-my-form"', rendered)
        self.assertIn('aria-label="Fermer"', rendered)
        self.assertNotIn('aria-label="close"', rendered)

    def test_message_roles(self):
        """4.1.3 : role=status par défaut, role=alert pour danger, surchargeable"""
        rendered = self.render_template(
            "{% load elixir_toolkit_tags %}{% ui_message content='Info' %}"
        )
        self.assertIn('role="status"', rendered)

        rendered = self.render_template(
            "{% load elixir_toolkit_tags %}{% ui_message_danger content='Erreur' %}"
        )
        self.assertIn('role="alert"', rendered)

        rendered = self.render_template(
            "{% load elixir_toolkit_tags %}{% ui_message content='Info' role='log' %}"
        )
        self.assertIn('role="log"', rendered)

    def test_message_block_danger_is_alert(self):
        rendered = self.render_template(
            "{% load elixir_toolkit_tags %}{% ui_message_danger_block %}Erreur{% end_ui_message_danger_block %}"
        )
        self.assertIn('role="alert"', rendered)

    def test_ui_select_has_no_aria_label_overriding_visible_label(self):
        """4.1.2 : le nom accessible vient du label visible (for=), pas d'un aria-label"""
        class F(forms.Form):
            color = forms.ChoiceField(label="Couleur", choices=[('red', 'Rouge')], required=False)

        field = F()['color']
        rendered = self.render_template(
            '{% include "elixir_toolkit/components/select.html" with field=field label=field.label name="color" element_id="id_color" %}',
            {'field': field},
        )
        self.assertIn('for="id_color"', rendered)
        self.assertNotIn('aria-label="color"', rendered)

    def test_ui_select_field_errors_are_linked(self):
        """3.3.1 / 4.1.2 : erreurs reliées au champ (aria-invalid + aria-describedby)"""
        class F(forms.Form):
            choice = forms.ChoiceField(choices=[('A', 'Option A')], required=True)

        form = F(data={})
        self.assertFalse(form.is_valid())
        field = form['choice']
        rendered = self.render_template(
            '{% include "elixir_toolkit/components/select.html" with field=field name="choice" element_id="id_choice" %}',
            {'field': field},
        )
        self.assertIn('aria-invalid="true"', rendered)
        self.assertIn('aria-describedby="id_choice_error"', rendered)
        self.assertIn('id="id_choice_error"', rendered)

    def test_ui_field_uses_dl_semantics(self):
        """1.3.1 : couple libellé/valeur en dl/dt/dd, contraste du libellé renforcé"""
        rendered = self.render_template(
            "{% load elixir_toolkit_tags %}{% ui_field label='Code NAF' value='6201Z' %}"
        )
        self.assertIn('<dl>', rendered)
        self.assertIn('<dt', rendered)
        self.assertIn('<dd', rendered)
        self.assertIn('has-text-grey', rendered)

    def test_password_widget_toggle_is_a_button(self):
        """2.1.1 / 4.1.2 : bascule voir/masquer = vrai bouton avec aria-pressed et nom"""
        class P(forms.Form):
            password = forms.CharField(widget=forms.PasswordInput, label="Mot de passe")

        form = P()
        rendered = self.render_template(
            '{% include "elixir_toolkit/components/fields/password_input.html" with field=form.password %}',
            {'form': form},
        )
        self.assertIn('<button type="button"', rendered)
        self.assertIn('aria-label="Afficher le mot de passe"', rendered)
        self.assertIn('aria-pressed="false"', rendered)
        self.assertIn('toggle-password', rendered)
        self.assertIn('for="id_password"', rendered)
        # l'icône de cadenas est décorative
        self.assertIn('aria-hidden="true"', rendered)

    def test_ui_select_aria_label_fallback_without_label(self):
        """4.1.2 : sans label visible, un aria-label explicite est requis"""
        rendered = self.render_template(
            "{% load elixir_toolkit_tags %}{% ui_select name='color' options=\"[('red', 'Rouge')]\" aria_label='Couleur' %}"
        )
        self.assertIn('aria-label="Couleur"', rendered)

        # avec un label visible, aria-labelledby pointe vers ce label : le nom accessible
        # est par construction le texte du label visible (2.5.3 « label in name »), sans
        # aria-label que l'analyse statique Sonar ne sait pas évaluer — et le <select>
        # masqué par Selectize garde un nom accessible ; l'input généré reçoit aussi le
        # nom via aria-labelledby/aria-label posés par le JS du template
        rendered = self.render_template(
            "{% load elixir_toolkit_tags %}{% ui_select name='color' options=\"[('red', 'Rouge')]\" label='Couleur' %}"
        )
        self.assertIn('for="id_color"', rendered)
        self.assertIn('aria-labelledby="id_color-label"', rendered)
        self.assertNotIn('aria-label="Couleur"', rendered)

        # sans rien, fallback sur le name (comportement historique)
        rendered = self.render_template(
            "{% load elixir_toolkit_tags %}{% ui_select name='color' options=\"[('red', 'Rouge')]\" %}"
        )
        self.assertIn('aria-label="color"', rendered)

    def test_focus_css_based_on_primary(self):
        """2.4.7 : le focus est branché sur la couleur primary du thème"""
        rendered = self.render_template("{% load elixir_toolkit_tags %}{% toolkit_assets %}")
        self.assertIn('elixir_toolkit/css/focus.css', rendered)

        import pathlib
        css = pathlib.Path('elixir_toolkit/static/elixir_toolkit/css/focus.css').read_text()
        self.assertIn('--bulma-focus-h: var(--bulma-primary-h)', css)
        self.assertIn('--bulma-input-focus-h: var(--bulma-primary-h)', css)
        self.assertIn('outline: 2px solid var(--bulma-primary)', css)

    def test_no_django_comment_leaks_in_rendered_html(self):
        """Un commentaire {# ... #} multi-lignes n'est PAS supprimé par Django
        (il faut une seule ligne ou {% comment %}) : aucun ne doit fuir dans le rendu."""
        templates = [
            "{% load elixir_toolkit_tags %}{% ui_select name='c' options=\"[('a','A')]\" label='C' %}",
            "{% load elixir_toolkit_tags %}{% ui_button text='B' icon='fas fa-x' %}",
            "{% load elixir_toolkit_tags %}{% ui_filter_bar filters=f %}",
            "{% load elixir_toolkit_tags %}{% ui_form_confirm_submit form_id='f' %}",
            "{% load elixir_toolkit_tags %}{% ui_list items=i title_field='n' %}",
            "{% load elixir_toolkit_tags %}{% ui_stepper steps=s current=1 %}",
            "{% load elixir_toolkit_tags %}{% ui_message content='m' %}",
            "{% load elixir_toolkit_tags %}{% ui_th %}T{% end_ui_th %}",
            "{% load elixir_toolkit_tags %}{% ui_field label='L' value='V' %}",
            "{% load elixir_toolkit_tags %}{% ui_tag text='T' %}",
            "{% load elixir_toolkit_tags %}{% ui_chevron direction='down' %}",
            "{% load elixir_toolkit_tags %}{% ui_table %}<thead><tr>{% ui_th %}H{% end_ui_th %}</tr></thead>{% end_ui_table %}",
        ]
        ctx = {'f': [('a', 'A')], 'i': [{'n': 'x'}], 's': ['a', 'b']}
        for t in templates:
            rendered = self.render_template(t, ctx)
            self.assertNotIn('{#', rendered, msg=t)
            self.assertNotIn('#}', rendered, msg=t)

    def test_ckeditor_media_embed_not_bulma_media_object(self):
        """La vidéo MediaEmbed (<figure class="media">) échappe au flex du composant
        Bulma `.media`, qui la réduit à une largeur nulle."""
        rendered = self.render_template("{% load elixir_toolkit_tags %}{% toolkit_assets %}")
        self.assertIn('elixir_toolkit/css/ckeditor.css', rendered)

        import pathlib
        css = pathlib.Path('elixir_toolkit/static/elixir_toolkit/css/ckeditor.css').read_text(encoding='utf-8')
        self.assertRegex(css, r'figure\.media \{\s*display: block;\s*\}')

    def test_ckeditor_images_keep_editor_size_and_alignment(self):
        """Dans un conteneur `.ck-content`, l'image garde sa taille (pas le `width: 100%`
        de Bulma) et l'alignement choisi dans l'éditeur."""
        import pathlib
        css = pathlib.Path('elixir_toolkit/static/elixir_toolkit/css/ckeditor.css').read_text(encoding='utf-8')
        self.assertRegex(css, r'\.ck-content figure\.image img \{\s*width: unset;\s*max-width: 100%;')
        self.assertRegex(css, r'\.ck-content figure\.image\.image-style-align-left \{\s*float: left;')
        self.assertRegex(css, r'\.ck-content figure\.image\.image-style-align-right \{\s*float: right;')
        self.assertRegex(css, r'\.ck-content::after \{\s*content: "";\s*display: block;\s*clear: both;')

    def test_message_links_underlined_except_buttons(self):
        """1.4.1 : les liens d'un message sont soulignés, pas les boutons ni les tags."""
        import pathlib
        css = pathlib.Path('elixir_toolkit/static/elixir_toolkit/css/message.css').read_text(encoding='utf-8')
        self.assertRegex(css, r'\.message \.message-body a:not\(\.button\):not\(\.tag\) \{\s*text-decoration: underline;')

    def test_text_button_not_underlined(self):
        """Les boutons texte (.button.is-text) ne sont pas soulignés, contrairement au défaut Bulma."""
        import pathlib
        css = pathlib.Path('elixir_toolkit/static/elixir_toolkit/css/button.css').read_text(encoding='utf-8')
        self.assertRegex(css, r'\.button\.is-text,\s*\.content \.button\.is-text \{\s*text-decoration: none;')

    def test_selectize_dropdown_hover_uses_primary(self):
        """Le survol du menu déroulant Selectize est basé sur var(--bulma-primary),
        pas sur le bleu link/secondary par défaut."""
        import pathlib
        css = pathlib.Path('elixir_toolkit/static/elixir_toolkit/css/selectize.css').read_text()
        self.assertIn('var(--toolkit-select-active-bg, var(--bulma-primary))', css)
        self.assertNotIn('var(--secondary-color, #485fc7)', css)


class LinkRewritingTest(TestCase):
    """Réécriture des liens HTML (voir `make_links_relative` et `replace_link_prefix`)."""

    def test_make_links_relative(self):
        cases = [
            ('<a href="http://exemple.fr/oc/page/">x</a>', '<a href="/oc/page/">x</a>'),
            ('<a href="https://exemple.fr:8000/oc/?a=1#b">x</a>', '<a href="/oc/?a=1#b">x</a>'),
            ('<img src="https://exemple.fr/media/logo.png">', '<img src="/media/logo.png">'),
            ('<a href="https://autre.fr/oc/">x</a>', '<a href="https://autre.fr/oc/">x</a>'),
            ('<a href="/oc/page/">x</a>', '<a href="/oc/page/">x</a>'),
            ("<a href='https://exemple.fr/oc/'>x</a>", "<a href='/oc/'>x</a>"),
        ]
        for content, expected in cases:
            with self.subTest(content=content):
                self.assertEqual(make_links_relative(content, "exemple.fr:8000"), expected)

    def test_replace_link_prefix(self):
        cases = [
            ('<a href="/oc/page/">x</a>', '<a href="/cible/page/">x</a>'),
            ('<a href="oc/page/">x</a>', '<a href="cible/page/">x</a>'),
            ('<a href="/oc?x=1">x</a>', '<a href="/cible?x=1">x</a>'),
            ('<a href="/oc">x</a>', '<a href="/cible">x</a>'),
            ('<a href="/ocean/">x</a>', '<a href="/ocean/">x</a>'),
            ('<a href="https://site.fr/oc/">x</a>', '<a href="https://site.fr/oc/">x</a>'),
            ('<a href="//cdn.fr/oc/">x</a>', '<a href="//cdn.fr/oc/">x</a>'),
        ]
        for content, expected in cases:
            with self.subTest(content=content):
                self.assertEqual(replace_link_prefix(content, "oc", "cible"), expected)


class SanitizeHtmlTest(SimpleTestCase):

    def test_dangerous_content_removed(self):
        payloads = (
            "<script>alert(1)</script>",
            '<img src="x" onerror="alert(1)">',
            '<a href="javascript:alert(1)">x</a>',
            '<a href="JaVaScRiPt&#58;alert(1)">x</a>',
            '<a href="data:text/html,<script>alert(1)</script>">x</a>',
            '<iframe src="javascript:alert(1)"></iframe>',
            '<iframe srcdoc="<script>alert(1)</script>"></iframe>',
            '<iframe src="data:text/html;base64,PHNjcmlwdD4="></iframe>',
            '<img src="data:image/svg+xml;base64,PHN2Zz4=">',
            '<svg onload="alert(1)"></svg>',
            '<object data="x.swf"></object>',
            '<form action="https://evil.test"><input type="password"></form>',
            '<meta http-equiv="refresh" content="0;url=https://evil.test">',
            '<base href="https://evil.test/">',
            "<style>body { display: none }</style>",
            # htmx exécute du code à partir de ces attributs, sans balise script
            '<div hx-get="/x" hx-trigger="load">x</div>',
            '<div data-hx-on:click="alert(1)">x</div>',
            '<div style="background-image: url(javascript:alert(1))">x</div>',
        )
        forbidden = (
            "<script", "onerror", "onload", "javascript", "srcdoc", "data:", "<svg", "<object", "<form",
            "<input", "<meta", "<base", "<style", "hx-", "url(",
        )
        for payload in payloads:
            with self.subTest(payload=payload):
                cleaned = sanitize_html(payload).lower()
                for marker in forbidden:
                    self.assertNotIn(marker, cleaned)

    def test_editor_formatting_preserved(self):
        """Ce que produit CKEditor (et le bloc HTML brut) ressort à l'identique."""
        contents = (
            '<h1 class="title">Titre</h1><h2 class="subtitle">Sous-titre</h2>',
            '<div class="button is-primary">Bouton</div>',
            "<p><strong>gras</strong> <i>italique</i></p><ul><li>a</li></ul><ol><li>b</li></ol><blockquote><p>c</p></blockquote>",
            '<a href="https://example.com" target="_blank" rel="noopener noreferrer">lien</a>',
            '<a href="mailto:a@example.com">mail</a><a href="tel:+33100000000">tel</a><a href="/media/doc.pdf">pdf</a>',
            '<figure class="table"><table><tbody><tr><td colspan="2" rowspan="1">x</td></tr></tbody></table></figure>',
            '<figure class="image image-style-align-left"><img src="/media/a.png" alt="A" width="100" height="50"></figure>',
            '<img src="data:image/png;base64,iVBORw0KGgo=" alt="">',
            '<video src="/media/v.mp4" controls=""></video>',
            '<details><summary>Voir</summary><p id="ancre" aria-label="x">texte</p></details>',
        )
        for content in contents:
            with self.subTest(content=content):
                self.assertEqual(sanitize_html(content), content)

    def test_styles_and_media_embed_preserved(self):
        cleaned = sanitize_html(
            '<p style="text-align:center;"><span style="color:hsl(0, 75%, 60%);">x</span></p>'
            '<figure class="media"><div data-oembed-url="https://youtu.be/x">'
            '<div style="position: relative; padding-bottom: 56.25%; height: 0;">'
            '<iframe src="https://www.youtube.com/embed/x" style="position: absolute; top: 0; left: 0;" '
            'frameborder="0" allow="autoplay; encrypted-media" allowfullscreen></iframe></div></div></figure>'
        )
        for expected in (
            "text-align:center", "color:hsl(0, 75%, 60%)", "data-oembed-url", "padding-bottom:56.25%",
            'src="https://www.youtube.com/embed/x"', "position:absolute", "allowfullscreen", 'allow="autoplay; encrypted-media"',
        ):
            self.assertIn(expected, cleaned)

    def test_empty_values_untouched(self):
        self.assertIsNone(sanitize_html(None))
        self.assertEqual(sanitize_html(""), "")


    def test_extra_attributes_from_settings(self):
        content = '<div data-categorie="a" data-autre="b">x</div>'
        self.assertEqual(sanitize_html(content), "<div>x</div>")
        with self.settings(ELIXIR_SANITIZER_EXTRA_ATTRIBUTES={"div": {"data-categorie"}}):
            self.assertEqual(sanitize_html(content), '<div data-categorie="a">x</div>')


class SanitizedCKEditor5FieldTestCase(SimpleTestCase):

    def test_clean_sanitizes_value(self):
        field = SanitizedCKEditor5Field(blank=True)
        self.assertEqual(field.clean("<p>a</p><script>alert(1)</script>", None), "<p>a</p>")

    def test_safe_html_filter(self):
        template = Template("{% load ckeditor_tags %}{{ content|safe_html }}")
        self.assertEqual(template.render(Context({"content": '<p onclick="x()">a</p>'})), "<p>a</p>")
        self.assertEqual(template.render(Context({"content": None})), "")
