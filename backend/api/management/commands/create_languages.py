from django.core.management.base import BaseCommand
from api.models import Language

class Command(BaseCommand):
    help = 'Создает базовые языки в системе'

    def handle(self, *args, **options):
        languages_data = [{'language': 'Русский', 'language_code': 'RU', 'language_ru_version': 'Русский'}, {'language': 'English', 'language_code': 'EN', 'language_ru_version': 'Английский'}, {'language': 'Español', 'language_code': 'ES', 'language_ru_version': 'Испанский'}, {'language': 'Français', 'language_code': 'FR', 'language_ru_version': 'Французский'}, {'language': 'Deutsch', 'language_code': 'DE', 'language_ru_version': 'Немецкий'}, {'language': '中文', 'language_code': 'ZH', 'language_ru_version': 'Китайский'}, {'language': '日本語', 'language_code': 'JA', 'language_ru_version': 'Японский'}, {'language': 'Português', 'language_code': 'PT', 'language_ru_version': 'Португальский'}, {'language': 'Italiano', 'language_code': 'IT', 'language_ru_version': 'Итальянский'}, {'language': 'العربية', 'language_code': 'AR', 'language_ru_version': 'Арабский'}]
        created_count = 0
        existing_count = 0
        for lang_data in languages_data:
            language, created = Language.objects.get_or_create(language_code=lang_data['language_code'], defaults={'language': lang_data['language'], 'language_ru_version': lang_data['language_ru_version']})
            if created:
                created_count += 1
                self.stdout.write(self.style.SUCCESS(f'✓ Создан язык: {language.language_ru_version} ({language.language_code})'))
            else:
                existing_count += 1
                self.stdout.write(self.style.WARNING(f'- Язык уже существует: {language.language_ru_version} ({language.language_code})'))
        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS(f'Итого:'))
        self.stdout.write(self.style.SUCCESS(f'  Создано: {created_count}'))
        self.stdout.write(self.style.WARNING(f'  Уже существовало: {existing_count}'))
        self.stdout.write(self.style.SUCCESS(f'  Всего языков в системе: {Language.objects.count()}'))
