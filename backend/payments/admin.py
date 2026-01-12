from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from .models import PaymentMethod, Transaction, TransactionLog


@admin.register(PaymentMethod)
class PaymentMethodAdmin(admin.ModelAdmin):
    list_display = ['name', 'provider_badge', 'currency_badge', 'is_active_badge', 'created_at']
    list_filter = ['currency', 'provider', 'is_active']
    search_fields = ['name', 'provider']
    ordering = ['currency', 'name']
    readonly_fields = ['created_at', 'updated_at']

    fieldsets = (
        ('Основная информация', {
            'fields': ('name', 'provider', 'currency', 'is_active')
        }),
        ('Дополнительно', {
            'fields': ('icon', 'description', 'pay2me_type')
        }),
        ('Даты', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def provider_badge(self, obj):
        colors = {
            'CRYPTO_PAY': '#3b82f6',
            'LAVA': '#8b5cf6',
            'TOCHKA': '#10b981',
        }
        color = colors.get(obj.provider, '#6b7280')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 4px 12px; border-radius: 6px; font-weight: 600;">{}</span>',
            color,
            obj.get_provider_display()
        )
    provider_badge.short_description = 'Провайдер'

    def currency_badge(self, obj):
        icons = {
            'RUB': '₽',
            'USD': '$',
            'EUR': '€',
            'USDT': '₮',
            'BTC': '₿',
            'TON': 'T',
            'ETH': 'Ξ',
        }
        icon = icons.get(obj.currency, obj.currency)
        return format_html(
            '<span style="font-size: 18px; font-weight: bold; color: #3b82f6;">{}</span>',
            icon
        )
    currency_badge.short_description = 'Валюта'

    def is_active_badge(self, obj):
        if obj.is_active:
            return format_html(
                '<span style="background-color: #10b981; color: white; padding: 4px 12px; border-radius: 6px; font-weight: 600;">✓ Активен</span>'
            )
        return format_html(
            '<span style="background-color: #ef4444; color: white; padding: 4px 12px; border-radius: 6px; font-weight: 600;">✗ Неактивен</span>'
        )
    is_active_badge.short_description = 'Статус'


class TransactionLogInline(admin.TabularInline):
    model = TransactionLog
    extra = 0
    readonly_fields = ['action', 'old_status', 'new_status', 'details', 'created_at']
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = [
        'short_id',
        'user_email',
        'course_title',
        'amount_display',
        'status_badge',
        'payment_provider',
        'created_at'
    ]
    list_filter = ['status', 'currency', 'periodicity', 'created_at', 'payment_method']
    search_fields = [
        'id',
        'user__email',
        'user__first_name',
        'user__last_name',
        'course__title',
        'contract_id',
        'crypto_invoice_id'
    ]
    readonly_fields = [
        'id',
        'created_at',
        'updated_at',
        'completed_at',
        'contract_id',
        'payment_url_link',
        'crypto_invoice_id',
        'paid_asset',
        'paid_amount'
    ]
    ordering = ['-created_at']
    inlines = [TransactionLogInline]
    date_hierarchy = 'created_at'

    fieldsets = (
        ('Основная информация', {
            'fields': ('id', 'user', 'course', 'status')
        }),
        ('Платежные данные', {
            'fields': (
                'amount',
                'currency',
                'payment_method',
                'periodicity',
                'payment_url_link'
            )
        }),
        ('Lava API', {
            'fields': (
                'contract_id',
                'parent_contract_id',
                'offer_id'
            ),
            'classes': ('collapse',)
        }),
        ('Crypto Pay', {
            'fields': (
                'crypto_invoice_id',
                'paid_asset',
                'paid_amount'
            ),
            'classes': ('collapse',)
        }),
        ('Tochka Bank', {
            'fields': ('tochka_payment_id',),
            'classes': ('collapse',)
        }),
        ('Webhook данные', {
            'fields': ('event_type', 'webhook_data'),
            'classes': ('collapse',)
        }),
        ('UTM метки', {
            'fields': (
                'utm_source',
                'utm_medium',
                'utm_campaign',
                'utm_term',
                'utm_content'
            ),
            'classes': ('collapse',)
        }),
        ('Даты', {
            'fields': ('created_at', 'updated_at', 'completed_at')
        }),
        ('Дополнительно', {
            'fields': ('error_message', 'notes'),
            'classes': ('collapse',)
        }),
    )

    def short_id(self, obj):
        short = str(obj.id)[:8]
        return format_html(
            '<code style="background: #f3f4f6; padding: 4px 8px; border-radius: 4px; font-size: 12px;">{}</code>',
            short
        )
    short_id.short_description = 'ID'

    def user_email(self, obj):
        return obj.user.email
    user_email.short_description = 'Email пользователя'

    def course_title(self, obj):
        return obj.course.title
    course_title.short_description = 'Курс'

    def amount_display(self, obj):
        icons = {
            'RUB': '₽',
            'USD': '$',
            'EUR': '€',
            'USDT': '₮',
            'BTC': '₿',
            'TON': 'T',
            'ETH': 'Ξ',
        }
        icon = icons.get(obj.currency, obj.currency)
        return format_html(
            '<strong style="font-size: 14px; color: #1f2937;">{} {}</strong>',
            obj.amount,
            icon
        )
    amount_display.short_description = 'Сумма'

    def status_badge(self, obj):
        colors = {
            'pending': '#f59e0b',
            'processing': '#3b82f6',
            'success': '#10b981',
            'failed': '#ef4444',
            'cancelled': '#6b7280',
        }
        color = colors.get(obj.status, '#6b7280')

        return format_html(
            '<span style="background-color: {}; color: white; padding: 4px 12px; border-radius: 6px; font-weight: 600; font-size: 12px; text-transform: uppercase;">{}</span>',
            color,
            obj.get_status_display()
        )
    status_badge.short_description = 'Статус'

    def payment_provider(self, obj):
        if obj.payment_method:
            return obj.payment_method.get_provider_display()
        return '-'
    payment_provider.short_description = 'Провайдер'

    def payment_url_link(self, obj):
        if obj.payment_url:
            return format_html(
                '<a href="{}" target="_blank" style="color: #3b82f6; text-decoration: none;">🔗 Открыть ссылку на оплату</a>',
                obj.payment_url
            )
        return '-'
    payment_url_link.short_description = 'Ссылка на оплату'

    actions = ['mark_as_failed', 'mark_as_cancelled', 'resend_access']

    def mark_as_failed(self, request, queryset):
        updated = queryset.filter(status='pending').update(status='failed')
        self.message_user(request, f'Отмечено как ошибочные: {updated} транзакций')
    mark_as_failed.short_description = 'Отметить как ошибочные'

    def mark_as_cancelled(self, request, queryset):
        updated = queryset.filter(status='pending').update(status='cancelled')
        self.message_user(request, f'Отменено: {updated} транзакций')
    mark_as_cancelled.short_description = 'Отменить транзакции'

    def resend_access(self, request, queryset):
        from api.models import UserCourse
        count = 0

        for transaction in queryset.filter(status='success'):
            user_course, created = UserCourse.objects.get_or_create(
                user=transaction.user,
                course=transaction.course,
                defaults={'lesson_numbers': ''}
            )
            if created:
                count += 1

        self.message_user(request, f'Доступ выдан для {count} курсов')
    resend_access.short_description = 'Выдать доступ к курсу'


@admin.register(TransactionLog)
class TransactionLogAdmin(admin.ModelAdmin):
    list_display = ['transaction', 'action', 'old_status', 'new_status', 'created_at']
    list_filter = ['action', 'created_at']
    search_fields = ['transaction__id', 'action']
    readonly_fields = ['transaction', 'action', 'old_status', 'new_status', 'details', 'created_at']
    ordering = ['-created_at']

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
