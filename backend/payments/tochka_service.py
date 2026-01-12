
import requests
import hashlib
import hmac
from django.conf import settings
from decimal import Decimal


class TochkaPaymentService:

    
    BASE_URL = "https://enter.tochka.com"

    def __init__(self):
        self.client_id = "ea6915419e5a4178afd646b3e8790e72"
        self.client_secret = "9c79f97d92174db5b218058d3515d46e"
        self.merchant_id = "200000000027246"
        self.customer_code = "305198853"  

        
        self._access_token = None
        self._token_expires_at = None

        if not self.client_id or not self.client_secret:
            raise ValueError("TOCHKA_CLIENT_ID and TOCHKA_CLIENT_SECRET not configured")

    def get_access_token(self):
        from datetime import datetime, timedelta

        
        if self._access_token and self._token_expires_at:
            if datetime.now() < self._token_expires_at:
                return self._access_token

        
        data = {
            'grant_type': 'client_credentials',
            'client_id': self.client_id,
            'client_secret': self.client_secret,
            'scope': 'MakeAcquiringOperation ReadAcquiringData ReadCustomerData'
        }

        headers = {
            'Content-Type': 'application/x-www-form-urlencoded'
        }

        try:
            response = requests.post(
                f"{self.BASE_URL}/connect/token",
                headers=headers,
                data=data,
                timeout=30
            )

            if response.status_code == 200:
                result = response.json()
                print(result.get('access_token'))
                self._access_token = result.get('access_token')
                expires_in = result.get('expires_in', 3600)

                
                self._token_expires_at = datetime.now() + timedelta(seconds=expires_in - 300)

                print(f"[Tochka] ✅ Access token получен")
                return self._access_token
            else:
                raise Exception(f"Failed to get access token: {response.status_code} - {response.text}")

        except requests.exceptions.RequestException as e:
            raise Exception(f"Network error getting token: {str(e)}")

    def create_payment(self, transaction, return_url, webhook_url):

        token = self.get_access_token()

        headers = {
            'Authorization': f'Bearer eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiIwYjlkYWY4MmJjMGY3YTBlZTc4MThkMjc4M2Q3YTcyNSIsInN1YiI6ImIxODcwYmRlLTg4MDQtNDk5MC05NzBlLTRmNjMwYTYyNjIwMCIsImN1c3RvbWVyX2NvZGUiOiIzMDUyMDA4OTcifQ.bMRsIgFLFRZUuNxMjcbe9scy3MzsiOHTkYn70wTUbDv-ZwZXoNml6DU9JoBDDR7WDKYtdTdAG2EgLj0RdckQ3C6HfHCjqO6sZKDCBgeNGVfn93EW68yZpztPm0L7a7LBMAowzwL4JzAcaEpWEN4ian4Xn7CYjCiqOVG9XCYYecpTk_xSTjdgQJ3PtQbbJCKD_F3K-VLxz6MxvEjPGJGqaJcvCujvv0XarHWEzV9tQqlmfBo6SLciEfe3-7Nd4rvlN78uPthfHhjUcS8BKspoLgowA8X1zYW4b2TIDn4E3ubRZTGAgvoqtzoFRy-AwaXMP_yomQRmFrtAR8cgfFgfJ9mhvy_pLn7OsNHDOcvOX9s95TxmO9t5l4DurrVwS5W8f7-vmdXFOFfGCSjWo4Q7pFDSi69OsG5ebplx7QUhRFtJ8kGFmiBfoRcam4xeYrULZh8fA7x-ytWRh4GHpMWyk_pwLIG_97VJxW-NpWJrReqtl-kyVvh3e_WlROfQlpZO',
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }

        amount = float(transaction.amount)

        payload = {
            'Data': {
                'amount': amount,
                'customerCode': self.customer_code,
                'purpose': f'Оплата курса: {transaction.course.title}',
                'paymentMode': ["sbp","card"], 
                'redirectUrl': "https://example.com",
                'failRedirectUrl': "https://example.com/fail",
                'ttl': 1440,
            }
        }

        if self.merchant_id:
            payload['Data']['merchantId'] = self.merchant_id

        print(f"[Tochka] Создание платёжной операции для транзакции {transaction.id}")
        print(f"[Tochka] Amount: {amount} RUB")
        print(f"[Tochka] Customer Code: {self.customer_code}")
        print(f"[Tochka] Payload: {payload}")

        try:

            url = f"https://enter.tochka.com/uapi/acquiring/v1.0/payments"

            response = requests.post(
                url,
                headers=headers,
                json=payload,
                timeout=30
            )


            if response.status_code:
                print(f"[Tochka] Response body: {response.text}")

                result = response.json()

                request_id = result['Data']['operationId']
                paymentlink = result['Data']['paymentLink']

                if not paymentlink:
                    print(f"[Tochka] ⚠️ Полный ответ: {result}")
                    raise Exception("API не вернул paymentlink")

                transaction.tochka_payment_id = request_id or str(transaction.id)
                transaction.payment_url = paymentlink
                transaction.status = 'pending'
                transaction.save()

                print(f"[Tochka] ✅ Платёжная операция создана: {request_id}")
                return result


        except requests.exceptions.RequestException as e:
            raise Exception(f"Network error: {str(e)}")

    def get_payment_status(self, payment_id):
        import json

        
        data = {
            'merchant_id': self.merchant_id,
            'payment_id': payment_id
        }

        data_json = json.dumps(data, separators=(',', ':'), ensure_ascii=False, sort_keys=True)
        signature = self._generate_signature(data_json)

        headers = {
            'X-Merchant-ID': self.merchant_id,
            'X-Client-ID': self.client_id,
            'X-Signature': signature
        }

        try:
            response = requests.get(
                f"{self.BASE_URL}/payments/{payment_id}",
                headers=headers,
                timeout=30
            )

            if response.status_code == 200:
                return response.json()
            else:
                error_msg = f"Status: {response.status_code}, Response: {response.text}"
                raise Exception(f"Failed to get payment status: {error_msg}")

        except requests.exceptions.RequestException as e:
            raise Exception(f"Network error while getting payment status: {str(e)}")

    def refund_payment(self, payment_id, amount=None):
        token = self.get_access_token()

        headers = {
            'Authorization': f'Bearer {token}',
            'Content-Type': 'application/json'
        }

        payload = {
            'payment_id': payment_id
        }

        if amount:
            payload['amount'] = amount

        response = requests.post(
            f"{self.BASE_URL}/api/v1/refunds",
            headers=headers,
            json=payload
        )

        if response.status_code in [200, 201]:
            return response.json()
        else:
            raise Exception(f"Failed to create refund: {response.text}")

    def verify_webhook_signature(self, payload, signature):
        if isinstance(payload, dict):
            import json
            payload_str = json.dumps(payload, separators=(',', ':'), ensure_ascii=False)
        elif isinstance(payload, bytes):
            payload_str = payload.decode('utf-8')
        else:
            payload_str = str(payload)

        secret_key = self.client_secret.encode('utf-8')
        expected_signature = hmac.new(
            secret_key,
            payload_str.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()

        return hmac.compare_digest(expected_signature, signature)


class TochkaWebhookHandler:

    def __init__(self):
        from .models import Transaction
        self.Transaction = Transaction

    def handle_webhook(self, event_type, data):
        if event_type == 'payment.succeeded':
            return self._handle_payment_success(data)
        elif event_type == 'payment.failed':
            return self._handle_payment_failed(data)
        elif event_type == 'payment.cancelled':
            return self._handle_payment_cancelled(data)
        elif event_type == 'refund.succeeded':
            return self._handle_refund_success(data)

        print(f"[Tochka Webhook] Неизвестный тип события: {event_type}")
        return None

    def _handle_payment_success(self, data):
        payment_id = data.get('id')
        order_id = data.get('order_id')
        metadata = data.get('metadata', {})
        transaction_id = metadata.get('transaction_id') or order_id

        try:
            transaction = self.Transaction.objects.get(id=transaction_id)
        except self.Transaction.DoesNotExist:
            print(f"[Tochka] Транзакция не найдена: {transaction_id}")
            return None

        
        transaction.status = 'success'
        transaction.tochka_payment_id = payment_id
        transaction.webhook_data = data

        from django.utils import timezone
        transaction.completed_at = timezone.now()
        transaction.save()

        
        self._grant_course_access(transaction)

        print(f"[Tochka] ✅ Платеж успешно обработан: {payment_id}")
        return transaction

    def _handle_payment_failed(self, data):
        order_id = data.get('order_id')
        metadata = data.get('metadata', {})
        transaction_id = metadata.get('transaction_id') or order_id

        try:
            transaction = self.Transaction.objects.get(id=transaction_id)
        except self.Transaction.DoesNotExist:
            print(f"[Tochka] Транзакция не найдена: {transaction_id}")
            return None

        transaction.status = 'failed'
        transaction.error_message = data.get('error_message', 'Payment failed')
        transaction.webhook_data = data
        transaction.save()

        print(f"[Tochka] ❌ Платеж не прошел: {transaction_id}")
        return transaction

    def _handle_payment_cancelled(self, data):
        order_id = data.get('order_id')
        metadata = data.get('metadata', {})
        transaction_id = metadata.get('transaction_id') or order_id

        try:
            transaction = self.Transaction.objects.get(id=transaction_id)
        except self.Transaction.DoesNotExist:
            return None

        transaction.status = 'cancelled'
        transaction.webhook_data = data
        transaction.save()

        print(f"[Tochka] ⚠️ Платеж отменен: {transaction_id}")
        return transaction

    def _handle_refund_success(self, data):
        payment_id = data.get('payment_id')

        try:
            transaction = self.Transaction.objects.get(tochka_payment_id=payment_id)
        except self.Transaction.DoesNotExist:
            return None

        transaction.notes = f"Возврат выполнен: {data.get('refund_id')}"
        transaction.save()

        print(f"[Tochka] 💰 Возврат выполнен для платежа: {payment_id}")
        return transaction

    def _grant_course_access(self, transaction):
        from api.models import UserCourse
        from notifications.models import Notification

        user = transaction.user
        course = transaction.course

        try:
            
            user_course, created = UserCourse.objects.get_or_create(
                user=user,
                course=course,
                defaults={'lesson_numbers': ''}
            )

            if created:
                print(f"[Tochka] ✅ Доступ к курсу '{course.title}' выдан пользователю {user.email}")

                
                try:
                    Notification.objects.create(
                        user=user,
                        type='success',
                        title='🎉 Курс успешно приобретен!',
                        message=f'Вы успешно приобрели курс "{course.title}". Приятного обучения!',
                        link=f'/courses/{course.id}'
                    )
                    print(f"[Tochka] 📧 Уведомление о покупке отправлено пользователю {user.email}")
                except Exception as notif_error:
                    print(f"[Tochka] ⚠️ Не удалось создать уведомление: {notif_error}")
                    

                return True
            else:
                print(f"[Tochka] ℹ️ Пользователь {user.email} уже имеет доступ к курсу '{course.title}'")
                return False

        except Exception as e:
            print(f"[Tochka] ❌ Ошибка при выдаче доступа к курсу: {e}")
            import traceback
            traceback.print_exc()
            return False
