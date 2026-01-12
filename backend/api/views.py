from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework import status, viewsets, generics, permissions
from .serializers import UserSerializer, CourseSerializer, UserCourseSerializer, LessonSerializer, LanguageSerializer
from .models import User, Course, UserCourse, Lesson, Language, MaintenanceMode, PasswordResetToken
from asgiref.sync import sync_to_async, async_to_sync
from aiogram.utils.deep_linking import create_start_link
from aiogram import Bot
from aiogram.client.bot import DefaultBotProperties
from aiogram.enums import ParseMode
from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.cache import cache
import hashlib

class MyCoursesView(generics.ListAPIView):
    serializer_class = UserCourseSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return UserCourse.objects.filter(user=self.request.user)

class LanguageViewSet(viewsets.ModelViewSet):
    queryset = Language.objects.all()
    serializer_class = LanguageSerializer

    def list(self, request, *args, **kwargs):
        cache_key = 'languages:list'
        cached = cache.get(cache_key)
        if cached is not None:
            return Response(cached)
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        cache.set(cache_key, serializer.data, 300)
        return Response(serializer.data)

class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer

    def list(self, request, *args, **kwargs):
        language_code = 'anon'
        if request.user.is_authenticated and request.user.language:
            language_code = request.user.language.language_code.upper()
        cache_key = f'courses:list:{language_code}'
        cached = cache.get(cache_key)
        if cached is not None:
            return Response(cached)
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        cache.set(cache_key, serializer.data, 300)
        return Response(serializer.data)

class LessonViewSet(viewsets.ModelViewSet):
    queryset = Lesson.objects.all().select_related('course').prefetch_related('materials')
    serializer_class = LessonSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        course = self.request.query_params.get('course')
        number = self.request.query_params.get('number')
        if course:
            queryset = queryset.filter(course_id=course)
        if number:
            queryset = queryset.filter(number=number)
        return queryset

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def enroll_free_course(request):
    course_id = request.data.get('course_id')
    if not course_id:
        return Response({'error': 'course_id is required'}, status=status.HTTP_400_BAD_REQUEST)
    try:
        course = Course.objects.get(id=course_id)
    except Course.DoesNotExist:
        return Response({'error': f"Course with id '{course_id}' not found"}, status=status.HTTP_404_NOT_FOUND)
    if course.price and course.price > 0:
        return Response({'error': 'Course is not free'}, status=status.HTTP_400_BAD_REQUEST)
    user_course, created = UserCourse.objects.get_or_create(user=request.user, course=course)
    serializer = UserCourseSerializer(user_course)
    return Response({'message': 'Course access granted', 'created': created, 'user_course': serializer.data}, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)

@api_view(['GET', 'PATCH', 'PUT'])
@permission_classes([IsAuthenticated])
def me(request):
    if request.method == 'GET':
        serializer = UserSerializer(request.user)
        return Response(serializer.data)
    user = request.user
    serializer = UserSerializer(user, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['PATCH', 'PUT'])
@permission_classes([IsAuthenticated])
def change_language(request):
    language_code = request.data.get('language_code')
    if not language_code:
        return Response({'error': 'language_code is required'}, status=status.HTTP_400_BAD_REQUEST)
    try:
        language = Language.objects.get(language_code=language_code.upper())
    except Language.DoesNotExist:
        return Response({'error': f"Language with code '{language_code}' not found"}, status=status.HTTP_404_NOT_FOUND)
    user = request.user
    user.language = language
    user.save()
    serializer = UserSerializer(user)
    return Response({'message': 'Language changed successfully', 'user': serializer.data}, status=status.HTTP_200_OK)

@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def change_language_by_id(request):
    language_id = request.data.get('language_id')
    if not language_id:
        return Response({'error': 'language_id is required'}, status=status.HTTP_400_BAD_REQUEST)
    try:
        language = Language.objects.get(id=language_id)
    except Language.DoesNotExist:
        return Response({'error': f"Language with id '{language_id}' not found"}, status=status.HTTP_404_NOT_FOUND)
    user = request.user
    user.language = language
    user.save()
    serializer = UserSerializer(user)
    return Response({'message': 'Language changed successfully', 'user': serializer.data}, status=status.HTTP_200_OK)

