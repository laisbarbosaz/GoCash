import random
from datetime import timedelta
from uuid import uuid4

from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

from .cripto import decifrar


def nome_e_usuario(usuario):
    nome = usuario.first_name.strip()
    return f"{nome} ({usuario.username})" if nome else usuario.username


class PerfilUsuario(models.Model):
    ALUNO = 'aluno'
    ADMINISTRADOR = 'administrador'
    TIPO_USUARIO_CHOICES = [
        (ALUNO, 'Aluno'),
        (ADMINISTRADOR, 'Administrador'),
    ]

    usuario = models.OneToOneField(User, on_delete=models.CASCADE, related_name='perfil')
    uuid = models.UUIDField('Identificador público', default=uuid4, unique=True, editable=False)
    email_cifrado = models.TextField('E-mail criptografado', blank=True, default='', editable=False)
    email_busca = models.CharField('Impressão do e-mail', max_length=64, blank=True, default='', editable=False)
    tipo_usuario = models.CharField('Perfil', max_length=15, choices=TIPO_USUARIO_CHOICES, default=ALUNO)
    administrador_principal = models.BooleanField('Administrador principal', default=False)
    aparecer_no_ranking = models.BooleanField('Aparecer no ranking', default=False)
    desativada_em = models.DateTimeField('Desativada em', null=True, blank=True)
    aceitou_termos = models.BooleanField(default=False)
    data_aceite_termos = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['administrador_principal'],
                condition=models.Q(administrador_principal=True),
                name='apenas_um_administrador_principal',
            ),
            models.UniqueConstraint(
                fields=['email_busca'],
                condition=~models.Q(email_busca=''),
                name='email_unico_por_impressao',
            ),
        ]

    @property
    def email(self):
        return decifrar(self.email_cifrado)

    def registrar_aceite(self):
        self.aceitou_termos = True
        self.data_aceite_termos = timezone.now()
        self.save()

    def __str__(self):
        return f"{self.usuario.username} ({self.get_tipo_usuario_display()})"


class CodigoVerificacao(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='codigos_verificacao')
    codigo = models.CharField(max_length=6)
    criado_em = models.DateTimeField(auto_now_add=True)
    usado = models.BooleanField(default=False)

    MINUTOS_VALIDADE = 5

    def esta_valido(self):
        expira_em = self.criado_em + timedelta(minutes=self.MINUTOS_VALIDADE)
        return (not self.usado) and timezone.now() <= expira_em

    @staticmethod
    def gerar_codigo():
        return f"{random.randint(0, 999999):06d}"

    def __str__(self):
        return f"{self.usuario.username} - {self.codigo}"


class ConfiguracaoSite(models.Model):
    exigir_mfa = models.BooleanField(
        'Exigir código por e-mail no login',
        default=True,
        help_text='Quando desligado, todos os usuários entram só com usuário e senha.',
    )
    atualizada_em = models.DateTimeField('Última alteração', auto_now=True)
    atualizada_por = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='+',
        verbose_name='Alterada por',
    )

    class Meta:
        verbose_name = 'Configuração do site'
        verbose_name_plural = 'Configurações do site'

    def __str__(self):
        return 'Configurações do site'

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def atual(cls):
        configuracao, _ = cls.objects.get_or_create(pk=1)
        return configuracao


class TentativaAcessoNegado(models.Model):
    usuario = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='tentativas_de_acesso',
        verbose_name='Usuário',
    )
    caminho = models.CharField('Endereço', max_length=255)
    ip = models.CharField('IP', max_length=45, blank=True)
    ocorrida_em = models.DateTimeField('Quando', auto_now_add=True)

    class Meta:
        verbose_name = 'Tentativa de acesso negado'
        verbose_name_plural = 'Tentativas de acesso negado'
        ordering = ['-ocorrida_em']

    def __str__(self):
        return f"{self.usuario} - {self.caminho}"
