from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from .models import Notification, Broadcast


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'user_name',
        'title',
        'type_badge',
        'has_link',
        'is_read',
        'created_at',
        'read_at'
    )
    list_filter = ('type', 'is_read', 'created_at')
    search_fields = ('title', 'message', 'user__first_name', 'user__last_name', 'user__email')
    readonly_fields = ('created_at', 'read_at', 'broadcast')
    date_hierarchy = 'created_at'

    fieldsets = (
        ('Основная информация', {
            'fields': ('user', 'type', 'title', 'message', 'link')
        }),
        ('Статус', {
            'fields': ('is_read', 'read_at')
        }),
        ('Метаданные', {
            'fields': ('broadcast', 'created_at'),
            'classes': ('collapse',)
        }),
    )

    def user_name(self, obj):
        return obj.user.first_name or obj.user.email
    user_name.short_description = 'Пользователь'

    def type_badge(self, obj):
        colors = {
            'success': '#28a745',
            'info': '#17a2b8',
            'warning': '#ffc107',
            'error': '#dc3545',
        }
        color = colors.get(obj.type, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px;">{}</span>',
            color,
            obj.get_type_display()
        )
    type_badge.short_description = 'Тип'

    def has_link(self, obj):
        if obj.link:
            return format_html(
                '<a href="{}" target="_blank" style="color: #17a2b8;">🔗 Ссылка</a>',
                obj.link
            )
        return '—'
    has_link.short_description = 'Ссылка'

    actions = ['mark_as_read', 'mark_as_unread']

    def mark_as_read(self, request, queryset):
        from django.utils import timezone
        updated = queryset.filter(is_read=False).update(is_read=True, read_at=timezone.now())
        self.message_user(request, f'Отмечено как прочитанное: {updated} уведомлений')
    mark_as_read.short_description = 'Отметить как прочитанные'

    def mark_as_unread(self, request, queryset):
        updated = queryset.update(is_read=False, read_at=None)
        self.message_user(request, f'Отмечено как непрочитанное: {updated} уведомлений')
    mark_as_unread.short_description = 'Отметить как непрочитанные'


