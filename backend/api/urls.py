from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework.routers import DefaultRouter
from .views import *
urlpatterns = [path('login/', TokenObtainPairView.as_view(), name='token_obtain_pair'), path('refresh/', TokenRefreshView.as_view(), name='token_refresh'), path('logout/', logout, name='logout'), path('me/', me, name='me'), path('register/', register, name='register'), path('password-reset/', request_password_reset, name='request_password_reset'), path('password-reset/confirm/', confirm_password_reset, name='confirm_password_reset'), path('bind-telegram/', bind_telegram, name='bind_telegram'), path('api/videos/<str:video_id>/play', get_play_info, name='get_play_info'), path('stream/<str:video_id>/<path:fname>', proxy_stream, name='proxy_stream'), path('create_start_tg_link/', create_start_tg_link, name='create_start_tg_link'), path('my-courses/', MyCoursesView.as_view(), name='my-courses'), path('courses/enroll-free/', enroll_free_course, name='enroll_free_course'), path('change-language/', change_language, name='change_language'), path('change-language-by-id/', change_language_by_id, name='change_language_by_id'), path('maintenance-status/', maintenance_status, name='maintenance_status'), path('telegram/generate-code/', telegram_generate_code, name='telegram_generate_code'), path('telegram/login-with-code/', telegram_login_with_code, name='telegram_login_with_code'), path('telegram/check-code-status/', telegram_check_code_status, name='telegram_check_code_status')]
router = DefaultRouter()
router.register('courses', CourseViewSet, basename='course')
router.register('lessons', LessonViewSet, basename='lesson')
router.register('language', LanguageViewSet, basename='language')
urlpatterns += router.urls
