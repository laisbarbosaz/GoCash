from .models import TentativaAcessoNegado

AREAS_RESTRITAS = ('/admin/', '/logs/')
CAMINHOS_IGNORADOS = ('/admin/login/',)


def ip_da_requisicao(request):
    encaminhado = request.META.get('HTTP_X_FORWARDED_FOR', '')
    ip = encaminhado.split(',')[0].strip() if encaminhado else request.META.get('REMOTE_ADDR', '')
    return ip[:45]


def acesso_foi_negado(request, resposta):
    if not request.user.is_authenticated:
        return False
    if not request.path.startswith(AREAS_RESTRITAS) or request.path.startswith(CAMINHOS_IGNORADOS):
        return False
    if resposta.status_code == 403:
        return True
    return resposta.status_code == 302 and not request.user.is_staff and 'login' in resposta.get('Location', '')


class RegistroDeAcessoNegado:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        resposta = self.get_response(request)
        if acesso_foi_negado(request, resposta):
            TentativaAcessoNegado.objects.create(
                usuario=request.user,
                caminho=request.path[:255],
                ip=ip_da_requisicao(request),
            )
        return resposta
