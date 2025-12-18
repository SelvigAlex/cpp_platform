from django.core.management.base import BaseCommand
from theory.models import Module, TheoryMaterial

class Command(BaseCommand):
    help = 'Заполняет базу данных начальными данными'

    def handle(self, *args, **options):
        # Создаем модуль
        module, created = Module.objects.get_or_create(
            title="Введение в C++",
            description="Основы программирования на C++",
            order_number=1
        )

        # Создаем теоретические материалы
        materials = [
            {
                'title': 'Что такое C++?',
                'content': 'C++ — это компилируемый язык программирования...',
                'order_number': 1
            },
            {
                'title': 'Первая программа',
                'content': 'Программа "Hello World":\n\ncpp\n#include <iostream>\n\nint main() {\n    std::cout << "Hello World!" << std::endl;\n    return 0;\n}\n',
                'order_number': 2
            },
        ]

        for material_data in materials:
            TheoryMaterial.objects.get_or_create(
                module=module,
                **material_data
            )

        self.stdout.write(
            self.style.SUCCESS('База данных успешно заполнена начальными данными')
        )