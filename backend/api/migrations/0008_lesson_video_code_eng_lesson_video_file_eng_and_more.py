from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [('api', '0007_alter_course_options_alter_lesson_options_and_more')]
    operations = [migrations.AddField(model_name='lesson', name='video_code_eng', field=models.CharField(blank=True, max_length=250, verbose_name='ID видео Kinescope (EN)')), migrations.AddField(model_name='lesson', name='video_file_eng', field=models.FileField(blank=True, null=True, upload_to='lessons/videos/', verbose_name='Видео файл (EN)')), migrations.AlterField(model_name='lesson', name='video_code', field=models.CharField(blank=True, max_length=250, verbose_name='ID видео Kinescope (RU)')), migrations.AlterField(model_name='lesson', name='video_file', field=models.FileField(blank=True, null=True, upload_to='lessons/videos/', verbose_name='Видео файл (RU)'))]
