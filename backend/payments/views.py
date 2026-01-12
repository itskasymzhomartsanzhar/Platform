import json
import logging
from rest_framework import viewsets, status # type: ignore
from rest_framework.decorators import action, api_view, permission_classes # type: ignore
from rest_framework.response import Response # type: ignore
from rest_framework.permissions import IsAuthenticated, AllowAny # type: ignore
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.http import HttpResponse
from django.core.cache import cache

from .models import PaymentMethod, Transaction
from .serializers import (
    PaymentMethodSerializer,
    TransactionSerializer,
    CreatePaymentSerializer,
    TransactionListSerializer
)
from .pagination import TransactionHistoryPagination
from .services import LavaPaymentService, PaymentWebhookHandler
from .crypto_pay_service import CryptoPayService, CryptoPayWebhookHandler
from .tochka_service import TochkaPaymentService, TochkaWebhookHandler
from api.models import Course

logger = logging.getLogger(__name__)


class PaymentMethodViewSet(viewsets.ReadOnlyModelViewSet):

    queryset = PaymentMethod.objects.filter(is_active=True)
    serializer_class = PaymentMethodSerializer
    permission_classes = [IsAuthenticated]

    def list(self, request, *args, **kwargs):
        cache_key = 'payment_methods:list'
        cached = cache.get(cache_key)
        if cached is not None:
            return Response(cached)
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        cache.set(cache_key, serializer.data, 300)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def by_currency(self, request):
        currency = request.query_params.get('currency', 'RUB')
        cache_key = f'payment_methods:currency:{currency}'
        cached = cache.get(cache_key)
        if cached is not None:
            return Response(cached)
        payment_methods = self.queryset.filter(currency=currency)
        serializer = self.get_serializer(payment_methods, many=True)
        cache.set(cache_key, serializer.data, 300)
        return Response(serializer.data)