@admin.register(Broadcast)
class BroadcastAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'title',
        'type_badge',
        'status_badge',
        'recipients_info',
        'created_at',
        'sent_at',
        'action_buttons'
    )
    list_filter = ('status', 'type', 'send_to_all', 'created_at', 'sent_at')
    search_fields = ('title', 'message')
    readonly_fields = (
        'recipients_count',
        'sent_count',
        'read_count',
        'created_at',
        'sent_at',
        'completed_at',
        'created_by',
        'preview_recipients'
    )
    date_hierarchy = 'created_at'

    fieldsets = (
        ('Основная информация', {
            'fields': ('title', 'message', 'link', 'type', 'status')
        }),
        ('Настройки получателей', {
            'fields': (
                'send_to_all',
                'filter_by_language',
                'filter_by_country',
                'filter_by_city',
                'filter_by_gender',
                'filter_has_telegram',
            )
        }),
        ('Фильтры по датам', {
            'fields': (
                'filter_registered_after',
                'filter_registered_before',
                'filter_min_activity_streak',
            ),
            'classes': ('collapse',)
        }),
        ('Предпросмотр получателей', {
            'fields': ('preview_recipients',),
            'description': 'Список пользователей, которые получат это уведомление на основе выбранных фильтров'
        }),
        ('Планирование', {
            'fields': ('scheduled_at',),
        }),
        ('Статистика', {
            'fields': (
                'recipients_count',
                'sent_count',
                'read_count',
            ),
            'classes': ('collapse',)
        }),
        ('Метаданные', {
            'fields': (
                'created_by',
                'created_at',
                'sent_at',
                'completed_at',
            ),
            'classes': ('collapse',)
        }),
    )

    def save_model(self, request, obj, form, change):
        if not change:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)

    def type_badge(self, obj):
        colors = {
            'success': '#28a745',
            'info': '#17a2b8',
            'warning': '#ffc107',
            'error': '#dc3545',
        }
        color = colors.get(obj.type, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px;">{}</span>',
            color,
            obj.get_type_display()
        )
    type_badge.short_description = 'Тип'

    def status_badge(self, obj):
        colors = {
            'draft': '#6c757d',
            'scheduled': '#007bff',
            'sending': '#ffc107',
            'completed': '#28a745',
            'failed': '#dc3545',
        }
        color = colors.get(obj.status, '#6c757d')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 3px; font-weight: bold;">{}</span>',
            color,
            obj.get_status_display()
        )
    status_badge.short_description = 'Статус'

    def recipients_info(self, obj):
        if obj.status == 'draft':
            count = obj.get_recipients().count()
            return format_html(
                '<span style="color: #007bff;">≈ {} получателей</span>',
                count
            )
        return format_html(
            '{} / {} прочитано',
            obj.read_count,
            obj.sent_count
        )
    recipients_info.short_description = 'Получатели'

    def preview_recipients(self, obj):
        if obj.pk:
            recipients = obj.get_recipients()[:20]
            count = obj.get_recipients().count()

            if count == 0:
                return format_html('<p style="color: #dc3545;">Нет пользователей, соответствующих фильтрам</p>')

            users_list = '<br>'.join([
                f'• {user.first_name or user.email} ({user.email})'
                for user in recipients
            ])

            more_text = ''
            if count > 20:
                more_text = f'<br><strong>... и еще {count - 20} пользователей</strong>'

            return format_html(
                '<div style="background: #f8f9fa; padding: 10px; border-radius: 5px;">'
                '<strong>Всего получателей: {}</strong><br><br>'
                '{}{}'
                '</div>',
                count,
                users_list,
                more_text
            )
        return 'Сохраните рассылку, чтобы увидеть предпросмотр получателей'

    preview_recipients.short_description = 'Предпросмотр получателей'

    def action_buttons(self, obj):
        if obj.status == 'draft':
            return format_html(
                '<a class="button" href="{}?broadcast_id={}" style="background-color: #28a745; color: white; padding: 5px 10px; text-decoration: none; border-radius: 3px;">Отправить сейчас</a>',
                reverse('admin:send_broadcast'),
                obj.id
            )
        elif obj.status == 'completed':
            return format_html(
                '<span style="color: #28a745;">✓ Отправлено</span>'
            )
        return '-'
    action_buttons.short_description = 'Действия'

    def get_urls(self):
        from django.urls import path
        urls = super().get_urls()
        custom_urls = [
            path(
                'send-broadcast/',
                self.admin_site.admin_view(self.send_broadcast_view),
                name='send_broadcast',
            ),
        ]
        return custom_urls + urls

    def send_broadcast_view(self, request):
        from django.shortcuts import redirect
        from django.contrib import messages

        broadcast_id = request.GET.get('broadcast_id')
        if broadcast_id:
            try:
                broadcast = Broadcast.objects.get(id=broadcast_id)
                if broadcast.send():
                    messages.success(request, f'Рассылка "{broadcast.title}" успешно отправлена {broadcast.sent_count} получателям!')
                else:
                    messages.error(request, f'Ошибка при отправке рассылки "{broadcast.title}"')
            except Broadcast.DoesNotExist:
                messages.error(request, 'Рассылка не найдена')

        return redirect('admin:notifications_broadcast_changelist')

    actions = ['send_selected_broadcasts', 'duplicate_broadcast']

    def send_selected_broadcasts(self, request, queryset):
        queryset = queryset.filter(status='draft')
        sent_count = 0
        for broadcast in queryset:
            if broadcast.send():
                sent_count += 1

        self.message_user(request, f'Успешно отправлено рассылок: {sent_count} из {queryset.count()}')
    send_selected_broadcasts.short_description = 'Отправить выбранные рассылки'

    def duplicate_broadcast(self, request, queryset):
        for broadcast in queryset:
            broadcast.pk = None
            broadcast.status = 'draft'
            broadcast.sent_at = None
            broadcast.completed_at = None
            broadcast.recipients_count = 0
            broadcast.sent_count = 0
            broadcast.read_count = 0
            broadcast.title = f'{broadcast.title} (копия)'
            broadcast.save()

        self.message_user(request, f'Создано копий: {queryset.count()}')
    duplicate_broadcast.short_description = 'Дублировать рассылки'
