

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('payments', '0002_transaction_crypto_invoice_id_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='transaction',
            name='tochka_payment_id',
            field=models.CharField(blank=True, max_length=100, null=True, verbose_name='ID платежа Точка'),
        ),
        migrations.AlterField(
            model_name='paymentmethod',
            name='provider',
            field=models.CharField(choices=[('LAVA', 'Lava.top'), ('CRYPTO_PAY', 'Crypto Pay'), ('TOCHKA', 'Точка Банк'), ('BANK131', 'Bank131 (RUB)'), ('SMART_GLOCAL', 'Smart Glocal (RUB)'), ('PAY2ME', 'Pay2Me (RUB)'), ('UNLIMINT', 'Unlimint (USD/EUR)'), ('PAYPAL', 'PayPal (USD/EUR)'), ('STRIPE', 'Stripe (USD/EUR)')], max_length=50, verbose_name='Провайдер'),
        ),
    ]
