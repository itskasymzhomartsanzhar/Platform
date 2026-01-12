import requests
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Lesson
KINESCOPE_API_KEY = '58210035-ec6a-435d-ab76-87d1c69ad27e'
KINESCOPE_UPLOAD_URL = 'https://uploader.kinescope.io/v2/video'

def safe_header_value(value: str) -> str:
    if not value:
        return ''
    import urllib.parse
    return urllib.parse.quote(value, safe='')

def upload_single_video(instance, video_file_field, video_code_field, lang_label):
    video_file = getattr(instance, video_file_field, None)
    video_code = getattr(instance, video_code_field, None)
    if not video_file:
        return
    if video_code:
        print(f'[Kinescope {lang_label}] ▶ Видео уже загружено: {video_code}')
        return
    headers = {'Authorization': f'Bearer {KINESCOPE_API_KEY}', 'X-Video-Title': safe_header_value(f"{instance.title or 'New video'} ({lang_label})"), 'X-Parent-ID': '4848c852-2b01-4965-8632-e59bed3280a4', 'X-Video-Description': safe_header_value(instance.description or ''), 'Content-Type': 'video/mp4'}
    try:
        with video_file.open('rb') as f:
            response = requests.post(KINESCOPE_UPLOAD_URL, headers=headers, data=f, timeout=None)
        print(f'[Kinescope {lang_label}] HTTP {response.status_code}')
        if response.status_code in (200, 201):
            data = response.json().get('data', {})
            video_id = data.get('id') or data.get('video_id')
            if video_id:
                setattr(instance, video_code_field, video_id)
                instance.save(update_fields=[video_code_field])
                print(f'[Kinescope {lang_label}] ✅ Видео успешно загружено! ID: {video_id}')
            else:
                print(f'[Kinescope {lang_label}] ⚠️ Видео загружено, но ID не найден: {response.text}')
        else:
            print(f'[Kinescope {lang_label}] ❌ Ошибка загрузки: {response.status_code}, {response.text}')
    except requests.RequestException as e:
        print(f'[Kinescope {lang_label}] ❌ Ошибка HTTP: {e}')
    except Exception as e:
        print(f'[Kinescope {lang_label}] ⚠️ Непредвиденная ошибка: {e}')

@receiver(post_save, sender=Lesson)
def upload_video_to_kinescope(sender, instance, created, **kwargs):
    upload_single_video(instance, 'video_file', 'video_code', 'RU')
    upload_single_video(instance, 'video_file_eng', 'video_code_eng', 'EN')
