import hashlib
import hmac

from cryptography.fernet import Fernet, MultiFernet
from django.conf import settings
from django.db import migrations


def _fernet():
    chaves = [chave.strip() for chave in settings.EMAIL_CHAVE.split(',') if chave.strip()]
    return MultiFernet([Fernet(chave) for chave in chaves])


def criptografar(apps, schema_editor):
    User = apps.get_model('auth', 'User')
    PerfilUsuario = apps.get_model('contas', 'PerfilUsuario')
    fernet = _fernet()
    for usuario in User.objects.exclude(email=''):
        email = usuario.email.strip().lower()
        perfil, _ = PerfilUsuario.objects.get_or_create(usuario=usuario)
        perfil.email_cifrado = fernet.encrypt(email.encode()).decode()
        perfil.email_busca = hmac.new(settings.EMAIL_CHAVE_BUSCA.encode(), email.encode(), hashlib.sha256).hexdigest()
        perfil.save(update_fields=['email_cifrado', 'email_busca'])
        User.objects.filter(pk=usuario.pk).update(email='')


def descriptografar(apps, schema_editor):
    User = apps.get_model('auth', 'User')
    PerfilUsuario = apps.get_model('contas', 'PerfilUsuario')
    fernet = _fernet()
    for perfil in PerfilUsuario.objects.exclude(email_cifrado=''):
        email = fernet.decrypt(perfil.email_cifrado.encode()).decode()
        User.objects.filter(pk=perfil.usuario_id).update(email=email)
        PerfilUsuario.objects.filter(pk=perfil.pk).update(email_cifrado='', email_busca='')


class Migration(migrations.Migration):

    dependencies = [
        ('contas', '0020_email_criptografado'),
    ]

    operations = [
        migrations.RunPython(criptografar, descriptografar),
    ]
