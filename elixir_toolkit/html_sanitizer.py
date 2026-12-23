"""
Liste blanche du HTML saisi dans l'administration (CKEditor, bloc HTML brut compris).

La sanitisation faite par CKEditor dans le navigateur ne protège pas d'une requête
POST directe : tout est nettoyé ici, à la validation (SanitizedCKEditor5Field) et à
l'affichage (filtre `safe_html`). Une balise, un attribut ou un style absent de ces
listes est supprimé. Un projet ajoute ses propres attributs avec le setting
`ELIXIR_SANITIZER_EXTRA_ATTRIBUTES`, ex. {"div": {"data-categorie"}}.
"""
import re

import nh3
from django.conf import settings

ALLOWED_TAGS = nh3.ALLOWED_TAGS | {
    "address", "audio", "button", "caption", "col", "colgroup", "details", "figcaption", "figure", "iframe",
    "label", "main", "oembed", "picture", "section", "source", "summary", "track", "video",
}

# Aucun attribut hx-* / data-hx-* : htmx exécuterait du code sans balise <script>.
# Les data-* sont donc énumérés un à un.
GLOBAL_ATTRIBUTES = {
    "class", "id", "style", "title", "lang", "dir", "role", "tabindex",
    "aria-label", "aria-labelledby", "aria-describedby", "aria-hidden",
}
TAG_ATTRIBUTES = {
    "a": {"href", "target", "rel", "download", "hreflang"},
    "audio": {"src", "controls", "loop", "muted", "preload"},
    "button": {"type"},
    "col": {"span", "width"},
    "colgroup": {"span"},
    "div": {"data-oembed-url"},
    "iframe": {"src", "width", "height", "frameborder", "allow", "allowfullscreen", "loading", "referrerpolicy"},
    "img": {"src", "srcset", "sizes", "alt", "width", "height", "loading"},
    "li": {"value"},
    "oembed": {"url"},
    "ol": {"start", "reversed", "type"},
    "source": {"src", "srcset", "type", "media", "sizes"},
    "table": {"width", "border", "cellpadding", "cellspacing"},
    "td": {"colspan", "rowspan", "headers", "width", "height"},
    "th": {"colspan", "rowspan", "headers", "scope", "width", "height"},
    "track": {"src", "kind", "srclang", "label", "default"},
    "video": {"src", "controls", "width", "height", "poster", "loop", "muted", "preload", "playsinline"},
}
ALLOWED_ATTRIBUTES = {"*": GLOBAL_ATTRIBUTES, **TAG_ATTRIBUTES}

ALLOWED_STYLES = {
    "align-items", "aspect-ratio", "background-color", "border", "border-bottom", "border-collapse",
    "border-color", "border-left", "border-radius", "border-right", "border-style", "border-top",
    "border-width", "bottom", "color", "display", "flex", "flex-direction", "flex-wrap", "float",
    "font-family", "font-size", "font-style", "font-weight", "gap", "height", "justify-content", "left",
    "line-height", "list-style-type", "margin", "margin-bottom", "margin-left", "margin-right", "margin-top",
    "max-height", "max-width", "min-height", "min-width", "object-fit", "overflow", "padding",
    "padding-bottom", "padding-left", "padding-right", "padding-top", "position", "right", "text-align",
    "text-decoration", "top", "vertical-align", "white-space", "width",
}

# "data" n'est conservé que pour les images matricielles collées dans l'éditeur (voir _filter_attribute)
URL_SCHEMES = {"http", "https", "mailto", "tel", "data"}
URL_ATTRIBUTES = {"href", "src", "poster", "cite", "url"}
DATA_IMAGE = re.compile(r"data:image/(png|jpe?g|gif|webp);base64,", re.IGNORECASE)


def _filter_attribute(tag, attribute, value):
    if attribute not in URL_ATTRIBUTES:
        return value
    url = value.strip().lower()
    if tag == "iframe":
        return value if url.startswith(("https://", "//")) else None
    if url.startswith("data:") and not (tag == "img" and DATA_IMAGE.match(value.strip())):
        return None
    return value


def _allowed_attributes():
    attributes = dict(ALLOWED_ATTRIBUTES)
    for tag, names in getattr(settings, "ELIXIR_SANITIZER_EXTRA_ATTRIBUTES", {}).items():
        attributes[tag] = attributes.get(tag, set()) | set(names)
    return attributes


def sanitize_html(value):
    """HTML réduit à la liste blanche ; None et chaîne vide inchangés."""
    if not value:
        return value
    return nh3.clean(
        value,
        tags=ALLOWED_TAGS,
        attributes=_allowed_attributes(),
        attribute_filter=_filter_attribute,
        filter_style_properties=ALLOWED_STYLES,
        url_schemes=URL_SCHEMES,
        link_rel=None,
    )