@api_view(['POST'])
@permission_classes([AllowAny])
def request_password_reset(request):
    email = request.data.get('email')
    if not email:
        return Response({'error': 'email is required'}, status=status.HTTP_400_BAD_REQUEST)
    user = User.objects.filter(email__iexact=email).first()
    if user and user.email:
        raw_token = PasswordResetToken.generate_for_user(user=user, ttl_hours=settings.PASSWORD_RESET_TOKEN_TTL_HOURS, ip_address=request.META.get('REMOTE_ADDR'), user_agent=request.META.get('HTTP_USER_AGENT', ''))
        lang_code = (user.language.language_code if user.language else 'RU').upper()
        reset_link = f'{settings.FRONTEND_URL}/reset-password?token={raw_token}&lang={lang_code}'
        subject = 'Password reset'
        if lang_code == 'RU':
            subject = 'Сброс пароля'
        message = f"Use this link to reset your password:\n{reset_link}\n\nIf you didn't request a password reset, you can ignore this email."
        if lang_code == 'RU':
            message = f'Используйте эту ссылку для сброса пароля:\n{reset_link}\n\nЕсли вы не запрашивали сброс пароля, просто проигнорируйте это письмо.'
        send_mail(subject=subject, message=message, from_email=settings.DEFAULT_FROM_EMAIL, recipient_list=[user.email], fail_silently=True)
    return Response({'message': 'If the email exists, a reset link was sent.'}, status=status.HTTP_200_OK)

@api_view(['POST'])
@permission_classes([AllowAny])
def confirm_password_reset(request):
    token = request.data.get('token')
    password = request.data.get('password')
    password_confirm = request.data.get('password_confirm')
    if not token or not password or (not password_confirm):
        return Response({'error': 'token, password and password_confirm are required'}, status=status.HTTP_400_BAD_REQUEST)
    if password != password_confirm:
        return Response({'error': 'passwords_do_not_match'}, status=status.HTTP_400_BAD_REQUEST)
    token_hash = hashlib.sha256(token.encode('utf-8')).hexdigest()
    reset_token = PasswordResetToken.objects.filter(token_hash=token_hash, used_at__isnull=True, expires_at__gt=timezone.now()).select_related('user').first()
    if not reset_token:
        return Response({'error': 'invalid_or_expired_token'}, status=status.HTTP_400_BAD_REQUEST)
    user = reset_token.user
    try:
        validate_password(password, user=user)
    except ValidationError as exc:
        return Response({'error': 'invalid_password', 'details': exc.messages}, status=status.HTTP_400_BAD_REQUEST)
    user.set_password(password)
    user.save()
    reset_token.used_at = timezone.now()
    reset_token.save(update_fields=['used_at'])
    return Response({'message': 'password_updated'}, status=status.HTTP_200_OK)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def bind_telegram(request):
    tg_id = request.data.get('telegram_id')
    request.user.telegram_id = tg_id
    request.user.save()
    return Response({'status': 'ok', 'telegram_id': tg_id})

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout(request):
    try:
        refresh_token = request.data['refresh']
        token = RefreshToken(refresh_token)
        token.blacklist()
        return Response({'detail': 'Successfully logged out.'}, status=status.HTTP_205_RESET_CONTENT)
    except Exception:
        return Response({'detail': 'Invalid token.'}, status=status.HTTP_400_BAD_REQUEST)
import os
import requests
from django.conf import settings
from django.http import JsonResponse, HttpResponseForbidden, StreamingHttpResponse, HttpResponse
from django.views.decorators.http import require_GET
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
KINESCOPE_API_BASE = 'https://api.kinescope.com'

@login_required
@require_GET
def get_play_info(request, video_id):
    user = request.user
    if not user_has_access(user, video_id):
        return HttpResponseForbidden('no access')
    return JsonResponse({'use_proxy': True, 'stream_proxy': f'/stream/{video_id}/playlist.m3u8', 'watermark_text': f'{user.email} • ID:{user.id}'})

def user_has_access(user, video_id):
    return True

