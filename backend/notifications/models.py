from django.db import models
from django.conf import settings
from django.utils import timezone


class Notification(models.Model):
    TYPE_CHOICES = (
        ('success', 'Успех'),
        ('info', 'Информация'),
        ('warning', 'Предупреждение'),
        ('error', 'Ошибка'),
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notifications',
        verbose_name='Пользователь'
    )
    type = models.CharField(
        'Тип уведомления',
        max_length=20,
        choices=TYPE_CHOICES,
        default='info'
    )
    title = models.CharField('Заголовок', max_length=255)
    message = models.TextField('Сообщение')
    link = models.URLField(
        'Ссылка',
        max_length=500,
        blank=True,
        null=True,
        help_text='Ссылка для перехода при клике на уведомление (опционально)'
    )
    is_read = models.BooleanField('Прочитано', default=False)

    
    broadcast = models.ForeignKey(
        'Broadcast',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='notifications',
        verbose_name='Рассылка'
    )

    created_at = models.DateTimeField('Создано', auto_now_add=True)
    read_at = models.DateTimeField('Прочитано в', null=True, blank=True)

    class Meta:
        verbose_name = 'Уведомление'
        verbose_name_plural = 'Уведомления'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['user', 'is_read']),
            models.Index(fields=['created_at']),
            models.Index(fields=['is_read']),
        ]

    def __str__(self):
        return f"{self.title} - {self.user.first_name}"

    def mark_as_read(self):
        if not self.is_read:
            self.is_read = True
            self.read_at = timezone.now()
            self.save()


class Broadcast(models.Model):
    STATUS_CHOICES = (
        ('draft', 'Черновик'),
        ('scheduled', 'Запланировано'),
        ('sending', 'Отправляется'),
        ('completed', 'Завершено'),
        ('failed', 'Ошибка'),
    )

    TYPE_CHOICES = (
        ('success', 'Успех'),
        ('info', 'Информация'),
        ('warning', 'Предупреждение'),
        ('error', 'Ошибка'),
    )

    title = models.CharField('Заголовок', max_length=255)
    message = models.TextField('Сообщение')
    link = models.URLField(
        'Ссылка',
        max_length=500,
        blank=True,
        null=True,
        help_text='Ссылка для перехода при клике на уведомление (опционально)'
    )
    type = models.CharField(
        'Тип уведомления',
        max_length=20,
        choices=TYPE_CHOICES,
        default='info'
    )

    status = models.CharField(
        'Статус',
        max_length=20,
        choices=STATUS_CHOICES,
        default='draft'
    )

    
    send_to_all = models.BooleanField(
        'Отправить всем пользователям',
        default=False,
        help_text='Если выбрано, рассылка будет отправлена всем активным пользователям'
    )

    
    filter_by_language = models.ForeignKey(
        'api.Language',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='broadcasts',
        verbose_name='Фильтр по языку',
        help_text='Отправить только пользователям с выбранным языком'
    )

    
    filter_by_city = models.CharField(
        'Фильтр по городу',
        max_length=250,
        blank=True,
        help_text='Отправить только пользователям из указанного города'
    )

    
    filter_by_country = models.CharField(
        'Фильтр по стране',
        max_length=250,
        blank=True,
        help_text='Отправить только пользователям из указанной страны'
    )

    
    filter_by_gender = models.CharField(
        'Фильтр по полу',
        max_length=10,
        choices=(
            ('', 'Все'),
            ('male', 'Мужской'),
            ('female', 'Женский'),
            ('other', 'Другое'),
        ),
        blank=True,
        help_text='Отправить только пользователям выбранного пола'
    )

    
    filter_has_telegram = models.BooleanField(
        'Только пользователи с Telegram',
        default=False,
        help_text='Отправить только пользователям с привязанным Telegram'
    )

    
    filter_registered_after = models.DateTimeField(
        'Зарегистрированы после',
        null=True,
        blank=True,
        help_text='Отправить только пользователям, зарегистрированным после указанной даты'
    )

    filter_registered_before = models.DateTimeField(
        'Зарегистрированы до',
        null=True,
        blank=True,
        help_text='Отправить только пользователям, зарегистрированным до указанной даты'
    )

    
    filter_min_activity_streak = models.IntegerField(
        'Минимальный стрик активности',
        null=True,
        blank=True,
        help_text='Отправить только пользователям с активностью больше или равной указанному значению'
    )

    
    recipients_count = models.IntegerField(
        'Количество получателей',
        default=0,
        help_text='Рассчитывается автоматически при отправке'
    )
    sent_count = models.IntegerField('Отправлено', default=0)
    read_count = models.IntegerField('Прочитано', default=0)

    
    created_at = models.DateTimeField('Создано', auto_now_add=True)
    scheduled_at = models.DateTimeField(
        'Запланировано на',
        null=True,
        blank=True,
        help_text='Если не указано, рассылка будет отправлена сразу'
    )
    sent_at = models.DateTimeField('Отправлено в', null=True, blank=True)
    completed_at = models.DateTimeField('Завершено в', null=True, blank=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_broadcasts',
        verbose_name='Создал'
    )

    class Meta:
        verbose_name = 'Рассылка'
        verbose_name_plural = 'Рассылки'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['status', '-created_at']),
            models.Index(fields=['scheduled_at']),
        ]

    def __str__(self):
        return f"{self.title} ({self.get_status_display()})"

    def get_recipients(self):
        from api.models import User

        
        queryset = User.objects.filter(is_active=True)

        
        if not self.send_to_all:
            
            if self.filter_by_language:
                queryset = queryset.filter(language=self.filter_by_language)

            
            if self.filter_by_city:
                queryset = queryset.filter(city__icontains=self.filter_by_city)

            
            if self.filter_by_country:
                queryset = queryset.filter(country__icontains=self.filter_by_country)

            
            if self.filter_by_gender:
                queryset = queryset.filter(gender=self.filter_by_gender)

            
            if self.filter_has_telegram:
                queryset = queryset.filter(telegram_id__isnull=False)

            
            if self.filter_registered_after:
                queryset = queryset.filter(date_joined__gte=self.filter_registered_after)

            if self.filter_registered_before:
                queryset = queryset.filter(date_joined__lte=self.filter_registered_before)

            
            if self.filter_min_activity_streak is not None:
                queryset = queryset.filter(activity_streak__gte=self.filter_min_activity_streak)

        return queryset

    def send(self):
        if self.status != 'draft' and self.status != 'scheduled':
            return False

        self.status = 'sending'
        self.sent_at = timezone.now()
        self.save()

        try:
            recipients = self.get_recipients()
            self.recipients_count = recipients.count()
            self.save()

            
            notifications = []
            for user in recipients:
                notification = Notification(
                    user=user,
                    type=self.type,
                    title=self.title,
                    message=self.message,
                    link=self.link,
                    broadcast=self
                )
                notifications.append(notification)

            
            Notification.objects.bulk_create(notifications)

            self.sent_count = len(notifications)
            self.status = 'completed'
            self.completed_at = timezone.now()
            self.save()

            return True

        except Exception as e:
            self.status = 'failed'
            self.save()
            return False
