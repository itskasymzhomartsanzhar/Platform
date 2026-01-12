
import requests
import hmac
import hashlib
from django.conf import settings
from decimal import Decimal


class CryptoPayService:

    BASE_URL = "https://pay.crypt.bot/api"

    def __init__(self):
        self.api_token = "475884:AAt6eJOx8YnVydZvmvIGxLmCNYZbzdQqQ3R"
        if not self.api_token:
            raise ValueError("CRYPTO_PAY_API_TOKEN not configured in settings")

        self.headers = {
            'Crypto-Pay-API-Token': self.api_token,
            'Content-Type': 'application/json'
        }

    def get_me(self):
        response = requests.get(
            f"{self.BASE_URL}/getMe",
            headers=self.headers
        )
        return response.json()

    def get_currencies(self):
        response = requests.get(
            f"{self.BASE_URL}/getCurrencies",
            headers=self.headers
        )
        return response.json()

    def get_exchange_rates(self):
        response = requests.get(
            f"{self.BASE_URL}/getExchangeRates",
            headers=self.headers
        )
        return response.json()

    def create_invoice(self, amount, currency_type='crypto', asset='USDT',
                      description='', paid_btn_name=None, paid_btn_url=None,
                      payload=None, allow_comments=False, allow_anonymous=False,
                      expires_in=None):
        amount = Decimal(str(1))  
        data = {
            'amount': str(amount),
            'currency_type': currency_type,
            'asset': asset,
        }

        if description:
            data['description'] = description[:1024]

        if paid_btn_name:
            data['paid_btn_name'] = paid_btn_name

        if paid_btn_url:
            data['paid_btn_url'] = paid_btn_url

        if payload:
            data['payload'] = payload

        if allow_comments:
            data['allow_comments'] = True

        if allow_anonymous:
            data['allow_anonymous'] = True

        if expires_in:
            data['expires_in'] = expires_in

        response = requests.post(
            f"{self.BASE_URL}/createInvoice",
            headers=self.headers,
            json=data
        )

        result = response.json()

        if not result.get('ok'):
            raise Exception(f"Crypto Pay API Error: {result.get('error')}")

        return result.get('result')

    def get_invoices(self, asset=None, invoice_ids=None, status=None,
                     offset=0, count=100):
        params = {
            'offset': offset,
            'count': min(count, 1000)
        }

        if asset:
            params['asset'] = asset

        if invoice_ids:
            params['invoice_ids'] = ','.join(map(str, invoice_ids))

        if status:
            params['status'] = status

        response = requests.get(
            f"{self.BASE_URL}/getInvoices",
            headers=self.headers,
            params=params
        )

        result = response.json()
        return result.get('result', {}).get('items', [])

    def transfer(self, user_id, asset, amount, spend_id, comment=None,
                disable_send_notification=False):
        data = {
            'user_id': user_id,
            'asset': asset,
            'amount': str(amount),
            'spend_id': spend_id
        }

        if comment:
            data['comment'] = comment

        if disable_send_notification:
            data['disable_send_notification'] = True

        response = requests.post(
            f"{self.BASE_URL}/transfer",
            headers=self.headers,
            json=data
        )

        result = response.json()

        if not result.get('ok'):
            raise Exception(f"Transfer Error: {result.get('error')}")

        return result.get('result')

    def verify_webhook_signature(self, body, signature):
        secret_key = hashlib.sha256(self.api_token.encode()).digest()
        expected_signature = hmac.new(
            secret_key,
            body,
            hashlib.sha256
        ).hexdigest()

        return hmac.compare_digest(expected_signature, signature)

    def convert_fiat_to_crypto(self, fiat_amount, fiat_currency, crypto_asset):
        rates_response = self.get_exchange_rates()

        if not rates_response.get('ok'):
            raise Exception("Failed to get exchange rates")

        rates = rates_response.get('result', [])

        
        for rate in rates:
            if rate.get('source') == crypto_asset and rate.get('target') == fiat_currency:
                
                crypto_price = Decimal(str(rate.get('rate')))
                crypto_amount = Decimal(str(fiat_amount)) / crypto_price
                
                return crypto_amount.quantize(Decimal('0.00000001'))

        raise Exception(f"Exchange rate not found for {crypto_asset}/{fiat_currency}")


class CryptoPayWebhookHandler:

    def __init__(self):
        from .models import Transaction
        self.Transaction = Transaction

    def handle_webhook(self, update_type, data):
        if update_type == 'invoice_paid':
            return self._handle_invoice_paid(data)

        print(f"[CryptoPay Webhook] Неизвестный тип события: {update_type}")
        return None

    def _handle_invoice_paid(self, invoice_data):
        print(f"\n[CryptoPay] 🔄 Обработка оплаченного инвойса...")
        print(f"[CryptoPay] Invoice data: {invoice_data}")

        invoice_id = invoice_data.get('invoice_id')
        payload = invoice_data.get('payload', '')

        print(f"[CryptoPay] Invoice ID: {invoice_id}")
        print(f"[CryptoPay] Payload (Transaction ID): {payload}")

        
        try:
            transaction = self.Transaction.objects.get(id=payload)
            print(f"[CryptoPay] ✅ Транзакция найдена: {transaction.id}")
            print(f"[CryptoPay] Старый статус: {transaction.status}")
        except self.Transaction.DoesNotExist:
            print(f"[CryptoPay] ❌ Транзакция не найдена: {payload}")
            return None

        
        old_status = transaction.status
        transaction.status = 'success'
        transaction.crypto_invoice_id = invoice_id
        transaction.paid_asset = invoice_data.get('asset')
        transaction.paid_amount = invoice_data.get('paid_amount')

        from django.utils import timezone
        transaction.completed_at = timezone.now()

        transaction.save()
        print(f"[CryptoPay] ✅ Статус изменен: {old_status} → {transaction.status}")
        print(f"[CryptoPay] Оплачено: {transaction.paid_amount} {transaction.paid_asset}")

        
        print(f"[CryptoPay] 🎓 Выдаем доступ к курсу...")
        self._grant_course_access(transaction)

        print(f"[CryptoPay] ✅ Платеж успешно обработан: {invoice_id}")
        return transaction

    def _grant_course_access(self, transaction):
        from api.models import UserCourse

        user = transaction.user
        course = transaction.course

        
        user_course, created = UserCourse.objects.get_or_create(
            user=user,
            course=course,
            defaults={'lesson_numbers': ''}
        )

        if created:
            print(f"[CryptoPay] Доступ к курсу {course.id} выдан пользователю {user.id}")
        else:
            print(f"[CryptoPay] Пользователь {user.id} уже имеет доступ к курсу {course.id}")
