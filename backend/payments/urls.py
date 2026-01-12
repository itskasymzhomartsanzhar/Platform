from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    PaymentMethodViewSet,
    TransactionViewSet,
    lava_webhook,
    crypto_pay_webhook,
    tochka_webhook
)

router = DefaultRouter()
router.register(r'methods', PaymentMethodViewSet, basename='payment-method')
router.register(r'transactions', TransactionViewSet, basename='transaction')

urlpatterns = [
    path('', include(router.urls)),
    path('webhook/lava/', lava_webhook, name='lava-webhook'),
    path('webhook/crypto-pay/', crypto_pay_webhook, name='crypto-pay-webhook'),
    path('webhook/tochka/', tochka_webhook, name='tochka-webhook'),
]
