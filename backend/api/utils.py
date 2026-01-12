import logging
import time
from typing import Optional, Dict
from django.db import transaction
logger = logging.getLogger(__name__)
LANGUAGE_CODE_MAP = {'RU': 'ru', 'EN': 'en', 'ES': 'es', 'FR': 'fr', 'DE': 'de', 'IT': 'it', 'PT': 'pt', 'ZH': 'zh-cn', 'CN': 'zh-cn', 'JA': 'ja', 'JP': 'ja', 'KO': 'ko', 'KR': 'ko', 'AR': 'ar', 'TR': 'tr', 'PL': 'pl', 'UK': 'uk', 'UA': 'uk', 'VI': 'vi', 'TH': 'th', 'NL': 'nl', 'SV': 'sv', 'CS': 'cs', 'HU': 'hu', 'RO': 'ro', 'ID': 'id', 'HI': 'hi'}

def get_google_lang_code(language_code: str) -> str:
    code = language_code.upper()
    return LANGUAGE_CODE_MAP.get(code, code.lower())

def translate_text(text: str, target_language_code: str, source_language: str='ru') -> Optional[str]:
    if not text or not text.strip():
        return ''
    try:
        from googletrans import Translator
        translator = Translator()
        target_lang = get_google_lang_code(target_language_code)
        time.sleep(0.3)
        translation = translator.translate(text, src=source_language, dest=target_lang)
        return translation.text
    except Exception as e:
        logger.error(f"Translation error for '{target_language_code}': {e}")
        return None

def check_if_text_changed(instance, field_names: list) -> bool:
    if not instance.pk:
        return True
    try:
        model_class = instance.__class__
        old_instance = model_class.objects.get(pk=instance.pk)
        for field_name in field_names:
            old_value = getattr(old_instance, field_name, '')
            new_value = getattr(instance, field_name, '')
            if old_value != new_value:
                logger.info(f"{model_class.__name__} {instance.pk}: field '{field_name}' changed")
                return True
        return False
    except model_class.DoesNotExist:
        return True

@transaction.atomic
def translate_course_to_language(course, language) -> bool:
    from .models import CourseTranslation, TranslationLog
    log = TranslationLog.objects.create(content_type='course', object_id=course.id, language_code=language.language_code, status='started')
    try:
        translated_title = translate_text(text=course.title, target_language_code=language.language_code)
        if translated_title is None:
            raise Exception('Failed to translate title')
        translated_description = translate_text(text=course.description or '', target_language_code=language.language_code)
        if translated_description is None:
            raise Exception('Failed to translate description')
        translated_speaker = translate_text(text=course.speaker or '', target_language_code=language.language_code)
        translation, created = CourseTranslation.objects.update_or_create(course=course, language=language, defaults={'title': translated_title, 'description': translated_description, 'speaker': translated_speaker if translated_speaker else course.speaker, 'is_auto_translated': True, 'translation_quality': 'completed'})
        log.status = 'completed'
        log.save()
        action = 'created' if created else 'updated'
        logger.info(f'Course {course.id} translation {action} for {language.language_code}')
        return True
    except Exception as e:
        log.status = 'failed'
        log.error_message = str(e)
        log.save()
        logger.error(f'Failed to translate course {course.id} to {language.language_code}: {e}')
        return False

def translate_course_to_all_languages(course) -> Dict[str, bool]:
    from .models import Language
    results = {}
    languages = Language.objects.all()
    for language in languages:
        success = translate_course_to_language(course, language)
        results[language.language_code] = success
    success_count = sum((1 for v in results.values() if v))
    logger.info(f'Course {course.id} translated to {success_count}/{len(results)} languages')
    return results

def translate_course_on_save(course, is_new: bool, text_changed: Optional[bool]=None):
    if hasattr(course, '_translating'):
        return
    if hasattr(course, '_skip_translation') and course._skip_translation:
        logger.info(f'Course {course.id}: translation skipped by _skip_translation flag')
        return
    if is_new:
        should_translate = True
        logger.info(f'New course {course.id} created, will translate')
    else:
        if text_changed is None:
            should_translate = check_if_text_changed(course, ['title', 'description', 'speaker'])
        else:
            should_translate = text_changed
        if not should_translate:
            logger.info(f'Course {course.id} text fields not changed, skipping translation')
            return
    course._translating = True
    try:
        translate_course_to_all_languages(course)
    finally:
        if hasattr(course, '_translating'):
            delattr(course, '_translating')

