from uuid import uuid4

from django.db import migrations


def preencher_uuid(apps, schema_editor):
    PerfilUsuario = apps.get_model('contas', 'PerfilUsuario')
    for perfil in PerfilUsuario.objects.filter(uuid__isnull=True):
        perfil.uuid = uuid4()
        perfil.save(update_fields=['uuid'])


class Migration(migrations.Migration):

    dependencies = [
        ('contas', '0017_perfilusuario_uuid'),
    ]

    operations = [
        migrations.RunPython(preencher_uuid, migrations.RunPython.noop),
    ]
