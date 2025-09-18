from django.db import models

# Create your models here.
class Ocorrencia(models.Model):
    id = models.AutoField(primary_key=True, auto_created=True)
    inicio_evento = models.DateTimeField()
    termino_evento = models.DateTimeField(null=True, blank=True)
    gestao = models.ForeignKey(
        "Gestao", on_delete=models.PROTECT, related_name="ocorrencias_gestao",
    )
    local_ocorrencia = models.ForeignKey(
        "LocalOcorrencia", on_delete=models.PROTECT, related_name="ocorrencias_local",
    )
    estado = models.CharField(max_length=2)
    municipio = models.CharField(max_length=150)
    endereco = models.CharField(max_length=255)
    referencia = models.CharField(max_length=255, blank=True)
    teor_notificacao = models.ForeignKey(
        "TeorNotificacao", on_delete=models.PROTECT, related_name="ocorrencias_teor",
    )

    responsabilidade = models.ForeignKey(
        "Responsabilidade", on_delete=models.PROTECT, related_name="ocorrencias_responsabilidade"
    )
    tipo_equipamento = models.ForeignKey(
        "TipoEquipamento", on_delete=models.PROTECT, related_name="ocorrencias_tipo_equipamento"
    )
    causa_global = models.ForeignKey(
        "CausaGlobal", on_delete=models.PROTECT, related_name="ocorrencias_causa_global"
    )
    fator_gerador = models.ForeignKey(
        "FatorGerador", on_delete=models.PROTECT, related_name="ocorrencias_fator_gerador"
    )
    causa_raiz = models.ForeignKey(
        "CausaRaiz", on_delete=models.PROTECT, related_name="ocorrencias_causa_raiz"
    )

    equipamento = models.CharField(max_length=150, blank=True)
    descricao_ocorrencia = models.CharField(max_length=255, blank=True)
    observacao_ocorrencia = models.CharField(max_length=255, blank=True)
    status = models.CharField(max_length=100, blank=True, default="Aberto")

class Gestao(models.Model):
    nome = models.CharField(max_length=150, unique=True)

    class Meta:
        verbose_name = "Gestão"
        verbose_name_plural = "Gestões"
        ordering = ["nome"]

    def __str__(self):
        return self.nome


class LocalOcorrencia(models.Model):
    gestao    = models.ForeignKey(Gestao, on_delete=models.CASCADE, related_name="locais")
    nome      = models.CharField(max_length=150)
    estado    = models.CharField(max_length=2)
    municipio = models.CharField(max_length=150)
    endereco  = models.CharField(max_length=255, blank=True)

    class Meta:
        verbose_name = "Local de Ocorrência"
        verbose_name_plural = "Locais de Ocorrência"
        ordering = ["gestao__nome", "nome"]
        unique_together = ("gestao", "nome")

    def __str__(self):
        return f"{self.nome}"

class TeorNotificacao(models.Model):
    teor = models.CharField("Teor da Notificação", max_length = 100)
    corpo_email = models.TextField("Template do e-mail", blank=False)
    envio_automatico = models.BooleanField(default = False)
    
    def __str__(self):
        return self.teor[:50] 
    
class EmailNotificacao(models.Model):
    teor_notificacao = models.ForeignKey(
        TeorNotificacao, on_delete=models.CASCADE, related_name='emails'
    )
    email = models.EmailField()

    def __str__(self):
        return self.email
    
class CausaGlobal(models.Model):
    causa_global = models.CharField()

    def __str__(self):
        return self.causa_global

class FatorGerador(models.Model):
    fator_gerador= models.CharField()
    causa_global = models.ForeignKey(
        "CausaGlobal", on_delete = models.PROTECT, related_name = 'fatores_gerador'
    )

    def __str__(self) -> str:
        return self.fator_gerador

class CausaRaiz(models.Model):
    causa_raiz = models.CharField()
    fator_gerador = models.ForeignKey(
        "FatorGerador", on_delete = models.PROTECT, related_name = 'causas_raiz'
    )

    def __str__(self) -> str:
        return self.causa_raiz

class TipoEquipamento(models.Model):
    tipo_equipamento = models.CharField()

    def __str__(self):
        return self.tipo_equipamento
    
class Responsabilidade(models.Model):
    responsabilidade = models.CharField()

    def __str__(self):
        return self.responsabilidade