@transaction.atomic
def translate_lesson_to_language(lesson, language) -> bool:
    from .models import LessonTranslation, TranslationLog
    log = TranslationLog.objects.create(content_type='lesson', object_id=lesson.id, language_code=language.language_code, status='started')
    try:
        translated_title = translate_text(text=lesson.title, target_language_code=language.language_code)
        if translated_title is None:
            raise Exception('Failed to translate title')
        translated_description = translate_text(text=lesson.description or '', target_language_code=language.language_code)
        if translated_description is None:
            raise Exception('Failed to translate description')
        translated_knowledge = translate_text(text=lesson.knowledge or '', target_language_code=language.language_code)
        if translated_knowledge is None:
            raise Exception('Failed to translate knowledge')
        translation, created = LessonTranslation.objects.update_or_create(lesson=lesson, language=language, defaults={'title': translated_title, 'description': translated_description, 'knowledge': translated_knowledge, 'is_auto_translated': True, 'translation_quality': 'completed'})
        log.status = 'completed'
        log.save()
        action = 'created' if created else 'updated'
        logger.info(f'Lesson {lesson.id} translation {action} for {language.language_code}')
        return True
    except Exception as e:
        log.status = 'failed'
        log.error_message = str(e)
        log.save()
        logger.error(f'Failed to translate lesson {lesson.id} to {language.language_code}: {e}')
        return False

def translate_lesson_to_all_languages(lesson) -> Dict[str, bool]:
    from .models import Language
    results = {}
    languages = Language.objects.all()
    for language in languages:
        success = translate_lesson_to_language(lesson, language)
        results[language.language_code] = success
    success_count = sum((1 for v in results.values() if v))
    logger.info(f'Lesson {lesson.id} translated to {success_count}/{len(results)} languages')
    return results

def translate_lesson_on_save(lesson, is_new: bool, text_changed: Optional[bool]=None):
    if hasattr(lesson, '_translating'):
        return
    if hasattr(lesson, '_skip_translation') and lesson._skip_translation:
        logger.info(f'Lesson {lesson.id}: translation skipped by _skip_translation flag')
        return
    if is_new:
        should_translate = True
        logger.info(f'New lesson {lesson.id} created, will translate')
    else:
        if text_changed is None:
            should_translate = check_if_text_changed(lesson, ['title', 'description', 'knowledge'])
        else:
            should_translate = text_changed
        if not should_translate:
            logger.info(f'Lesson {lesson.id} text fields not changed, skipping translation')
            return
    lesson._translating = True
    try:
        translate_lesson_to_all_languages(lesson)
    finally:
        if hasattr(lesson, '_translating'):
            delattr(lesson, '_translating')

def get_course_translation(course, language_code: str) -> Optional[Dict[str, str]]:
    from .models import Language, CourseTranslation
    try:
        language = Language.objects.get(language_code=language_code)
        translation = CourseTranslation.objects.get(course=course, language=language)
        return {'title': translation.title, 'description': translation.description, 'speaker': translation.speaker}
    except (Language.DoesNotExist, CourseTranslation.DoesNotExist):
        return None

def get_lesson_translation(lesson, language_code: str) -> Optional[Dict[str, str]]:
    from .models import Language, LessonTranslation
    try:
        language = Language.objects.get(language_code=language_code)
        translation = LessonTranslation.objects.get(lesson=lesson, language=language)
        return {'title': translation.title, 'description': translation.description, 'knowledge': translation.knowledge}
    except (Language.DoesNotExist, LessonTranslation.DoesNotExist):
        return None

def translate_all_courses() -> Dict[str, int]:
    from .models import Course
    courses = Course.objects.all()
    total = courses.count()
    success = 0
    failed = 0
    logger.info(f'Starting translation of {total} courses')
    for course in courses:
        results = translate_course_to_all_languages(course)
        if all(results.values()):
            success += 1
        else:
            failed += 1
    logger.info(f'Finished translating courses: {success} success, {failed} failed')
    return {'total': total, 'success': success, 'failed': failed}

def translate_all_lessons() -> Dict[str, int]:
    from .models import Lesson
    lessons = Lesson.objects.all()
    total = lessons.count()
    success = 0
    failed = 0
    logger.info(f'Starting translation of {total} lessons')
    for lesson in lessons:
        results = translate_lesson_to_all_languages(lesson)
        if all(results.values()):
            success += 1
        else:
            failed += 1
    logger.info(f'Finished translating lessons: {success} success, {failed} failed')
    return {'total': total, 'success': success, 'failed': failed}
