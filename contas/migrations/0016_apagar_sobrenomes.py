from django.db import migrations


def apagar_sobrenomes(apps, schema_editor):
    User = apps.get_model('auth', 'User')
    User.objects.exclude(last_name='').update(last_name='')


class Migration(migrations.Migration):

    dependencies = [
        ('auth', '0012_alter_user_first_name_max_length'),
        ('contas', '0015_marcar_contas_ja_desativadas'),
    ]

    operations = [
        migrations.RunPython(apagar_sobrenomes, migrations.RunPython.noop),
    ]
