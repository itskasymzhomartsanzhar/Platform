from django.db import models
from django.conf import settings
from api.models import Course
import uuid


class PaymentMethod(models.Model):

    PROVIDER_CHOICES = [
        ('LAVA', 'Lava.top'),
        ('CRYPTO_PAY', 'Crypto Pay'),
        ('TOCHKA', 'Точка Банк'),
        ('BANK131', 'Bank131 (RUB)'),
        ('SMART_GLOCAL', 'Smart Glocal (RUB)'),
        ('PAY2ME', 'Pay2Me (RUB)'),
        ('UNLIMINT', 'Unlimint (USD/EUR)'),
        ('PAYPAL', 'PayPal (USD/EUR)'),
        ('STRIPE', 'Stripe (USD/EUR)'),
    ]

    CURRENCY_CHOICES = [
        ('RUB', 'Рубль'),
        ('USD', 'Доллар США'),
        ('EUR', 'Евро'),
        ('USDT', 'USDT (Tether)'),
        ('BTC', 'Bitcoin'),
        ('TON', 'Toncoin'),
        ('ETH', 'Ethereum'),
    ]

    name = models.CharField('Название', max_length=100)
    provider = models.CharField('Провайдер', max_length=50, choices=PROVIDER_CHOICES)
    currency = models.CharField('Валюта', max_length=10, choices=CURRENCY_CHOICES)
    is_active = models.BooleanField('Активен', default=True)
    icon = models.CharField('Иконка', max_length=50, blank=True, help_text='Название иконки для отображения')
    description = models.TextField('Описание', blank=True)

    
    pay2me_type = models.CharField(
        'Тип Pay2Me',
        max_length=10,
        choices=[('CARD', 'Карта'), ('SBP', 'СБП')],
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Способ оплаты'
        verbose_name_plural = 'Способы оплаты'
        ordering = ['currency', 'name']

    def __str__(self):
        return f"{self.name} ({self.currency})"


class Transaction(models.Model):

    STATUS_CHOICES = [
        ('pending', 'Ожидание'),
        ('processing', 'В обработке'),
        ('success', 'Успешно'),
        ('failed', 'Ошибка'),
        ('cancelled', 'Отменено'),
    ]

    PERIODICITY_CHOICES = [
        ('ONE_TIME', 'Разовый платеж'),
        ('MONTHLY', 'Ежемесячно'),
        ('PERIOD_90_DAYS', '90 дней'),
        ('PERIOD_180_DAYS', '180 дней'),
        ('PERIOD_YEAR', 'Год'),
    ]

    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='transactions',
        verbose_name='Пользователь'
    )
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='transactions',
        verbose_name='Курс'
    )

    
    amount = models.DecimalField('Сумма', max_digits=18, decimal_places=8)
    currency = models.CharField('Валюта', max_length=10, choices=PaymentMethod.CURRENCY_CHOICES)
    payment_method = models.ForeignKey(
        PaymentMethod,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name='Способ оплаты'
    )

    
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='pending')
    periodicity = models.CharField(
        'Периодичность',
        max_length=20,
        choices=PERIODICITY_CHOICES,
        default='ONE_TIME'
    )

    
    contract_id = models.UUIDField('ID контракта Lava', null=True, blank=True, unique=True)
    parent_contract_id = models.UUIDField('ID родительского контракта', null=True, blank=True)
    offer_id = models.UUIDField('ID оффера Lava', null=True, blank=True)
    payment_url = models.URLField('Ссылка на оплату', max_length=500, blank=True)

    
    crypto_invoice_id = models.CharField('ID инвойса Crypto Pay', max_length=100, blank=True, null=True)
    paid_asset = models.CharField('Оплачено в валюте', max_length=10, blank=True)
    paid_amount = models.DecimalField('Оплаченная сумма в крипте', max_digits=18, decimal_places=8, null=True, blank=True)

    
    tochka_payment_id = models.CharField('ID платежа Точка', max_length=100, blank=True, null=True)

    
    event_type = models.CharField('Тип события', max_length=50, blank=True)
    webhook_data = models.JSONField('Данные webhook', null=True, blank=True)

    
    utm_source = models.CharField('UTM Source', max_length=255, blank=True)
    utm_medium = models.CharField('UTM Medium', max_length=255, blank=True)
    utm_campaign = models.CharField('UTM Campaign', max_length=255, blank=True)
    utm_term = models.CharField('UTM Term', max_length=255, blank=True)
    utm_content = models.CharField('UTM Content', max_length=255, blank=True)

    
    created_at = models.DateTimeField('Создано', auto_now_add=True)
    updated_at = models.DateTimeField('Обновлено', auto_now=True)
    completed_at = models.DateTimeField('Завершено', null=True, blank=True)

    
    error_message = models.TextField('Сообщение об ошибке', blank=True)
    notes = models.TextField('Примечания', blank=True)

    class Meta:
        verbose_name = 'Транзакция'
        verbose_name_plural = 'Транзакции'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['contract_id']),
            models.Index(fields=['created_at']),
            models.Index(fields=['status', 'created_at']),
        ]

    def __str__(self):
        return f"Транзакция #{self.id} - {self.user.email} - {self.course.title} - {self.get_status_display()}"

    def is_successful(self):
        return self.status == 'success'

    def can_access_course(self):
        return self.status == 'success'


class TransactionLog(models.Model):

    transaction = models.ForeignKey(
        Transaction,
        on_delete=models.CASCADE,
        related_name='logs',
        verbose_name='Транзакция'
    )
    action = models.CharField('Действие', max_length=100)
    old_status = models.CharField('Старый статус', max_length=20, blank=True)
    new_status = models.CharField('Новый статус', max_length=20, blank=True)
    details = models.JSONField('Детали', null=True, blank=True)
    created_at = models.DateTimeField('Создано', auto_now_add=True)

    class Meta:
        verbose_name = 'Лог транзакции'
        verbose_name_plural = 'Логи транзакций'
        ordering = ['-created_at']

    def __str__(self):
        return f"Лог {self.transaction.id} - {self.action} - {self.created_at}"
