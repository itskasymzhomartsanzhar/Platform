import django.db.models.deletion
from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [('api', '0005_lesson_video_code_lesson_video_file')]
    operations = [migrations.CreateModel(name='Language', fields=[('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')), ('language', models.CharField(blank=True, max_length=300, null=True, verbose_name='Название на языке')), ('language_code', models.CharField(blank=True, max_length=300, null=True, verbose_name='Код языка')), ('language_ru_version', models.CharField(blank=True, max_length=300, null=True, verbose_name='Название на русском'))], options={'verbose_name': 'Язык', 'verbose_name_plural': 'Языки'}), migrations.AddField(model_name='user', name='language', field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='users', to='api.language'))]
