from django.db import migrations

class Migration(migrations.Migration):
    dependencies = [('api', '0011_passwordresettoken')]
    operations = [migrations.RenameIndex(model_name='passwordresettoken', new_name='api_passwor_user_id_8e1682_idx', old_name='api_passwor_user_id_8a990f_idx'), migrations.RenameIndex(model_name='passwordresettoken', new_name='api_passwor_token_h_f1d82d_idx', old_name='api_passwor_token_h_4a0c58_idx')]
