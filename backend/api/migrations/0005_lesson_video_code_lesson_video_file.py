from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [('api', '0004_remove_usercourse_created_at_and_more')]
    operations = [migrations.AddField(model_name='lesson', name='video_code', field=models.CharField(blank=True, max_length=250, verbose_name='ID видео Kinescope')), migrations.AddField(model_name='lesson', name='video_file', field=models.FileField(blank=True, null=True, upload_to='lessons/videos/'))]
