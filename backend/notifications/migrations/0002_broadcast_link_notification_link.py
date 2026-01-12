

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('notifications', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='broadcast',
            name='link',
            field=models.URLField(blank=True, help_text='Ссылка для перехода при клике на уведомление (опционально)', max_length=500, null=True, verbose_name='Ссылка'),
        ),
        migrations.AddField(
            model_name='notification',
            name='link',
            field=models.URLField(blank=True, help_text='Ссылка для перехода при клике на уведомление (опционально)', max_length=500, null=True, verbose_name='Ссылка'),
        ),
    ]
