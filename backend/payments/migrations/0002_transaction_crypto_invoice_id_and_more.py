

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('payments', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='transaction',
            name='crypto_invoice_id',
            field=models.CharField(blank=True, max_length=100, null=True, verbose_name='ID инвойса Crypto Pay'),
        ),
        migrations.AddField(
            model_name='transaction',
            name='paid_amount',
            field=models.DecimalField(blank=True, decimal_places=8, max_digits=18, null=True, verbose_name='Оплаченная сумма в крипте'),
        ),
        migrations.AddField(
            model_name='transaction',
            name='paid_asset',
            field=models.CharField(blank=True, max_length=10, verbose_name='Оплачено в валюте'),
        ),
        migrations.AlterField(
            model_name='paymentmethod',
            name='currency',
            field=models.CharField(choices=[('RUB', 'Рубль'), ('USD', 'Доллар США'), ('EUR', 'Евро'), ('USDT', 'USDT (Tether)'), ('BTC', 'Bitcoin'), ('TON', 'Toncoin'), ('ETH', 'Ethereum')], max_length=10, verbose_name='Валюта'),
        ),
        migrations.AlterField(
            model_name='paymentmethod',
            name='provider',
            field=models.CharField(choices=[('LAVA', 'Lava.top'), ('CRYPTO_PAY', 'Crypto Pay'), ('BANK131', 'Bank131 (RUB)'), ('SMART_GLOCAL', 'Smart Glocal (RUB)'), ('PAY2ME', 'Pay2Me (RUB)'), ('UNLIMINT', 'Unlimint (USD/EUR)'), ('PAYPAL', 'PayPal (USD/EUR)'), ('STRIPE', 'Stripe (USD/EUR)')], max_length=50, verbose_name='Провайдер'),
        ),
        migrations.AlterField(
            model_name='transaction',
            name='amount',
            field=models.DecimalField(decimal_places=8, max_digits=18, verbose_name='Сумма'),
        ),
        migrations.AlterField(
            model_name='transaction',
            name='currency',
            field=models.CharField(choices=[('RUB', 'Рубль'), ('USD', 'Доллар США'), ('EUR', 'Евро'), ('USDT', 'USDT (Tether)'), ('BTC', 'Bitcoin'), ('TON', 'Toncoin'), ('ETH', 'Ethereum')], max_length=10, verbose_name='Валюта'),
        ),
    ]
