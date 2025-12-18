from django import template
from django.contrib.staticfiles import finders

register = template.Library()


@register.simple_tag
def static_exists(path):
    """Return True if the given static file exists in any staticfiles dir.

    Usage in template:
      {% load static_helpers %}
      {% if static_exists 'vendor/codemirror/codemirror.js' %}
          <!-- include files -->
      {% endif %}
    """
    return bool(finders.find(path))
