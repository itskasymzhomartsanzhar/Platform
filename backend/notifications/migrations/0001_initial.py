

import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ('api', '0010_telegramauthcode'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='Broadcast',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(max_length=255, verbose_name='Заголовок')),
                ('message', models.TextField(verbose_name='Сообщение')),
                ('type', models.CharField(choices=[('success', 'Успех'), ('info', 'Информация'), ('warning', 'Предупреждение'), ('error', 'Ошибка')], default='info', max_length=20, verbose_name='Тип уведомления')),
                ('status', models.CharField(choices=[('draft', 'Черновик'), ('scheduled', 'Запланировано'), ('sending', 'Отправляется'), ('completed', 'Завершено'), ('failed', 'Ошибка')], default='draft', max_length=20, verbose_name='Статус')),
                ('send_to_all', models.BooleanField(default=False, help_text='Если выбрано, рассылка будет отправлена всем активным пользователям', verbose_name='Отправить всем пользователям')),
                ('filter_by_city', models.CharField(blank=True, help_text='Отправить только пользователям из указанного города', max_length=250, verbose_name='Фильтр по городу')),
                ('filter_by_country', models.CharField(blank=True, help_text='Отправить только пользователям из указанной страны', max_length=250, verbose_name='Фильтр по стране')),
                ('filter_by_gender', models.CharField(blank=True, choices=[('', 'Все'), ('male', 'Мужской'), ('female', 'Женский'), ('other', 'Другое')], help_text='Отправить только пользователям выбранного пола', max_length=10, verbose_name='Фильтр по полу')),
                ('filter_has_telegram', models.BooleanField(default=False, help_text='Отправить только пользователям с привязанным Telegram', verbose_name='Только пользователи с Telegram')),
                ('filter_registered_after', models.DateTimeField(blank=True, help_text='Отправить только пользователям, зарегистрированным после указанной даты', null=True, verbose_name='Зарегистрированы после')),
                ('filter_registered_before', models.DateTimeField(blank=True, help_text='Отправить только пользователям, зарегистрированным до указанной даты', null=True, verbose_name='Зарегистрированы до')),
                ('filter_min_activity_streak', models.IntegerField(blank=True, help_text='Отправить только пользователям с активностью больше или равной указанному значению', null=True, verbose_name='Минимальный стрик активности')),
                ('recipients_count', models.IntegerField(default=0, help_text='Рассчитывается автоматически при отправке', verbose_name='Количество получателей')),
                ('sent_count', models.IntegerField(default=0, verbose_name='Отправлено')),
                ('read_count', models.IntegerField(default=0, verbose_name='Прочитано')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='Создано')),
                ('scheduled_at', models.DateTimeField(blank=True, help_text='Если не указано, рассылка будет отправлена сразу', null=True, verbose_name='Запланировано на')),
                ('sent_at', models.DateTimeField(blank=True, null=True, verbose_name='Отправлено в')),
                ('completed_at', models.DateTimeField(blank=True, null=True, verbose_name='Завершено в')),
                ('created_by', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='created_broadcasts', to=settings.AUTH_USER_MODEL, verbose_name='Создал')),
                ('filter_by_language', models.ForeignKey(blank=True, help_text='Отправить только пользователям с выбранным языком', null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='broadcasts', to='api.language', verbose_name='Фильтр по языку')),
            ],
            options={
                'verbose_name': 'Рассылка',
                'verbose_name_plural': 'Рассылки',
                'ordering': ['-created_at'],
            },
        ),
        migrations.CreateModel(
            name='Notification',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('type', models.CharField(choices=[('success', 'Успех'), ('info', 'Информация'), ('warning', 'Предупреждение'), ('error', 'Ошибка')], default='info', max_length=20, verbose_name='Тип уведомления')),
                ('title', models.CharField(max_length=255, verbose_name='Заголовок')),
                ('message', models.TextField(verbose_name='Сообщение')),
                ('is_read', models.BooleanField(default=False, verbose_name='Прочитано')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='Создано')),
                ('read_at', models.DateTimeField(blank=True, null=True, verbose_name='Прочитано в')),
                ('broadcast', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='notifications', to='notifications.broadcast', verbose_name='Рассылка')),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='notifications', to=settings.AUTH_USER_MODEL, verbose_name='Пользователь')),
            ],
            options={
                'verbose_name': 'Уведомление',
                'verbose_name_plural': 'Уведомления',
                'ordering': ['-created_at'],
            },
        ),
        migrations.AddIndex(
            model_name='broadcast',
            index=models.Index(fields=['status', '-created_at'], name='notificatio_status_10c8e5_idx'),
        ),
        migrations.AddIndex(
            model_name='broadcast',
            index=models.Index(fields=['scheduled_at'], name='notificatio_schedul_bf445a_idx'),
        ),
        migrations.AddIndex(
            model_name='notification',
            index=models.Index(fields=['user', '-created_at'], name='notificatio_user_id_05b4bc_idx'),
        ),
        migrations.AddIndex(
            model_name='notification',
            index=models.Index(fields=['user', 'is_read'], name='notificatio_user_id_427e4b_idx'),
        ),
    ]
