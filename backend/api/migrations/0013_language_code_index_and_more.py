from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('api', '0012_rename_api_passwor_user_id_8a990f_idx_api_passwor_user_id_8e1682_idx_and_more'),
    ]

    operations = [
        migrations.AlterField(
            model_name='language',
            name='language_code',
            field=models.CharField(blank=True, db_index=True, max_length=300, null=True, verbose_name='Код языка'),
        ),
        migrations.AddIndex(
            model_name='usercourse',
            index=models.Index(fields=['user'], name='api_usercou_user_id_0b8b4f_idx'),
        ),
        migrations.AddIndex(
            model_name='usercourse',
            index=models.Index(fields=['course'], name='api_usercou_course__7b6ed4_idx'),
        ),
        migrations.AddIndex(
            model_name='usercourse',
            index=models.Index(fields=['user', 'course'], name='api_usercou_user_id_8d3f47_idx'),
        ),
        migrations.AddIndex(
            model_name='lesson',
            index=models.Index(fields=['course'], name='api_lesson_course__7fa8f1_idx'),
        ),
        migrations.AddIndex(
            model_name='lesson',
            index=models.Index(fields=['created_at'], name='api_lesson_created_7b0a0d_idx'),
        ),
    ]