class TransactionViewSet(viewsets.ModelViewSet):

    serializer_class = TransactionSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = TransactionHistoryPagination

    def get_queryset(self):
        return Transaction.objects.filter(user=self.request.user)

    def get_serializer_class(self):
        if self.action == 'list':
            return TransactionListSerializer
        return TransactionSerializer

    @action(detail=False, methods=['post'])
    def create_payment(self, request):
        serializer = CreatePaymentSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                {'error': serializer.errors},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            
            course_id = serializer.validated_data['course_id']
            payment_method_id = serializer.validated_data['payment_method_id']
            periodicity = serializer.validated_data.get('periodicity', 'ONE_TIME')

            
            course = Course.objects.get(id=course_id)
            payment_method = PaymentMethod.objects.get(id=payment_method_id)

            
            existing_transaction = Transaction.objects.filter(
                user=request.user,
                course=course,
                status='success'
            ).first()

            if existing_transaction:
                return Response(
                    {'error': 'Вы уже приобрели этот курс'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            
            
            transaction = Transaction.objects.create(
                user=request.user,
                course=course,
                amount=course.price,  
                currency='RUB',  
                payment_method=payment_method,
                status='pending',
                periodicity=periodicity,
                utm_source=serializer.validated_data.get('utm_source', ''),
                utm_medium=serializer.validated_data.get('utm_medium', ''),
                utm_campaign=serializer.validated_data.get('utm_campaign', ''),
                utm_term=serializer.validated_data.get('utm_term', ''),
                utm_content=serializer.validated_data.get('utm_content', '')
            )

            
            provider = payment_method.provider

            if provider == 'LAVA':
                
                lava_service = LavaPaymentService()
                print(999)
                buyer_language = request.user.language.language_code if request.user.language else 'en'
                invoice_data = lava_service.create_invoice(transaction, buyer_language)

            elif provider == 'CRYPTO_PAY':
                
                crypto_service = CryptoPayService()

                
                crypto_amount = crypto_service.convert_fiat_to_crypto(
                    float(course.price),
                    'RUB',  
                    payment_method.currency  
                )
                crypto_asset = payment_method.currency

                
                invoice_data = crypto_service.create_invoice(
                    amount=float(crypto_amount),
                    currency_type='crypto',
                    asset=crypto_asset,
                    description=f'Оплата курса: {course.title}',
                    payload=str(transaction.id),
                    paid_btn_name='callback',
                    paid_btn_url=f'{request.scheme}://{request.get_host()}/course/{course.id}',
                    expires_in=3600  
                )

                
                
                transaction.payment_url = invoice_data.get('bot_invoice_url', '')
                transaction.crypto_invoice_id = str(invoice_data.get('invoice_id', ''))
                transaction.save()

                logger.info(f"Crypto Pay: Создан инвойс на {crypto_amount} {crypto_asset} (оригинал: {course.price} RUB)")

            elif provider == 'TOCHKA':
                print(111)
                
                try:
                    tochka_service = TochkaPaymentService()

                    return_url = f'{request.scheme}://{request.get_host()}/course/{course.id}'
                    webhook_url = f'{request.scheme}://{request.get_host()}/api/payments/webhook/tochka/'

                    invoice_data = tochka_service.create_payment(
                        transaction=transaction,
                        return_url=return_url,
                        webhook_url=webhook_url
                    )
                except Exception as tochka_error:
                    import traceback
                    print(f"[TOCHKA ERROR] {str(tochka_error)}")
                    print(f"[TOCHKA TRACEBACK] {traceback.format_exc()}")
                    raise

            else:
                return Response(
                    {'error': 'Провайдер не поддерживается'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if invoice_data:
                
                transaction.refresh_from_db()
                response_serializer = TransactionSerializer(transaction)
                return Response(response_serializer.data, status=status.HTTP_201_CREATED)
            else:
                return Response(
                    {'error': 'Не удалось создать платеж. Попробуйте позже.'},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )

        except Course.DoesNotExist:
            return Response(
                {'error': 'Курс не найден'},
                status=status.HTTP_404_NOT_FOUND
            )
        except PaymentMethod.DoesNotExist:
            return Response(
                {'error': 'Способ оплаты не найден'},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            logger.error(f"Error creating payment: {str(e)}")
            return Response(
                {'error': 'Ошибка при создании платежа'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    @action(detail=True, methods=['get'])
    def check_status(self, request, pk=None):
        transaction = self.get_object()
        serializer = self.get_serializer(transaction)
        return Response(serializer.data)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def lava_webhook(request):
    try:
        print("\n" + "="*80)
        print("[Lava Webhook] 📥 Получен webhook запрос")

        
        signature = request.META.get('HTTP_X_LAVA_SIGNATURE', '')
        print(f"[Lava Webhook] Signature: {signature[:20]}..." if signature else "[Lava Webhook] ⚠️ Signature отсутствует")

        
        body = request.body.decode('utf-8')
        print(f"[Lava Webhook] Body length: {len(body)} bytes")

        
        try:
            data = json.loads(body)
            print(f"[Lava Webhook] Raw data: {json.dumps(data, indent=2, ensure_ascii=False)}")
        except:
            print(f"[Lava Webhook] ❌ Не удалось распарсить JSON")
            data = None

        
        lava_service = LavaPaymentService()
        if not lava_service.verify_webhook_signature(body, signature):
            logger.warning("Invalid Lava webhook signature")
            print("[Lava Webhook] ❌ Неверная подпись!")
            return HttpResponse('Invalid signature', status=403)

        print("[Lava Webhook] ✅ Подпись верна")

        if not data:
            data = json.loads(body)

        event_type = data.get('eventType')
        print(f"[Lava Webhook] Event type: {event_type}")

        if not event_type:
            logger.error("No eventType in webhook data")
            print("[Lava Webhook] ❌ Отсутствует eventType")
            return HttpResponse('No event type', status=400)

        
        webhook_handler = PaymentWebhookHandler()
        success = webhook_handler.handle_webhook(event_type, data)

        if success:
            print(f"[Lava Webhook] ✅ Webhook успешно обработан")
            print("="*80 + "\n")
            return HttpResponse('OK', status=200)
        else:
            print("[Lava Webhook] ❌ Не удалось обработать webhook")
            print("="*80 + "\n")
            return HttpResponse('Processing failed', status=500)

    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON in Lava webhook: {str(e)}")
        print(f"[Lava Webhook] ❌ JSON Error: {str(e)}")
        print("="*80 + "\n")
        return HttpResponse('Invalid JSON', status=400)
    except Exception as e:
        logger.error(f"Error processing Lava webhook: {str(e)}")
        print(f"[Lava Webhook] ❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        print("="*80 + "\n")
        return HttpResponse('Internal error', status=500)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def crypto_pay_webhook(request):
    try:
        print("\n" + "="*80)
        print("[CryptoPay Webhook] 📥 Получен webhook запрос")

        
        signature = request.META.get('HTTP_CRYPTO_PAY_API_SIGNATURE', '')
        print(f"[CryptoPay Webhook] Signature: {signature[:20]}..." if signature else "[CryptoPay Webhook] ⚠️ Signature отсутствует")

        
        body = request.body
        print(f"[CryptoPay Webhook] Body length: {len(body)} bytes")

        
        try:
            data = json.loads(body.decode('utf-8'))
            print(f"[CryptoPay Webhook] Raw data: {json.dumps(data, indent=2, ensure_ascii=False)}")
        except:
            print(f"[CryptoPay Webhook] ❌ Не удалось распарсить JSON")
            data = None

        
        crypto_service = CryptoPayService()
        if not crypto_service.verify_webhook_signature(body, signature):
            logger.warning("Invalid Crypto Pay webhook signature")
            print("[CryptoPay Webhook] ❌ Неверная подпись!")
            return HttpResponse('Invalid signature', status=403)

        print("[CryptoPay Webhook] ✅ Подпись верна")

        if not data:
            data = json.loads(body.decode('utf-8'))

        update_type = data.get('update_type')
        payload_data = data.get('payload')

        print(f"[CryptoPay Webhook] Update type: {update_type}")
        print(f"[CryptoPay Webhook] Payload data: {payload_data}")

        if not update_type or not payload_data:
            logger.error("Invalid webhook data structure")
            print("[CryptoPay Webhook] ❌ Некорректная структура данных")
            return HttpResponse('Invalid data', status=400)

        
        webhook_handler = CryptoPayWebhookHandler()
        transaction = webhook_handler.handle_webhook(update_type, payload_data)

        if transaction:
            print(f"[CryptoPay Webhook] ✅ Webhook успешно обработан, transaction ID: {transaction.id}")
            print("="*80 + "\n")
            return HttpResponse('OK', status=200)
        else:
            print("[CryptoPay Webhook] ❌ Не удалось обработать webhook")
            print("="*80 + "\n")
            return HttpResponse('Processing failed', status=500)

    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON in Crypto Pay webhook: {str(e)}")
        print(f"[CryptoPay Webhook] ❌ JSON Error: {str(e)}")
        print("="*80 + "\n")
        return HttpResponse('Invalid JSON', status=400)
    except Exception as e:
        logger.error(f"Error processing Crypto Pay webhook: {str(e)}")
        print(f"[CryptoPay Webhook] ❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        print("="*80 + "\n")
        return HttpResponse('Internal error', status=500)


@csrf_exempt
@api_view(['POST'])
@permission_classes([AllowAny])
def tochka_webhook(request):
    try:
        
        signature = request.META.get('HTTP_X_TOCHKA_SIGNATURE', '')

        
        body = request.body

        
        tochka_service = TochkaPaymentService()
        if not tochka_service.verify_webhook_signature(body, signature):
            logger.warning("Invalid Tochka webhook signature")
            return HttpResponse('Invalid signature', status=403)

        
        data = json.loads(body.decode('utf-8'))
        event_type = data.get('event')
        payload_data = data.get('data')

        if not event_type or not payload_data:
            logger.error("Invalid Tochka webhook data structure")
            return HttpResponse('Invalid data', status=400)

        
        webhook_handler = TochkaWebhookHandler()
        transaction = webhook_handler.handle_webhook(event_type, payload_data)

        if transaction:
            return HttpResponse('OK', status=200)
        else:
            return HttpResponse('Processing failed', status=500)

    except json.JSONDecodeError:
        logger.error("Invalid JSON in Tochka webhook")
        return HttpResponse('Invalid JSON', status=400)
    except Exception as e:
        logger.error(f"Error processing Tochka webhook: {str(e)}")
        return HttpResponse('Internal error', status=500)
