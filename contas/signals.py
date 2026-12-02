from django.contrib.auth.models import User
from django.db.models.signals import post_migrate, post_save
from django.dispatch import receiver

from .cripto import cifrar, impressao
from .models import PerfilUsuario
from .papeis import remover_tabelas_antigas, tipo_pelas_permissoes, traduzir_permissoes


@receiver(post_save, sender=User)
def criar_ou_sincronizar_perfil(sender, instance, created, raw=False, **kwargs):
    if raw:
        return
    tipo = tipo_pelas_permissoes(instance)
    perfil, criado = PerfilUsuario.objects.get_or_create(usuario=instance, defaults={'tipo_usuario': tipo})
    if not criado and perfil.tipo_usuario != tipo:
        perfil.tipo_usuario = tipo
        perfil.save(update_fields=['tipo_usuario'])
    if instance.email:
        perfil.email_cifrado = cifrar(instance.email)
        perfil.email_busca = impressao(instance.email)
        perfil.save(update_fields=['email_cifrado', 'email_busca'])
        User.objects.filter(pk=instance.pk).update(email='')


@receiver(post_migrate)
def ajustar_permissoes(sender, **kwargs):
    remover_tabelas_antigas()
    traduzir_permissoes()
