

import django.db.models.deletion
import uuid
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('api', '0007_alter_course_options_alter_lesson_options_and_more'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='PaymentMethod',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=100, verbose_name='Название')),
                ('provider', models.CharField(choices=[('BANK131', 'Bank131 (RUB)'), ('SMART_GLOCAL', 'Smart Glocal (RUB)'), ('PAY2ME', 'Pay2Me (RUB)'), ('UNLIMINT', 'Unlimint (USD/EUR)'), ('PAYPAL', 'PayPal (USD/EUR)'), ('STRIPE', 'Stripe (USD/EUR)')], max_length=50, verbose_name='Провайдер')),
                ('currency', models.CharField(choices=[('RUB', 'Рубль'), ('USD', 'Доллар США'), ('EUR', 'Евро')], max_length=3, verbose_name='Валюта')),
                ('is_active', models.BooleanField(default=True, verbose_name='Активен')),
                ('icon', models.CharField(blank=True, help_text='Название иконки для отображения', max_length=50, verbose_name='Иконка')),
                ('description', models.TextField(blank=True, verbose_name='Описание')),
                ('pay2me_type', models.CharField(blank=True, choices=[('CARD', 'Карта'), ('SBP', 'СБП')], max_length=10, null=True, verbose_name='Тип Pay2Me')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
            options={
                'verbose_name': 'Способ оплаты',
                'verbose_name_plural': 'Способы оплаты',
                'ordering': ['currency', 'name'],
            },
        ),
        migrations.CreateModel(
            name='Transaction',
            fields=[
                ('id', models.UUIDField(default=uuid.uuid4, editable=False, primary_key=True, serialize=False)),
                ('amount', models.DecimalField(decimal_places=2, max_digits=10, verbose_name='Сумма')),
                ('currency', models.CharField(choices=[('RUB', 'Рубль'), ('USD', 'Доллар США'), ('EUR', 'Евро')], max_length=3, verbose_name='Валюта')),
                ('status', models.CharField(choices=[('pending', 'Ожидание'), ('processing', 'В обработке'), ('success', 'Успешно'), ('failed', 'Ошибка'), ('cancelled', 'Отменено')], default='pending', max_length=20, verbose_name='Статус')),
                ('periodicity', models.CharField(choices=[('ONE_TIME', 'Разовый платеж'), ('MONTHLY', 'Ежемесячно'), ('PERIOD_90_DAYS', '90 дней'), ('PERIOD_180_DAYS', '180 дней'), ('PERIOD_YEAR', 'Год')], default='ONE_TIME', max_length=20, verbose_name='Периодичность')),
                ('contract_id', models.UUIDField(blank=True, null=True, unique=True, verbose_name='ID контракта Lava')),
                ('parent_contract_id', models.UUIDField(blank=True, null=True, verbose_name='ID родительского контракта')),
                ('offer_id', models.UUIDField(blank=True, null=True, verbose_name='ID оффера Lava')),
                ('payment_url', models.URLField(blank=True, max_length=500, verbose_name='Ссылка на оплату')),
                ('event_type', models.CharField(blank=True, max_length=50, verbose_name='Тип события')),
                ('webhook_data', models.JSONField(blank=True, null=True, verbose_name='Данные webhook')),
                ('utm_source', models.CharField(blank=True, max_length=255, verbose_name='UTM Source')),
                ('utm_medium', models.CharField(blank=True, max_length=255, verbose_name='UTM Medium')),
                ('utm_campaign', models.CharField(blank=True, max_length=255, verbose_name='UTM Campaign')),
                ('utm_term', models.CharField(blank=True, max_length=255, verbose_name='UTM Term')),
                ('utm_content', models.CharField(blank=True, max_length=255, verbose_name='UTM Content')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='Создано')),
                ('updated_at', models.DateTimeField(auto_now=True, verbose_name='Обновлено')),
                ('completed_at', models.DateTimeField(blank=True, null=True, verbose_name='Завершено')),
                ('error_message', models.TextField(blank=True, verbose_name='Сообщение об ошибке')),
                ('notes', models.TextField(blank=True, verbose_name='Примечания')),
                ('course', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='transactions', to='api.course', verbose_name='Курс')),
                ('payment_method', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to='payments.paymentmethod', verbose_name='Способ оплаты')),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='transactions', to=settings.AUTH_USER_MODEL, verbose_name='Пользователь')),
            ],
            options={
                'verbose_name': 'Транзакция',
                'verbose_name_plural': 'Транзакции',
                'ordering': ['-created_at'],
            },
        ),
        migrations.CreateModel(
            name='TransactionLog',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('action', models.CharField(max_length=100, verbose_name='Действие')),
                ('old_status', models.CharField(blank=True, max_length=20, verbose_name='Старый статус')),
                ('new_status', models.CharField(blank=True, max_length=20, verbose_name='Новый статус')),
                ('details', models.JSONField(blank=True, null=True, verbose_name='Детали')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='Создано')),
                ('transaction', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='logs', to='payments.transaction', verbose_name='Транзакция')),
            ],
            options={
                'verbose_name': 'Лог транзакции',
                'verbose_name_plural': 'Логи транзакций',
                'ordering': ['-created_at'],
            },
        ),
        migrations.AddIndex(
            model_name='transaction',
            index=models.Index(fields=['user', 'status'], name='payments_tr_user_id_b99a80_idx'),
        ),
        migrations.AddIndex(
            model_name='transaction',
            index=models.Index(fields=['contract_id'], name='payments_tr_contrac_fe63dc_idx'),
        ),
        migrations.AddIndex(
            model_name='transaction',
            index=models.Index(fields=['created_at'], name='payments_tr_created_02ae92_idx'),
        ),
        migrations.AddIndex(
            model_name='transaction',
            index=models.Index(fields=['status', 'created_at'], name='payments_tr_status_e3597b_idx'),
        ),
    ]
