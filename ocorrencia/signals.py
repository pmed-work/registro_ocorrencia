from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.mail import EmailMultiAlternatives
from django.conf import settings
import re
from .models import Ocorrencia, EmailNotificacao

def preencher_variaveis(corpo_html, ocorrencia):
    """
    Substitui [[ variavel ]] pelo valor correspondente da ocorrência.
    """
    valores = {
        'id': ocorrencia.id,
        'inicio_evento': ocorrencia.inicio_evento.strftime('%d/%m/%Y %H:%M') if ocorrencia.inicio_evento else '',
        'termino_evento': ocorrencia.termino_evento.strftime('%d/%m/%Y %H:%M') if ocorrencia.termino_evento else '',
        'gestao': str(ocorrencia.gestao) if ocorrencia.gestao else '',
        'local_ocorrencia': str(ocorrencia.local_ocorrencia) if ocorrencia.local_ocorrencia else '',
        'estado': ocorrencia.estado or '',
        'municipio': ocorrencia.municipio or '',
        'endereco': ocorrencia.endereco or '',
        'referencia': ocorrencia.referencia or '',
        'responsabilidade': str(ocorrencia.responsabilidade) if ocorrencia.responsabilidade else '',
        'teor_notificacao': str(ocorrencia.teor_notificacao) if ocorrencia.teor_notificacao else '',
        'tipo_equipamento': str(ocorrencia.tipo_equipamento) if ocorrencia.tipo_equipamento else '',
        'causa_global': str(ocorrencia.causa_global) if ocorrencia.causa_global else '',
        'fator_gerador': str(ocorrencia.fator_gerador) if ocorrencia.fator_gerador else '',
        'causa_raiz': str(ocorrencia.causa_raiz) if ocorrencia.causa_raiz else '',
        'equipamento': ocorrencia.equipamento or '',
        'descricao_ocorrencia': ocorrencia.descricao_ocorrencia or '',
        'observacao_ocorrencia': ocorrencia.observacao_ocorrencia or '',
        'status': ocorrencia.status or '',
    }

    def substituir(match):
        var = match.group(1).strip()
        return str(valores.get(var, f'[{var} não encontrado]'))

    # Substitui as variáveis no HTML
    corpo_renderizado = re.sub(r'\[\[\s*([\w_]+)\s*\]\]', substituir, corpo_html)

    return corpo_renderizado

@receiver(post_save, sender=Ocorrencia)
def enviar_email_automatico_ocorrencia(sender, instance, created, **kwargs):
    if created:
        teor = instance.teor_notificacao
        if teor and teor.envio_automatico:
            lista_emails = [e.email for e in teor.emails.all()]
            if lista_emails:
                corpo_html = preencher_variaveis(teor.corpo_email, instance)
                assunto = f"Notificação: {teor.teor}"
                remetente = getattr(settings, "DEFAULT_FROM_EMAIL", None)

                # Fallback em texto simples (remove tags)
                corpo_texto = re.sub(r'<[^>]+>', '', corpo_html)

                # Envio de e-mail com suporte a HTML
                email = EmailMultiAlternatives(
                    subject=assunto,
                    body=corpo_texto,
                    from_email=remetente,
                    to=lista_emails,
                )
                email.attach_alternative(corpo_html, "text/html")
                email.send(fail_silently=False)

                # Atualiza status da ocorrência para "Enviado"
                Ocorrencia.objects.filter(pk=instance.pk).update(status="Enviado")
