from rest_framework import serializers
from .models import User, Course, Lesson, Language, UserCourse, LessonMaterial, CourseTranslation, LessonTranslation

class LanguageSerializer(serializers.ModelSerializer):

    class Meta:
        model = Language
        fields = ['id', 'language', 'language_code', 'language_ru_version']

class CourseTranslationSerializer(serializers.ModelSerializer):
    language_code = serializers.CharField(source='language.language_code', read_only=True)
    language_name = serializers.CharField(source='language.language', read_only=True)

    class Meta:
        model = CourseTranslation
        fields = ['id', 'language_code', 'language_name', 'title', 'description', 'speaker', 'is_auto_translated', 'translation_quality', 'translated_at']

class LessonTranslationSerializer(serializers.ModelSerializer):
    language_code = serializers.CharField(source='language.language_code', read_only=True)
    language_name = serializers.CharField(source='language.language', read_only=True)

    class Meta:
        model = LessonTranslation
        fields = ['id', 'language_code', 'language_name', 'title', 'description', 'knowledge', 'is_auto_translated', 'translation_quality', 'translated_at']

class CourseSerializer(serializers.ModelSerializer):
    translations = CourseTranslationSerializer(many=True, read_only=True)
    localized_title = serializers.SerializerMethodField()
    localized_description = serializers.SerializerMethodField()
    localized_speaker = serializers.SerializerMethodField()

    class Meta:
        model = Course
        fields = ['id', 'title', 'description', 'photo', 'speaker', 'lessons', 'time_length', 'price', 'created_at', 'translations', 'localized_title', 'localized_description', 'localized_speaker']

    def get_localized_title(self, obj):
        return self._get_localized_field(obj, 'title')

    def get_localized_description(self, obj):
        return self._get_localized_field(obj, 'description')

    def get_localized_speaker(self, obj):
        return self._get_localized_field(obj, 'speaker')

    def _get_localized_field(self, obj, field_name):
        request = self.context.get('request')
        if not request or not hasattr(request, 'user') or (not request.user.is_authenticated):
            return getattr(obj, field_name)
        user = request.user
        if not user.language:
            return getattr(obj, field_name)
        try:
            translation = obj.translations.get(language=user.language)
            return getattr(translation, field_name)
        except CourseTranslation.DoesNotExist:
            return getattr(obj, field_name)

class LessonMaterialSerializer(serializers.ModelSerializer):

    class Meta:
        model = LessonMaterial
        fields = ['id', 'file', 'title', 'created_at']

class LessonSerializer(serializers.ModelSerializer):
    materials = LessonMaterialSerializer(many=True, read_only=True)
    translations = LessonTranslationSerializer(many=True, read_only=True)
    course_title = serializers.CharField(source='course.title', read_only=True)
    course = CourseSerializer()
    localized_title = serializers.SerializerMethodField()
    localized_description = serializers.SerializerMethodField()
    localized_knowledge = serializers.SerializerMethodField()
    localized_video_code = serializers.SerializerMethodField()
    localized_video_file = serializers.SerializerMethodField()

    class Meta:
        model = Lesson
        fields = ['id', 'course', 'course_title', 'title', 'number', 'time_length', 'description', 'knowledge', 'video_code', 'video_file', 'video_code_eng', 'video_file_eng', 'created_at', 'materials', 'translations', 'localized_title', 'localized_description', 'localized_knowledge', 'localized_video_code', 'localized_video_file']

    def get_localized_title(self, obj):
        return self._get_localized_field(obj, 'title')

    def get_localized_description(self, obj):
        return self._get_localized_field(obj, 'description')

    def get_localized_knowledge(self, obj):
        return self._get_localized_field(obj, 'knowledge')

    def get_localized_video_code(self, obj):
        language_code = self._get_user_language_code()
        video_data = obj.get_video_for_language(language_code)
        return video_data.get('video_code', '')

    def get_localized_video_file(self, obj):
        language_code = self._get_user_language_code()
        video_data = obj.get_video_for_language(language_code)
        return video_data.get('video_file')

    def _get_user_language_code(self):
        request = self.context.get('request')
        if not request or not hasattr(request, 'user') or (not request.user.is_authenticated):
            return 'RU'
        user = request.user
        if not user.language:
            return 'RU'
        return user.language.language_code

    def _get_localized_field(self, obj, field_name):
        request = self.context.get('request')
        if not request or not hasattr(request, 'user') or (not request.user.is_authenticated):
            return getattr(obj, field_name)
        user = request.user
        if not user.language:
            return getattr(obj, field_name)
        try:
            translation = obj.translations.get(language=user.language)
            return getattr(translation, field_name)
        except LessonTranslation.DoesNotExist:
            return getattr(obj, field_name)

class UserSerializer(serializers.ModelSerializer):
    language_name = serializers.CharField(source='language.language', read_only=True)
    language_code = serializers.CharField(source='language.language_code', read_only=True)

    class Meta:
        model = User
        fields = ['id', 'telegram_id', 'first_name', 'last_name', 'birth_date', 'gender', 'city', 'country', 'email', 'phone', 'language', 'language_name', 'language_code', 'rewards', 'activity_streak', 'completed_courses', 'completed_challenges', 'messages_count', 'date_joined']
        read_only_fields = ['id', 'date_joined', 'rewards', 'activity_streak', 'completed_courses', 'completed_challenges', 'messages_count']

class UserCourseSerializer(serializers.ModelSerializer):
    course = CourseSerializer(read_only=True)
    user_name = serializers.CharField(source='user.first_name', read_only=True)

    class Meta:
        model = UserCourse
        fields = ['id', 'user', 'user_name', 'course', 'lessons_completed', 'lesson_numbers', 'progress']
        read_only_fields = ['progress']
'     \n\nclass LessonMaterialSerializer(serializers.ModelSerializer):\n    class Meta:\n        model = LessonMaterial\n        fields = ["id", "title", "file", "created_at"]\n\nclass LessonSerializer(serializers.ModelSerializer):\n    materials = LessonMaterialSerializer(many=True, read_only=True)\n    class Meta:\n        model = Lesson\n        fields = ["id", "course", "title", "number", "time_length", "description", "knowledge", "video_code", "video_file", "materials"]\n\n\n        \nclass UserSerializer(serializers.ModelSerializer):\n    language = LanguageSerializer()\n\n    class Meta:\n        model = User\n        fields = [\n            "id", "first_name", "last_name", "birth_date",\n            "gender", "city", "country", "email", "phone", "telegram_id",\n            "rewards", "activity_streak", "completed_courses",\n            "completed_challenges", "messages_count", "date_joined", "language"\n        ]\n        \nclass UserCourseSerializer(serializers.ModelSerializer):\n    course = CourseSerializer()\n\n    class Meta:\n        model = UserCourse\n        fields = ["id", "course", "lessons_completed", "lesson_numbers", "progress"] '
