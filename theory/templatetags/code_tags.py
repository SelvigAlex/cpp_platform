from django import template
from django.utils.safestring import mark_safe
import re

register = template.Library()

@register.filter
def highlight_code(value):
    """
    Заменяет блоки кода в формате ```cpp ... ``` на блоки с подсветкой синтаксиса
    """
    if not value:
        return value
    
    def replace_code(match):
        code_content = match.group(1).strip()
        # Экранируем HTML символы
        code_content = code_content.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        return f'<div class="code-block mt-3 mb-3"><div class="code-header"><span><i class="fas fa-code me-2"></i>C++</span><button class="copy-btn" onclick="copyCode(this)"><i class="fas fa-copy me-1"></i>Копировать</button></div><pre><code class="language-cpp">{code_content}</code></pre></div>'
    
    # Заменяем блоки кода
    value = re.sub(r'```cpp\s*(.*?)\s*```', replace_code, value, flags=re.DOTALL)
    
    return mark_safe(value)