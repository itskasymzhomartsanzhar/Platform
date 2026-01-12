from django.contrib import admin
from django.utils.html import format_html
from .models import Course, Lesson, Language, User, UserCourse, LessonMaterial, CourseTranslation, LessonTranslation, TranslationLog, MaintenanceMode, TelegramAuthCode

class CourseTranslationInline(admin.TabularInline):
    model = CourseTranslation
    extra = 0
    fields = ['language', 'title', 'description', 'speaker', 'translation_quality', 'is_auto_translated', 'translated_at']
    readonly_fields = ['translated_at']

class LessonTranslationInline(admin.TabularInline):
    model = LessonTranslation
    extra = 0
    fields = ['language', 'title', 'description', 'knowledge', 'translation_quality', 'is_auto_translated', 'translated_at']
    readonly_fields = ['translated_at']

@admin.register(Language)
class LanguageAdmin(admin.ModelAdmin):
    list_display = ['id', 'language_code', 'language', 'language_ru_version', 'translations_count']
    search_fields = ['language', 'language_code', 'language_ru_version']

    def translations_count(self, obj):
        course_count = obj.course_translations.count()
        lesson_count = obj.lesson_translations.count()
        return format_html('Курсы: {} | Уроки: {}', course_count, lesson_count)
    translations_count.short_description = 'Количество переводов'

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ['id', 'title', 'speaker', 'lessons', 'price', 'translations_count', 'created_at']
    list_filter = ['created_at']
    search_fields = ['title', 'speaker', 'description']
    inlines = [CourseTranslationInline]
    fieldsets = (('Основная информация', {'fields': ('title', 'description', 'photo', 'speaker')}), ('Параметры курса', {'fields': ('lessons', 'time_length', 'price')}))

    def translations_count(self, obj):
        count = obj.translations.count()
        total_languages = Language.objects.count()
        if count == 0:
            color = 'red'
        elif count < total_languages:
            color = 'orange'
        else:
            color = 'green'
        return format_html('<span style="color: {};">{} / {}</span>', color, count, total_languages)
    translations_count.short_description = 'Переводы'

@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ['id', 'number', 'title', 'course', 'time_length', 'video_status', 'translations_count', 'created_at']
    list_filter = ['course', 'created_at']
    search_fields = ['title', 'description', 'knowledge']
    inlines = [LessonTranslationInline]
    fieldsets = (('Основная информация', {'fields': ('course', 'number', 'title', 'time_length')}), ('Контент', {'fields': ('description', 'knowledge')}), ('Видео (Русский)', {'fields': ('video_code', 'video_file'), 'description': 'Видео для русскоязычных пользователей'}), ('Видео (Английский)', {'fields': ('video_code_eng', 'video_file_eng'), 'description': 'Видео для англоязычных пользователей и всех остальных языков'}))

    def video_status(self, obj):
        ru_video = bool(obj.video_code or obj.video_file)
        en_video = bool(obj.video_code_eng or obj.video_file_eng)
        if ru_video and en_video:
            return format_html('<span style="color: green;">✓ RU + EN</span>')
        elif ru_video:
            return format_html('<span style="color: orange;">✓ RU</span>')
        elif en_video:
            return format_html('<span style="color: orange;">✓ EN</span>')
        else:
            return format_html('<span style="color: red;">✗ Нет видео</span>')
    video_status.short_description = 'Видео'

    def translations_count(self, obj):
        count = obj.translations.count()
        total_languages = Language.objects.count()
        if count == 0:
            color = 'red'
        elif count < total_languages:
            color = 'orange'
        else:
            color = 'green'
        return format_html('<span style="color: {};">{} / {}</span>', color, count, total_languages)
    translations_count.short_description = 'Переводы'

@admin.register(CourseTranslation)
class CourseTranslationAdmin(admin.ModelAdmin):
    list_display = ['id', 'course', 'language', 'translation_quality', 'is_auto_translated', 'translated_at']
    list_filter = ['language', 'translation_quality', 'is_auto_translated', 'translated_at']
    search_fields = ['course__title', 'title', 'description']
    readonly_fields = ['translated_at', 'created_at', 'updated_at']
    fieldsets = (('Связи', {'fields': ('course', 'language')}), ('Переведенный контент', {'fields': ('title', 'description', 'speaker')}), ('Метаданные', {'fields': ('translation_quality', 'is_auto_translated', 'translated_at', 'created_at', 'updated_at')}))

    def get_readonly_fields(self, request, obj=None):
        if obj:
            return self.readonly_fields + ['course', 'language']
        return self.readonly_fields

