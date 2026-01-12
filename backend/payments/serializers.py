from rest_framework import serializers
from .models import PaymentMethod, Transaction, TransactionLog
from api.models import Course


class PaymentMethodSerializer(serializers.ModelSerializer):

    class Meta:
        model = PaymentMethod
        fields = [
            'id',
            'name',
            'provider',
            'currency',
            'is_active',
            'icon',
            'description',
            'pay2me_type'
        ]
        read_only_fields = ['id']


class TransactionSerializer(serializers.ModelSerializer):

    user_email = serializers.EmailField(source='user.email', read_only=True)
    course_title = serializers.CharField(source='course.title', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    payment_method_name = serializers.CharField(source='payment_method.name', read_only=True)

    class Meta:
        model = Transaction
        fields = [
            'id',
            'user',
            'user_email',
            'course',
            'course_title',
            'amount',
            'currency',
            'payment_method',
            'payment_method_name',
            'status',
            'status_display',
            'periodicity',
            'contract_id',
            'payment_url',
            'created_at',
            'updated_at',
            'completed_at',
            'error_message'
        ]
        read_only_fields = [
            'id',
            'user',
            'contract_id',
            'payment_url',
            'created_at',
            'updated_at',
            'completed_at'
        ]


class CreatePaymentSerializer(serializers.Serializer):

    course_id = serializers.IntegerField(required=True)
    payment_method_id = serializers.IntegerField(required=True)
    periodicity = serializers.ChoiceField(
        choices=Transaction.PERIODICITY_CHOICES,
        default='ONE_TIME'
    )

    
    utm_source = serializers.CharField(max_length=255, required=False, allow_blank=True)
    utm_medium = serializers.CharField(max_length=255, required=False, allow_blank=True)
    utm_campaign = serializers.CharField(max_length=255, required=False, allow_blank=True)
    utm_term = serializers.CharField(max_length=255, required=False, allow_blank=True)
    utm_content = serializers.CharField(max_length=255, required=False, allow_blank=True)

    def validate_course_id(self, value):
        try:
            Course.objects.get(id=value)
        except Course.DoesNotExist:
            raise serializers.ValidationError("Курс не найден")
        return value

    def validate_payment_method_id(self, value):
        try:
            payment_method = PaymentMethod.objects.get(id=value)
            if not payment_method.is_active:
                raise serializers.ValidationError("Способ оплаты неактивен")
        except PaymentMethod.DoesNotExist:
            raise serializers.ValidationError("Способ оплаты не найден")
        return value


class TransactionListSerializer(serializers.ModelSerializer):

    course_title = serializers.CharField(source='course.title', read_only=True)
    course_photo = serializers.ImageField(source='course.photo', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    payment_method_name = serializers.CharField(source='payment_method.name', read_only=True)

    class Meta:
        model = Transaction
        fields = [
            'id',
            'course_title',
            'course_photo',
            'amount',
            'currency',
            'payment_method_name',
            'status',
            'status_display',
            'created_at',
            'completed_at'
        ]


class TransactionLogSerializer(serializers.ModelSerializer):

    class Meta:
        model = TransactionLog
        fields = ['id', 'action', 'old_status', 'new_status', 'details', 'created_at']
        read_only_fields = fields
