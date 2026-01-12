from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager
from django.db import models
from django.utils import timezone
import uuid
import os
import requests
import hashlib
import secrets
from datetime import timedelta
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings
from django.utils.translation import gettext_lazy as _

class UserManager(BaseUserManager):

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Email is required')
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(email, password, **extra_fields)

class Language(models.Model):
    language = models.CharField('Название на языке', max_length=300, null=True, blank=True)
    language_code = models.CharField('Код языка', max_length=300, null=True, blank=True, db_index=True)
    language_ru_version = models.CharField('Название на русском', max_length=300, null=True, blank=True)
    list_per_page = 500

    def __str__(self):
        return f'{self.language_ru_version}'

    class Meta:
        verbose_name = 'Язык'
        verbose_name_plural = 'Языки'

class User(AbstractBaseUser, PermissionsMixin):
    telegram_id = models.BigIntegerField(null=True, blank=True, unique=True)
    first_name = models.CharField(max_length=250, blank=True)
    last_name = models.CharField(max_length=250, blank=True)
    birth_date = models.DateField(null=True, blank=True)
    GENDER_CHOICES = (('male', 'Мужской'), ('female', 'Женский'), ('other', 'Другое'))
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, blank=True)
    city = models.CharField(max_length=250, blank=True)
    language = models.ForeignKey(Language, on_delete=models.SET_NULL, null=True, blank=True, related_name='users')
    country = models.CharField(max_length=250, blank=True)
    email = models.EmailField(unique=True, null=True, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(auto_now_add=True)
    rewards = models.BigIntegerField(default=0)
    activity_streak = models.BigIntegerField(default=0)
    completed_courses = models.IntegerField(default=0)
    completed_challenges = models.IntegerField(default=0)
    messages_count = models.BigIntegerField(default=0)
    objects = UserManager()
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    def __str__(self):
        return self.first_name

class Device(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='devices')
    device_token = models.CharField(max_length=64, unique=True)
    name = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    last_used = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f'Device {self.name or self.device_token[:8]} for {self.user}'

class TelegramLinkToken(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tg_links')
    token = models.CharField(max_length=64, unique=True)
    created_at = models.DateTimeField(default=timezone.now)
    used = models.BooleanField(default=False)
    code = models.CharField(max_length=16, blank=True, null=True)
    code_created_at = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return f'TGLink {self.token} for {self.user}'

class TelegramAuthCode(models.Model):
    telegram_id = models.BigIntegerField('Telegram ID', db_index=True)
    code = models.CharField('Код для входа', max_length=6, unique=True, db_index=True)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='telegram_auth_codes')
    created_at = models.DateTimeField('Создан', auto_now_add=True)
    expires_at = models.DateTimeField('Истекает')
    used_at = models.DateTimeField('Использован', null=True, blank=True)
    is_used = models.BooleanField('Использован', default=False)
    ip_address = models.GenericIPAddressField('IP адрес', null=True, blank=True)
    user_agent = models.TextField('User Agent', blank=True)

    class Meta:
        verbose_name = 'Код аутентификации Telegram'
        verbose_name_plural = 'Коды аутентификации Telegram'
        ordering = ['-created_at']
        indexes = [models.Index(fields=['telegram_id', 'is_used']), models.Index(fields=['code', 'is_used']), models.Index(fields=['expires_at'])]

    def __str__(self):
        return f'Code {self.code} for TG:{self.telegram_id}'

    def is_valid(self):
        return not self.is_used and timezone.now() < self.expires_at

class PasswordResetToken(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='password_reset_tokens')
    token_hash = models.CharField(max_length=64, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    used_at = models.DateTimeField(null=True, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)

    class Meta:
        verbose_name = 'Токен сброса пароля'
        verbose_name_plural = 'Токены сброса пароля'
        indexes = [models.Index(fields=['user', 'expires_at']), models.Index(fields=['token_hash'])]

    def __str__(self):
        return f'PasswordResetToken {self.user.email} ({self.created_at:%Y-%m-%d %H:%M})'

    def is_valid(self):
        return self.used_at is None and timezone.now() < self.expires_at

    @staticmethod
    def generate_for_user(user, ttl_hours: int, ip_address: str=None, user_agent: str=''):
        raw_token = secrets.token_urlsafe(32)
        token_hash = hashlib.sha256(raw_token.encode('utf-8')).hexdigest()
        expires_at = timezone.now() + timedelta(hours=ttl_hours)
        PasswordResetToken.objects.filter(user=user, used_at__isnull=True).update(used_at=timezone.now())
        PasswordResetToken.objects.create(user=user, token_hash=token_hash, expires_at=expires_at, ip_address=ip_address, user_agent=user_agent or '')
        return raw_token

    def mark_as_used(self, ip_address=None, user_agent=None):
        self.is_used = True
        self.used_at = timezone.now()
        if ip_address:
            self.ip_address = ip_address
        if user_agent:
            self.user_agent = user_agent
        self.save()

class Course(models.Model):
    title = models.CharField('Название', max_length=250, blank=True)
    description = models.TextField('Описание', null=True, blank=True)
    photo = models.ImageField('Фото', null=True, upload_to='course/')
    speaker = models.CharField('Спикер', max_length=300, blank=True)
    lessons = models.IntegerField('Количество уроков', null=True, blank=True)
    time_length = models.IntegerField('Количество часов', null=True, blank=True)
    price = models.BigIntegerField('Цена в рублях', default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.title}'

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        text_changed = False
        if not is_new:
            from .utils import check_if_text_changed
            text_changed = check_if_text_changed(self, ['title', 'description', 'speaker'])
        super().save(*args, **kwargs)
        from .utils import translate_course_on_save
        translate_course_on_save(self, is_new, text_changed=text_changed)

    class Meta:
        verbose_name = 'Курс'
        verbose_name_plural = 'Курсы'

class UserCourse(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_courses')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='user_courses')
    lessons_completed = models.IntegerField('Количество пройденных уроков', default=0)
    lesson_numbers = models.CharField('Номера пройденных уроков', max_length=255, default='', blank=True)
    progress = models.FloatField('Прогресс (%)', default=0)

    def update_progress(self):
        if self.course.lessons > 0:
            self.progress = self.lessons_completed / self.course.lessons * 100
        else:
            self.progress = 0
        self.save()

    def __str__(self):
        return f'{self.user.first_name} - {self.course.title}'

    class Meta:
        verbose_name = 'Курс пользователя'
        verbose_name_plural = 'Курсы пользователей'
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['course']),
            models.Index(fields=['user', 'course']),
        ]

class Lesson(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='course_lessons')
    title = models.CharField('Название', max_length=250, blank=True)
    number = models.IntegerField('Номер урока', default=1, null=True, blank=True)
    time_length = models.IntegerField('Количество минут', null=True, blank=True)
    description = models.TextField('Описание', null=True, blank=True)
    knowledge = models.TextField('Что узнает ученик', null=True, blank=True)
    video_code = models.CharField('ID видео Kinescope (RU)', max_length=250, blank=True)
    video_file = models.FileField('Видео файл (RU)', upload_to='lessons/videos/', null=True, blank=True)
    video_code_eng = models.CharField('ID видео Kinescope (EN)', max_length=250, blank=True)
    video_file_eng = models.FileField('Видео файл (EN)', upload_to='lessons/videos/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'#{self.number} {self.title} - {self.course.title}'

    def get_video_for_language(self, language_code):
        if language_code and language_code.upper() == 'RU':
            return {'video_code': self.video_code, 'video_file': self.video_file.url if self.video_file else None}
        if self.video_code_eng or self.video_file_eng:
            return {'video_code': self.video_code_eng, 'video_file': self.video_file_eng.url if self.video_file_eng else None}
        return {'video_code': self.video_code, 'video_file': self.video_file.url if self.video_file else None}

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        text_changed = False
        if not is_new:
            from .utils import check_if_text_changed
            text_changed = check_if_text_changed(self, ['title', 'description', 'knowledge'])
        super().save(*args, **kwargs)
        from .utils import translate_lesson_on_save
        translate_lesson_on_save(self, is_new, text_changed=text_changed)

    class Meta:
        verbose_name = 'Урок'
        verbose_name_plural = 'Уроки'
        indexes = [
            models.Index(fields=['course']),
            models.Index(fields=['created_at']),
        ]

class LessonMaterial(models.Model):
    lesson = models.ForeignKey('Lesson', on_delete=models.CASCADE, related_name='materials')
    file = models.FileField('Файл', upload_to='lesson_materials/')
    title = models.CharField('Название', max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.title} - #{self.lesson.number} {self.lesson.title}'

    class Meta:
        verbose_name = 'Материал урока'
        verbose_name_plural = 'Материалы уроков'

class CourseTranslation(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='translations', verbose_name=_('Курс'))
    language = models.ForeignKey(Language, on_delete=models.CASCADE, related_name='course_translations', verbose_name=_('Язык'))
    title = models.CharField(_('Название'), max_length=250)
    description = models.TextField(_('Описание'), blank=True)
    speaker = models.CharField(_('Спикер'), max_length=300, blank=True)
    is_auto_translated = models.BooleanField(_('Автоматический перевод'), default=True)
    translated_at = models.DateTimeField(_('Дата перевода'), auto_now=True)
    translation_quality = models.CharField(_('Качество перевода'), max_length=20, choices=[('pending', 'В обработке'), ('completed', 'Завершено'), ('failed', 'Ошибка'), ('manual', 'Ручной перевод')], default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('Перевод курса')
        verbose_name_plural = _('Переводы курсов')
        unique_together = ('course', 'language')
        indexes = [models.Index(fields=['course', 'language']), models.Index(fields=['translation_quality'])]

    def __str__(self):
        return f'{self.course.title} - {self.language.language_code}'

class LessonTranslation(models.Model):
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='translations', verbose_name=_('Урок'))
    language = models.ForeignKey(Language, on_delete=models.CASCADE, related_name='lesson_translations', verbose_name=_('Язык'))
    title = models.CharField(_('Название'), max_length=250)
    description = models.TextField(_('Описание'), blank=True)
    knowledge = models.TextField(_('Что узнает ученик'), blank=True)
    is_auto_translated = models.BooleanField(_('Автоматический перевод'), default=True)
    translated_at = models.DateTimeField(_('Дата перевода'), auto_now=True)
    translation_quality = models.CharField(_('Качество перевода'), max_length=20, choices=[('pending', 'В обработке'), ('completed', 'Завершено'), ('failed', 'Ошибка'), ('manual', 'Ручной перевод')], default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('Перевод урока')
        verbose_name_plural = _('Переводы уроков')
        unique_together = ('lesson', 'language')
        indexes = [models.Index(fields=['lesson', 'language']), models.Index(fields=['translation_quality'])]

    def __str__(self):
        return f'{self.lesson.title} - {self.language.language_code}'

class TranslationLog(models.Model):
    content_type = models.CharField(_('Тип контента'), max_length=20, choices=[('course', 'Курс'), ('lesson', 'Урок')])
    object_id = models.IntegerField(_('ID объекта'))
    language_code = models.CharField(_('Код языка'), max_length=10)
    status = models.CharField(_('Статус'), max_length=20, choices=[('started', 'Начат'), ('completed', 'Завершен'), ('failed', 'Ошибка')])
    error_message = models.TextField(_('Сообщение об ошибке'), blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _('Лог перевода')
        verbose_name_plural = _('Логи переводов')
        ordering = ['-created_at']
        indexes = [models.Index(fields=['content_type', 'object_id']), models.Index(fields=['status', 'created_at'])]

    def __str__(self):
        return f'{self.content_type} #{self.object_id} - {self.language_code} ({self.status})'

class MaintenanceMode(models.Model):
    is_enabled = models.BooleanField('Режим технического обслуживания', default=False, help_text='Включить технический перерыв на сайте')
    message_ru = models.TextField('Сообщение на русском', default='На сайте ведутся технические работы. Скоро все заработает! Не волнуйтесь, все ваши данные сохранены и останутся на своих местах.', help_text='Текст сообщения для русскоязычных пользователей')
    message_en = models.TextField('Сообщение на английском', default="The site is under maintenance. It will be back soon! Don't worry, all your data is safe and remains in place.", help_text='Text of the message for English-speaking users')
    updated_at = models.DateTimeField('Обновлено', auto_now=True)
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name='Обновил', help_text='Пользователь, который последний раз изменил настройки')

    class Meta:
        verbose_name = 'Режим обслуживания'
        verbose_name_plural = 'Режим обслуживания'

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        pass

    @classmethod
    def load(cls):
        obj, created = cls.objects.get_or_create(pk=1)
        return obj

    def __str__(self):
        status = 'Включен' if self.is_enabled else 'Выключен'
        return f'Технический перерыв: {status}'