@admin.register(LessonTranslation)
class LessonTranslationAdmin(admin.ModelAdmin):
    list_display = ['id', 'lesson', 'language', 'translation_quality', 'is_auto_translated', 'translated_at']
    list_filter = ['language', 'translation_quality', 'is_auto_translated', 'translated_at']
    search_fields = ['lesson__title', 'title', 'description']
    readonly_fields = ['translated_at', 'created_at', 'updated_at']
    fieldsets = (('Связи', {'fields': ('lesson', 'language')}), ('Переведенный контент', {'fields': ('title', 'description', 'knowledge')}), ('Метаданные', {'fields': ('translation_quality', 'is_auto_translated', 'translated_at', 'created_at', 'updated_at')}))

    def get_readonly_fields(self, request, obj=None):
        if obj:
            return self.readonly_fields + ['lesson', 'language']
        return self.readonly_fields

@admin.register(TranslationLog)
class TranslationLogAdmin(admin.ModelAdmin):
    list_display = ['id', 'content_type', 'object_id', 'language_code', 'status', 'created_at']
    list_filter = ['content_type', 'status', 'language_code', 'created_at']
    search_fields = ['object_id', 'language_code', 'error_message']
    readonly_fields = ['created_at']
    fieldsets = (('Информация', {'fields': ('content_type', 'object_id', 'language_code')}), ('Статус', {'fields': ('status', 'error_message', 'created_at')}))

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ['id', 'email', 'first_name', 'last_name', 'language', 'is_active', 'date_joined']
    list_filter = ['is_active', 'is_staff', 'language', 'date_joined']
    search_fields = ['email', 'first_name', 'last_name', 'telegram_id']
    fieldsets = (('Основная информация', {'fields': ('email', 'first_name', 'last_name', 'telegram_id')}), ('Персональные данные', {'fields': ('birth_date', 'gender', 'city', 'country', 'phone', 'language')}), ('Права доступа', {'fields': ('is_active', 'is_staff', 'is_superuser')}), ('Статистика', {'fields': ('rewards', 'activity_streak', 'completed_courses', 'completed_challenges', 'messages_count')}))

@admin.register(UserCourse)
class UserCourseAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'course', 'lessons_completed', 'progress']
    list_filter = ['course']
    search_fields = ['user__email', 'user__first_name', 'course__title']
    readonly_fields = ['progress']

@admin.register(LessonMaterial)
class LessonMaterialAdmin(admin.ModelAdmin):
    list_display = ['id', 'lesson', 'title', 'created_at']
    list_filter = ['lesson__course', 'created_at']
    search_fields = ['title', 'lesson__title']

@admin.register(MaintenanceMode)
class MaintenanceModeAdmin(admin.ModelAdmin):

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def changelist_view(self, request, extra_context=None):
        obj = MaintenanceMode.load()
        from django.shortcuts import redirect
        from django.urls import reverse
        return redirect(reverse('admin:api_maintenancemode_change', args=[obj.pk]))
    fieldsets = (('Управление режимом', {'fields': ('is_enabled',), 'description': format_html('<div style="background: #fff3cd; padding: 15px; border-radius: 5px; margin-bottom: 15px;"><strong>⚠️ Внимание:</strong> При включении режима технического обслуживания все пользователи увидят сообщение о проведении работ на сайте.</div>')}), ('Сообщения для пользователей', {'fields': ('message_ru', 'message_en'), 'description': 'Настройте текст сообщения, которое увидят пользователи'}), ('Информация', {'fields': ('updated_at', 'updated_by'), 'classes': ('collapse',)}))
    readonly_fields = ['updated_at', 'updated_by']

    def save_model(self, request, obj, form, change):
        obj.updated_by = request.user
        super().save_model(request, obj, form, change)

@admin.register(TelegramAuthCode)
class TelegramAuthCodeAdmin(admin.ModelAdmin):
    list_display = ['code', 'telegram_id', 'user_display', 'is_used', 'is_valid_status', 'created_at', 'expires_at', 'used_at']
    list_filter = ['is_used', 'created_at', 'expires_at']
    search_fields = ['code', 'telegram_id', 'user__email', 'user__first_name', 'ip_address']
    readonly_fields = ['code', 'telegram_id', 'user', 'created_at', 'expires_at', 'used_at', 'ip_address', 'user_agent']
    fieldsets = (('Код и пользователь', {'fields': ('code', 'telegram_id', 'user')}), ('Статус', {'fields': ('is_used', 'created_at', 'expires_at', 'used_at')}), ('Информация о входе', {'fields': ('ip_address', 'user_agent'), 'classes': ('collapse',)}))

    def user_display(self, obj):
        if obj.user:
            return format_html('<a href="/admin/api/user/{}/change/">{}</a>', obj.user.id, obj.user.email or obj.user.first_name)
        return format_html('<span style="color: red;">Нет</span>')
    user_display.short_description = 'Пользователь'

    def is_valid_status(self, obj):
        if obj.is_valid():
            return format_html('<span style="color: green;">✓ Действителен</span>')
        elif obj.is_used:
            return format_html('<span style="color: orange;">✗ Использован</span>')
        else:
            return format_html('<span style="color: red;">✗ Истёк</span>')
    is_valid_status.short_description = 'Статус'

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
