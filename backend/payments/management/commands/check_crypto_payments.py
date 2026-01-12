
from django.core.management.base import BaseCommand
from payments.models import Transaction
from payments.crypto_pay_service import CryptoPayService
from django.utils import timezone


class Command(BaseCommand):
    help = 'Проверить статус pending платежей в Crypto Pay'

    def handle(self, *args, **options):
        
        pending_transactions = Transaction.objects.filter(
            status='pending',
            payment_method__provider='CRYPTO_PAY'
        ).exclude(crypto_invoice_id='')

        if not pending_transactions.exists():
            self.stdout.write(self.style.SUCCESS('✅ Нет pending транзакций для проверки'))
            return

        self.stdout.write(f'📋 Найдено {pending_transactions.count()} pending транзакций')

        crypto_service = CryptoPayService()

        for transaction in pending_transactions:
            self.stdout.write(f'\n🔍 Проверяем транзакцию {transaction.id}...')
            self.stdout.write(f'   Invoice ID: {transaction.crypto_invoice_id}')
            self.stdout.write(f'   Курс: {transaction.course.title}')
            self.stdout.write(f'   Пользователь: {transaction.user.email}')

            try:
                
                invoices = crypto_service.get_invoices(
                    invoice_ids=[transaction.crypto_invoice_id]
                )

                if not invoices:
                    self.stdout.write(self.style.WARNING('   ⚠️ Инвойс не найден в Crypto Pay'))
                    continue

                invoice = invoices[0]
                invoice_status = invoice.get('status')

                self.stdout.write(f'   Статус в Crypto Pay: {invoice_status}')

                if invoice_status == 'paid':
                    self.stdout.write(self.style.SUCCESS('   ✅ Инвойс оплачен! Обновляем транзакцию...'))

                    
                    transaction.status = 'success'
                    transaction.paid_asset = invoice.get('asset')
                    transaction.paid_amount = invoice.get('paid_amount')
                    transaction.completed_at = timezone.now()
                    transaction.save()

                    
                    from api.models import UserCourse
                    from notifications.models import Notification

                    user_course, created = UserCourse.objects.get_or_create(
                        user=transaction.user,
                        course=transaction.course,
                        defaults={'lesson_numbers': ''}
                    )

                    if created:
                        self.stdout.write(self.style.SUCCESS(f'   ✅ Доступ к курсу выдан'))

                        
                        try:
                            Notification.objects.create(
                                user=transaction.user,
                                type='success',
                                title='🎉 Курс успешно приобретен!',
                                message=f'Вы успешно приобрели курс "{transaction.course.title}". Приятного обучения!',
                                link=f'/courses/{transaction.course.id}'
                            )
                            self.stdout.write(self.style.SUCCESS(f'   ✅ Уведомление создано'))
                        except Exception as e:
                            self.stdout.write(self.style.WARNING(f'   ⚠️ Не удалось создать уведомление: {e}'))
                    else:
                        self.stdout.write(self.style.WARNING('   ℹ️ Пользователь уже имеет доступ'))

                elif invoice_status == 'active':
                    self.stdout.write(self.style.WARNING('   ⏳ Инвойс ещё не оплачен'))

                elif invoice_status == 'expired':
                    self.stdout.write(self.style.ERROR('   ❌ Инвойс истёк'))
                    transaction.status = 'failed'
                    transaction.error_message = 'Invoice expired'
                    transaction.save()

            except Exception as e:
                self.stdout.write(self.style.ERROR(f'   ❌ Ошибка: {str(e)}'))

        self.stdout.write(self.style.SUCCESS('\n✅ Проверка завершена'))
