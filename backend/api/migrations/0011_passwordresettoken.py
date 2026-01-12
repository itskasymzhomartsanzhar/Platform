from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    dependencies = [('api', '0010_telegramauthcode')]
    operations = [migrations.CreateModel(name='PasswordResetToken', fields=[('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')), ('token_hash', models.CharField(max_length=64, unique=True)), ('created_at', models.DateTimeField(auto_now_add=True)), ('expires_at', models.DateTimeField()), ('used_at', models.DateTimeField(blank=True, null=True)), ('ip_address', models.GenericIPAddressField(blank=True, null=True)), ('user_agent', models.TextField(blank=True)), ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='password_reset_tokens', to='api.user'))], options={'verbose_name': 'Токен сброса пароля', 'verbose_name_plural': 'Токены сброса пароля'}), migrations.AddIndex(model_name='passwordresettoken', index=models.Index(fields=['user', 'expires_at'], name='api_passwor_user_id_8a990f_idx')), migrations.AddIndex(model_name='passwordresettoken', index=models.Index(fields=['token_hash'], name='api_passwor_token_h_4a0c58_idx'))]
