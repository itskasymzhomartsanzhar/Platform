
from django.core.management.base import BaseCommand
from django.conf import settings
from payments.services import LavaPaymentService
import requests


class Command(BaseCommand):
    help = 'Тестирование подключения к Lava API'

    def handle(self, *args, **options):
        self.stdout.write('='*80)
        self.stdout.write(self.style.HTTP_INFO('🔍 ТЕСТИРОВАНИЕ LAVA API'))
        self.stdout.write('='*80)

        
        self.stdout.write('\n📋 Проверка конфигурации...')

        lava_api_key = getattr(settings, 'LAVA_API_KEY', '')
        lava_shop_id = getattr(settings, 'LAVA_SHOP_ID', '')
        lava_webhook_secret = getattr(settings, 'LAVA_WEBHOOK_SECRET', '')
        lava_default_offer_id = getattr(settings, 'LAVA_DEFAULT_OFFER_ID', '')

        if not lava_api_key:
            self.stdout.write(self.style.ERROR('❌ LAVA_API_KEY не настроен'))
        else:
            self.stdout.write(self.style.SUCCESS(f'✅ LAVA_API_KEY: {lava_api_key[:10]}...'))

        if not lava_shop_id:
            self.stdout.write(self.style.WARNING('⚠️  LAVA_SHOP_ID не настроен'))
        else:
            self.stdout.write(self.style.SUCCESS(f'✅ LAVA_SHOP_ID: {lava_shop_id}'))

        if not lava_webhook_secret:
            self.stdout.write(self.style.WARNING('⚠️  LAVA_WEBHOOK_SECRET не настроен'))
        else:
            self.stdout.write(self.style.SUCCESS(f'✅ LAVA_WEBHOOK_SECRET: {lava_webhook_secret[:10]}...'))

        if not lava_default_offer_id:
            self.stdout.write(self.style.WARNING('⚠️  LAVA_DEFAULT_OFFER_ID не настроен'))
        else:
            self.stdout.write(self.style.SUCCESS(f'✅ LAVA_DEFAULT_OFFER_ID: {lava_default_offer_id}'))

        if not lava_api_key:
            self.stdout.write(self.style.ERROR('\n❌ Невозможно продолжить без API ключа'))
            return

        
        self.stdout.write('\n🌐 Тестирование подключения к API...')

        try:
            lava_service = LavaPaymentService()

            
            self.stdout.write('\n📡 Тест 1: Проверка доступности API')
            try:
                response = requests.get(
                    f"{lava_service.BASE_URL}/ping",
                    headers=lava_service._get_headers(),
                    timeout=10
                )
                self.stdout.write(f'   Status code: {response.status_code}')
                if response.status_code == 200:
                    self.stdout.write(self.style.SUCCESS('   ✅ API доступен'))
                else:
                    self.stdout.write(self.style.WARNING(f'   ⚠️  Неожиданный код ответа: {response.status_code}'))
            except requests.RequestException as e:
                self.stdout.write(self.style.ERROR(f'   ❌ Ошибка подключения: {str(e)}'))

            
            self.stdout.write('\n🏪 Тест 2: Проверка магазина')
            try:
                response = requests.get(
                    f"{lava_service.BASE_URL}/shop",
                    headers=lava_service._get_headers(),
                    timeout=10
                )
                self.stdout.write(f'   Status code: {response.status_code}')
                if response.status_code == 200:
                    shop_data = response.json()
                    self.stdout.write(self.style.SUCCESS('   ✅ Магазин найден'))
                    self.stdout.write(f'   Данные: {shop_data}')
                else:
                    self.stdout.write(self.style.WARNING(f'   ⚠️  Код ответа: {response.status_code}'))
                    self.stdout.write(f'   Ответ: {response.text}')
            except requests.RequestException as e:
                self.stdout.write(self.style.ERROR(f'   ❌ Ошибка: {str(e)}'))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'   ❌ Ошибка парсинга: {str(e)}'))

            
            if lava_default_offer_id:
                self.stdout.write('\n🎁 Тест 3: Проверка оффера')
                try:
                    response = requests.get(
                        f"{lava_service.BASE_URL}/offer/{lava_default_offer_id}",
                        headers=lava_service._get_headers(),
                        timeout=10
                    )
                    self.stdout.write(f'   Status code: {response.status_code}')
                    if response.status_code == 200:
                        offer_data = response.json()
                        self.stdout.write(self.style.SUCCESS('   ✅ Оффер найден'))
                        self.stdout.write(f'   Данные: {offer_data}')
                    else:
                        self.stdout.write(self.style.WARNING(f'   ⚠️  Оффер не найден'))
                        self.stdout.write(f'   Ответ: {response.text}')
                except requests.RequestException as e:
                    self.stdout.write(self.style.ERROR(f'   ❌ Ошибка: {str(e)}'))

            
            self.stdout.write('\n💳 Тест 4: Проверка способов оплаты')
            try:
                response = requests.get(
                    f"{lava_service.BASE_URL}/payment-methods",
                    headers=lava_service._get_headers(),
                    timeout=10
                )
                self.stdout.write(f'   Status code: {response.status_code}')
                if response.status_code == 200:
                    methods = response.json()
                    self.stdout.write(self.style.SUCCESS(f'   ✅ Найдено способов оплаты: {len(methods) if isinstance(methods, list) else "?"} '))
                    if isinstance(methods, list) and methods:
                        self.stdout.write('   Доступные методы:')
                        for method in methods[:5]:  
                            self.stdout.write(f'   - {method}')
                else:
                    self.stdout.write(self.style.WARNING(f'   ⚠️  Код ответа: {response.status_code}'))
            except requests.RequestException as e:
                self.stdout.write(self.style.ERROR(f'   ❌ Ошибка: {str(e)}'))

            self.stdout.write('\n' + '='*80)
            self.stdout.write(self.style.SUCCESS('✅ Тестирование завершено'))
            self.stdout.write('='*80)

        except Exception as e:
            self.stdout.write(self.style.ERROR(f'\n❌ Критическая ошибка: {str(e)}'))
            import traceback
            self.stdout.write(traceback.format_exc())
