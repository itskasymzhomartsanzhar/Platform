import requests
import hashlib
import hmac
import logging
from django.conf import settings
from django.utils import timezone
from .models import Transaction, TransactionLog
from api.models import UserCourse

logger = logging.getLogger(__name__)


class LavaPaymentService:

    BASE_URL = "https://gate.lava.top/api/v2"

    def __init__(self):
        self.api_key = getattr(settings, 'LAVA_API_KEY', '')
        self.shop_id = getattr(settings, 'LAVA_SHOP_ID', '')
        self.webhook_secret = getattr(settings, 'LAVA_WEBHOOK_SECRET', '')

    def _get_headers(self):
        return {
            'X-Api-Key': self.api_key,
            'Content-Type': 'application/json'
        }

    def create_invoice(self, transaction, buyer_language='ru'):
        print(f"\n[Lava] 🔄 Создание инвойса для транзакции {transaction.id}")
        print(f"[Lava] Пользователь: {transaction.user.email}")
        print(f"[Lava] Курс: {transaction.course.title}")
        print(f"[Lava] Сумма: {transaction.amount} {transaction.currency}")

        try:
            
            offer_id = str(transaction.offer_id) if transaction.offer_id else self._get_offer_id(transaction)
            print(f"[Lava] Offer ID: {offer_id}")

            
            payload = {
                'email': transaction.user.email,
                'offerId': offer_id,
                'currency': transaction.currency,
                'periodicity': transaction.periodicity,
                'buyerLanguage': buyer_language
            }

            
            if transaction.payment_method:
                payment_provider = transaction.payment_method.provider

                
                
                
                valid_lava_providers = {
                    'BANK131': 'BANK131',
                    'SMART_GLOCAL': 'SMART_GLOCAL',
                    'PAY2ME': 'PAY2ME',
                    'UNLIMINT': 'UNLIMINT',
                    'PAYPAL': 'PAYPAL',
                    'STRIPE': 'STRIPE',
                }

                
                
                if payment_provider == 'LAVA':
                    print(f"[Lava] Способ оплаты: не указан (выбор на форме Lava)")
                elif payment_provider in valid_lava_providers:
                    
                    if payment_provider == 'PAY2ME' and transaction.payment_method.pay2me_type:
                        
                        payload['paymentMethod'] = f"PAY2ME_{transaction.payment_method.pay2me_type}"
                        print(f"[Lava] Способ оплаты: {payload['paymentMethod']}")
                    else:
                        
                        payload['paymentMethod'] = valid_lava_providers[payment_provider]
                        print(f"[Lava] Способ оплаты: {payload['paymentMethod']}")
                else:
                    print(f"[Lava] ⚠️ Провайдер {payment_provider} не поддерживается Lava, способ оплаты не указан")

            print(f"[Lava] Отправка запроса к API...")
            print(f"[Lava] Payload: {payload}")

            
            self._log_transaction(
                transaction,
                'create_invoice_request',
                details={'payload': payload}
            )

            
            response = requests.post(
                f"{self.BASE_URL}/invoice",
                json=payload,
                headers=self._get_headers(),
                timeout=30
            )

            print(f"[Lava] Status code: {response.status_code}")

            try:
                response_data = response.json()
                print(f"[Lava] Response: {response_data}")
            except:
                print(f"[Lava] ❌ Не удалось распарсить ответ как JSON")
                print(f"[Lava] Response text: {response.text}")
                response_data = {'error': 'Invalid JSON response'}

            
            self._log_transaction(
                transaction,
                'create_invoice_response',
                details={
                    'status_code': response.status_code,
                    'response': response_data
                }
            )

            if response.status_code == 200 or response.status_code == 201:
                
                transaction.contract_id = response_data.get('contractId')
                transaction.payment_url = response_data.get('paymentUrl')
                transaction.status = 'processing'
                transaction.save()

                print(f"[Lava] ✅ Инвойс создан успешно")
                print(f"[Lava] Contract ID: {transaction.contract_id}")
                print(f"[Lava] Payment URL: {transaction.payment_url}")
                logger.info(f"Invoice created for transaction {transaction.id}")
                return response_data
            else:
                
                error_message = response_data.get('message', response_data.get('error', 'Unknown error'))
                transaction.status = 'failed'
                transaction.error_message = f"Lava API Error: {error_message}"
                transaction.save()

                print(f"[Lava] ❌ Ошибка создания инвойса: {error_message}")
                logger.error(f"Failed to create invoice: {error_message}")
                return None

        except requests.RequestException as e:
            print(f"[Lava] ❌ Сетевая ошибка: {str(e)}")
            logger.error(f"Request error creating invoice: {str(e)}")
            transaction.status = 'failed'
            transaction.error_message = f"Network error: {str(e)}"
            transaction.save()
            return None
        except Exception as e:
            print(f"[Lava] ❌ Неожиданная ошибка: {str(e)}")
            import traceback
            traceback.print_exc()
            logger.error(f"Unexpected error creating invoice: {str(e)}")
            transaction.status = 'failed'
            transaction.error_message = f"System error: {str(e)}"
            transaction.save()
            return None

    def _get_offer_id(self, transaction):
        offer_id = getattr(settings, 'LAVA_DEFAULT_OFFER_ID', None)

        
        if not offer_id or offer_id == 'your-default-offer-id':
            error_msg = (
                "❌ LAVA_DEFAULT_OFFER_ID не настроен! \n"
                "Пожалуйста:\n"
                "1. Зарегистрируйтесь на https://lava.top\n"
                "2. Создайте магазин (Shop)\n"
                "3. Создайте оффер (Offer) для вашего курса\n"
                "4. Скопируйте UUID оффера\n"
                "5. Добавьте в settings.py:\n"
                "   LAVA_DEFAULT_OFFER_ID = 'ваш-uuid-оффера'\n\n"
                "Подробная инструкция: LAVA_PAY_SETUP.md"
            )
            print(f"\n[Lava] {error_msg}\n")
            raise ValueError(error_msg)

        return offer_id

    def verify_webhook_signature(self, payload, signature):
        try:
            expected_signature = hmac.new(
                self.webhook_secret.encode(),
                payload.encode(),
                hashlib.sha256
            ).hexdigest()

            return hmac.compare_digest(expected_signature, signature)
        except Exception as e:
            logger.error(f"Error verifying webhook signature: {str(e)}")
            return False

    def _log_transaction(self, transaction, action, old_status=None, new_status=None, details=None):
        try:
            TransactionLog.objects.create(
                transaction=transaction,
                action=action,
                old_status=old_status or transaction.status,
                new_status=new_status or transaction.status,
                details=details
            )
        except Exception as e:
            logger.error(f"Error logging transaction: {str(e)}")