@require_GET
def proxy_stream(request, video_id, fname):
    if not request.user.is_authenticated:
        return HttpResponseForbidden('auth required')
    if not user_has_access(request.user, video_id):
        return HttpResponseForbidden('no access')
    headers = {'Authorization': f'Bearer {settings.KINESCOPE_TOKEN}'}
    remote_base = f'{KINESCOPE_API_BASE}/videos/{video_id}/files'
    r = requests.get(remote_base, headers=headers, timeout=10)
    if r.status_code != 200:
        return JsonResponse({'error': 'upstream error', 'status': r.status_code}, status=502)
    files = r.json()
    hls_url = None
    for f in files.get('items', files if isinstance(files, list) else []):
        url = f.get('url') or f.get('playback_url') or f.get('link')
        mime = f.get('type') or f.get('mime')
        if url and (fname.endswith('.m3u8') and url.endswith('.m3u8')):
            hls_url = url
            break
        if url and '.m3u8' in url:
            hls_url = url
            break
    if not hls_url:
        for f in files.get('items', []) if isinstance(files, dict) else files:
            url = f.get('url') or f.get('link')
            if url:
                hls_url = url
                break
    if not hls_url:
        return JsonResponse({'error': 'no hls url found'}, status=502)
    upstream = requests.get(hls_url, headers=headers, stream=True, timeout=20)
    if upstream.status_code != 200:
        return JsonResponse({'error': 'unable to fetch hls', 'status': upstream.status_code}, status=502)
    resp = StreamingHttpResponse(upstream.iter_content(chunk_size=8192), status=upstream.status_code)
    if 'content-type' in upstream.headers:
        resp['Content-Type'] = upstream.headers['content-type']
    resp['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    return resp
bot = Bot('7571723884:AAFuR1ct1yD23J3D5XOSxA5T9dv6dRDjr9M', default=DefaultBotProperties(parse_mode=ParseMode.HTML))

@async_to_sync
async def create_link():
    return await create_start_link(bot, f'createweb', encode=True)

@api_view(['POST'])
def create_start_tg_link(request):
    link = create_link()
    return Response({'status': 'ok', 'link': link})

@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    from .models import TelegramAuthCode
    from django.utils import timezone
    email = request.data.get('email')
    password = request.data.get('password')
    code = request.data.get('code')
    name = request.data.get('name', '')
    gender = request.data.get('gender', '')
    city = request.data.get('city', '')
    country = request.data.get('country', '')
    phone = request.data.get('phone', '')
    language_id = request.data.get('language_id')
    if not (email and password and code):
        return Response({'detail': 'Все поля обязательны'}, status=400)
    try:
        auth_code = TelegramAuthCode.objects.get(code=code)
    except TelegramAuthCode.DoesNotExist:
        return Response({'detail': 'Неверный код из Telegram'}, status=400)
    if not auth_code.is_valid():
        if auth_code.is_used:
            return Response({'detail': 'Код уже использован'}, status=400)
        else:
            return Response({'detail': 'Код истёк. Получите новый код'}, status=400)
    language = None
    if language_id:
        try:
            language = Language.objects.get(id=language_id)
        except Language.DoesNotExist:
            pass
    if not language:
        language = Language.objects.filter(language_code='RU').first()
        if not language:
            language = Language.objects.first()
    if not language:
        
        return Response({'detail': 'Ошибка: в системе не настроены языки. Обратитесь к администратору.'}, status=500)
    try:
        user = User.objects.create_user(email=email, password=password, first_name=name, last_name='', gender=gender.get('value', '') if isinstance(gender, dict) else gender, city=city, country=country, phone=phone, telegram_id=auth_code.telegram_id, language=language)
        ip_address = request.META.get('HTTP_X_FORWARDED_FOR', '').split(',')[0] or request.META.get('REMOTE_ADDR', '')
        user_agent = request.META.get('HTTP_USER_AGENT', '')
        auth_code.mark_as_used(ip_address=ip_address, user_agent=user_agent)
        auth_code.user = user
        auth_code.save()
    except IntegrityError as e:
        if 'email' in str(e).lower():
            return Response({'detail': 'Пользователь с таким email уже существует'}, status=400)
        elif 'telegram_id' in str(e).lower():
            return Response({'detail': 'Этот Telegram аккаунт уже привязан к другому пользователю'}, status=400)
        return Response({'detail': 'Ошибка при создании пользователя'}, status=400)
    except ValueError as e:
        import traceback
        traceback.print_exc()
        return Response({'detail': f'Ошибка валидации данных: {str(e)}'}, status=400)
    except Exception as e:
        import traceback
        traceback.print_exc()
        return Response({'detail': 'Внутренняя ошибка сервера'}, status=500)
    return Response({'status': 'ok', 'message': 'Регистрация успешна. Telegram аккаунт привязан.'}, status=201)

@api_view(['GET'])
@permission_classes([AllowAny])
def maintenance_status(request):
    maintenance = MaintenanceMode.load()
    is_superuser = request.user.is_authenticated and request.user.is_superuser
    user_language = 'ru'
    if request.user.is_authenticated and hasattr(request.user, 'language') and request.user.language:
        user_language = request.user.language.language_code.lower()
    cache_key = f'maintenance_status:{user_language}:{int(is_superuser)}'
    cached = cache.get(cache_key)
    if cached is not None:
        return Response(cached)
    if user_language == 'ru':
        message = maintenance.message_ru
    else:
        message = maintenance.message_en
    data = {'is_enabled': maintenance.is_enabled, 'message': message, 'is_superuser': is_superuser}
    cache.set(cache_key, data, 60)
    return Response(data)

@api_view(['POST'])
@permission_classes([AllowAny])
def telegram_generate_code(request):
    from .models import TelegramAuthCode
    from datetime import timedelta
    import random
    import string
    telegram_id = request.data.get('telegram_id')
    if not telegram_id:
        return Response({'error': 'telegram_id is required'}, status=status.HTTP_400_BAD_REQUEST)
    try:
        telegram_id = int(telegram_id)
    except (ValueError, TypeError):
        return Response({'error': 'telegram_id must be a number'}, status=status.HTTP_400_BAD_REQUEST)
    try:
        user = User.objects.get(telegram_id=telegram_id)
    except User.DoesNotExist:
        return Response({'error': 'User with this telegram_id not found'}, status=status.HTTP_404_NOT_FOUND)
    TelegramAuthCode.objects.filter(telegram_id=telegram_id, is_used=False).update(is_used=True)
    while True:
        code = ''.join(random.choices(string.digits, k=6))
        if not TelegramAuthCode.objects.filter(code=code, is_used=False).exists():
            break
    from django.utils import timezone
    auth_code = TelegramAuthCode.objects.create(telegram_id=telegram_id, code=code, user=user, expires_at=timezone.now() + timedelta(minutes=5))
    return Response({'success': True, 'code': code, 'expires_at': auth_code.expires_at, 'user': {'id': user.id, 'first_name': user.first_name, 'last_name': user.last_name, 'email': user.email}}, status=status.HTTP_201_CREATED)

@api_view(['POST'])
@permission_classes([AllowAny])
def telegram_login_with_code(request):
    from .models import TelegramAuthCode
    code = request.data.get('code')
    if not code:
        return Response({'error': 'code is required'}, status=status.HTTP_400_BAD_REQUEST)
    ip_address = request.META.get('HTTP_X_FORWARDED_FOR')
    if ip_address:
        ip_address = ip_address.split(',')[0]
    else:
        ip_address = request.META.get('REMOTE_ADDR')
    user_agent = request.META.get('HTTP_USER_AGENT', '')
    try:
        auth_code = TelegramAuthCode.objects.get(code=code)
    except TelegramAuthCode.DoesNotExist:
        return Response({'error': 'Invalid code'}, status=status.HTTP_404_NOT_FOUND)
    if not auth_code.is_valid():
        if auth_code.is_used:
            return Response({'error': 'Code already used'}, status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response({'error': 'Code expired'}, status=status.HTTP_400_BAD_REQUEST)
    user = auth_code.user
    if not user:
        try:
            user = User.objects.get(telegram_id=auth_code.telegram_id)
            auth_code.user = user
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
    auth_code.mark_as_used(ip_address=ip_address, user_agent=user_agent)
    refresh = RefreshToken.for_user(user)
    user_serializer = UserSerializer(user)
    return Response({'success': True, 'message': 'Login successful', 'tokens': {'refresh': str(refresh), 'access': str(refresh.access_token)}, 'user': user_serializer.data}, status=status.HTTP_200_OK)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def telegram_check_code_status(request):
    from .models import TelegramAuthCode
    if not request.user.telegram_id:
        return Response({'error': 'User has no telegram_id'}, status=status.HTTP_400_BAD_REQUEST)
    last_code = TelegramAuthCode.objects.filter(telegram_id=request.user.telegram_id).order_by('-created_at').first()
    if not last_code:
        return Response({'has_code': False, 'message': 'No codes generated'})
    return Response({'has_code': True, 'code': last_code.code if not last_code.is_used else None, 'is_used': last_code.is_used, 'is_valid': last_code.is_valid(), 'created_at': last_code.created_at, 'expires_at': last_code.expires_at, 'used_at': last_code.used_at})