class PaymentWebhookHandler:

    def handle_webhook(self, event_type, data):
        print(f"\n[Lava Webhook Handler] 🔄 Обработка события: {event_type}")

        try:
            contract_id = data.get('contractId')
            print(f"[Lava Webhook Handler] Contract ID: {contract_id}")

            if not contract_id:
                logger.error("No contractId in webhook data")
                print("[Lava Webhook Handler] ❌ Отсутствует contractId")
                return False

            
            try:
                transaction = Transaction.objects.get(contract_id=contract_id)
                print(f"[Lava Webhook Handler] ✅ Транзакция найдена: {transaction.id}")
                print(f"[Lava Webhook Handler] Текущий статус: {transaction.status}")
            except Transaction.DoesNotExist:
                logger.error(f"Transaction not found for contract_id: {contract_id}")
                print(f"[Lava Webhook Handler] ❌ Транзакция не найдена")
                return False

            
            transaction.event_type = event_type
            transaction.webhook_data = data

            
            client_utm = data.get('clientUtm', {})
            transaction.utm_source = client_utm.get('utm_source', '')
            transaction.utm_medium = client_utm.get('utm_medium', '')
            transaction.utm_campaign = client_utm.get('utm_campaign', '')
            transaction.utm_term = client_utm.get('utm_term', '')
            transaction.utm_content = client_utm.get('utm_content', '')

            old_status = transaction.status

            
            if event_type == 'payment.success':
                print("[Lava Webhook Handler] 💰 Обработка успешного платежа...")
                return self._handle_payment_success(transaction, data)
            elif event_type == 'payment.failed':
                print("[Lava Webhook Handler] ❌ Обработка неудачного платежа...")
                return self._handle_payment_failed(transaction, data)
            elif event_type == 'subscription.recurring.payment.success':
                print("[Lava Webhook Handler] 🔄 Обработка регулярного платежа...")
                return self._handle_recurring_success(transaction, data)
            elif event_type == 'subscription.recurring.payment.failed':
                print("[Lava Webhook Handler] ❌ Обработка неудачного регулярного платежа...")
                return self._handle_recurring_failed(transaction, data)
            elif event_type == 'subscription.cancelled':
                print("[Lava Webhook Handler] 🚫 Обработка отмены подписки...")
                return self._handle_subscription_cancelled(transaction, data)
            else:
                logger.warning(f"Unknown event type: {event_type}")
                print(f"[Lava Webhook Handler] ⚠️ Неизвестный тип события: {event_type}")
                return False

        except Exception as e:
            logger.error(f"Error handling webhook: {str(e)}")
            print(f"[Lava Webhook Handler] ❌ Ошибка: {str(e)}")
            import traceback
            traceback.print_exc()
            return False

    def _handle_payment_success(self, transaction, data):
        try:
            old_status = transaction.status

            transaction.status = 'success'
            transaction.completed_at = timezone.now()
            transaction.save()

            
            LavaPaymentService()._log_transaction(
                transaction,
                'payment_success',
                old_status=old_status,
                new_status='success',
                details=data
            )

            
            self._grant_course_access(transaction)

            logger.info(f"Payment successful for transaction {transaction.id}")
            return True

        except Exception as e:
            logger.error(f"Error handling payment success: {str(e)}")
            return False

    def _handle_payment_failed(self, transaction, data):
        try:
            old_status = transaction.status

            transaction.status = 'failed'
            transaction.error_message = data.get('failureReason', 'Payment failed')
            transaction.save()

            
            LavaPaymentService()._log_transaction(
                transaction,
                'payment_failed',
                old_status=old_status,
                new_status='failed',
                details=data
            )

            logger.info(f"Payment failed for transaction {transaction.id}")
            return True

        except Exception as e:
            logger.error(f"Error handling payment failure: {str(e)}")
            return False

    def _handle_recurring_success(self, transaction, data):
        
        logger.info(f"Recurring payment successful for transaction {transaction.id}")
        return True

    def _handle_recurring_failed(self, transaction, data):
        
        logger.info(f"Recurring payment failed for transaction {transaction.id}")
        return True

    def _handle_subscription_cancelled(self, transaction, data):
        
        logger.info(f"Subscription cancelled for transaction {transaction.id}")
        return True

    def _grant_course_access(self, transaction):
        try:
            from notifications.models import Notification

            
            user_course, created = UserCourse.objects.get_or_create(
                user=transaction.user,
                course=transaction.course,
                defaults={
                    'lessons_completed': 0,
                    'lesson_numbers': '',
                    'progress': 0
                }
            )

            if created:
                logger.info(
                    f"✅ Course access granted: user {transaction.user.email}, "
                    f"course {transaction.course.title}"
                )

                
                try:
                    Notification.objects.create(
                        user=transaction.user,
                        type='success',
                        title='🎉 Курс успешно приобретен!',
                        message=f'Вы успешно приобрели курс "{transaction.course.title}". Приятного обучения!',
                        link=f'/courses/{transaction.course.id}'
                    )
                    logger.info(f"📧 Notification sent to user {transaction.user.email}")
                except Exception as notif_error:
                    logger.warning(f"⚠️ Failed to create notification: {notif_error}")
                    

            else:
                logger.info(
                    f"ℹ️ User already has access to course: {transaction.user.email}, "
                    f"{transaction.course.title}"
                )

            return True

        except Exception as e:
            logger.error(f"❌ Error granting course access: {str(e)}")
            return False
