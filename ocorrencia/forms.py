# ocorrencia/forms.py
from django import forms
from django.forms import inlineformset_factory
from .models import Ocorrencia, Gestao, LocalOcorrencia,TeorNotificacao, EmailNotificacao, CausaGlobal, CausaRaiz,FatorGerador, Responsabilidade, TipoEquipamento
from django.shortcuts import render, get_object_or_404, redirect

# ---------- Ocorrencia ----------
class OcorrenciaForm(forms.ModelForm):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Aplica 'form-control' a todos os campos
        for f in self.fields.values():
            f.widget.attrs.setdefault("class", "form-control")

        # Verifica se é formulário enviado (POST)
        if self.is_bound:
            gestao_id = self.data.get("gestao") or self.data.get("gestao_id")
            if gestao_id:
                self.fields["local_ocorrencia"].queryset = LocalOcorrencia.objects.filter(gestao_id=gestao_id)
            else:
                self.fields["local_ocorrencia"].queryset = LocalOcorrencia.objects.none()

            # Preenche campos vinculados ao local_ocorrencia
            local_id = self.data.get("local_ocorrencia")
            if local_id:
                try:
                    local = LocalOcorrencia.objects.get(pk=local_id)
                    self.initial.setdefault("estado", local.estado)
                    self.initial.setdefault("municipio", local.municipio)
                    self.initial.setdefault("endereco", local.endereco)
                    
                except LocalOcorrencia.DoesNotExist:
                    pass

        # Caso edição
        elif self.instance.pk and self.instance.gestao_id:
            self.fields["local_ocorrencia"].queryset = LocalOcorrencia.objects.filter(gestao=self.instance.gestao)

            if self.instance.local_ocorrencia:
                local = self.instance.local_ocorrencia
                self.initial.setdefault("estado", local.estado)
                self.initial.setdefault("municipio", local.municipio)
                self.initial.setdefault("endereco", local.endereco)
                
        else:
            self.fields["local_ocorrencia"].queryset = LocalOcorrencia.objects.none()
        
       


    estado = forms.CharField(
        widget=forms.Select(attrs={"class": "form-select"})
    )
    municipio = forms.CharField(
        widget=forms.Select(attrs={"class": "form-select"})
    )
    gestao = forms.ModelChoiceField(
        queryset=Gestao.objects.all(),
        widget=forms.Select(attrs={"class":"form-select", "id":"id_gestao"})
    )
    local_ocorrencia = forms.ModelChoiceField(
        queryset=LocalOcorrencia.objects.none(),
        widget=forms.Select(attrs={"class":"form-select", "id":"id_local"})
    )
    responsabilidade = forms.ModelChoiceField(
        queryset=Responsabilidade.objects.all(),
        widget=forms.Select(attrs={"class": "form-select"})
    )
    tipo_equipamento = forms.ModelChoiceField(
        queryset=TipoEquipamento.objects.all(),
        widget=forms.Select(attrs={"class": "form-select"})
    )
    causa_global = forms.ModelChoiceField(
        queryset=CausaGlobal.objects.all(),
        widget=forms.Select(attrs={"class": "form-select"})
    )
    fator_gerador = forms.ModelChoiceField(
        queryset=FatorGerador.objects.all(),
        widget=forms.Select(attrs={"class": "form-select"})
    )
    causa_raiz = forms.ModelChoiceField(
        queryset=CausaRaiz.objects.all(),
        widget=forms.Select(attrs={"class": "form-select"})
    )

    class Meta:
        model = Ocorrencia
        fields = [
            "inicio_evento", "gestao", "local_ocorrencia", "estado", "municipio",
            "endereco", "referencia", "responsabilidade", "teor_notificacao", "descricao_ocorrencia",
            "tipo_equipamento", "causa_global", "fator_gerador", "causa_raiz",
            "equipamento", "observacao_ocorrencia",
        ]
        widgets = {
            "inicio_evento": forms.DateTimeInput(
                attrs={"type": "datetime-local", "class": "form-control"}
            ),
            "termino_evento": forms.DateTimeInput(
                attrs={"type": "datetime-local", "class": "form-control"}
            ),
            "descricao_ocorrencia": forms.Textarea(
                attrs={"class": "form-control", "rows": 3}
            ),
            "observacao_ocorrencia": forms.Textarea(
                attrs={"class": "form-control", "rows": 3}
            ),
            'teor_notificacao': forms.Select(attrs={
                'class': 'form-control',
                'required': 'required',
            }),
        }

    def clean_teor_notificacao(self):
        valor = self.cleaned_data.get('teor_notificacao')
        if not valor:
            raise forms.ValidationError("Por favor, selecione o Teor da Notificação.")
        return valor

   
    
   

# ---------- Gestão ----------
class GestaoForm(forms.ModelForm):
    class Meta:
        model  = Gestao
        fields = ["nome"]
        widgets = {"nome": forms.TextInput(attrs={"class": "form-control"})}

# ---------- Local de Ocorrência ----------
class LocalOcorrenciaForm(forms.ModelForm):
    estado = forms.CharField(
        required=False,
        widget=forms.Select(attrs={"class": "form-select"})
    )

    municipio = forms.CharField(   # continua dinâmico
        required=False,
        widget=forms.Select(attrs={"class": "form-select"})
    )

    class Meta:
        model  = LocalOcorrencia
        fields = ["gestao", "nome", "estado", "municipio", "endereco"]
        widgets = {
            "gestao":    forms.Select(attrs={"class": "form-select"}),
            "nome":      forms.TextInput(attrs={"class": "form-control"}),
            "estado":    forms.Select(attrs={"class": "form-select"}),
            "municipio": forms.TextInput(attrs={"class": "form-select"}),
            "endereco":  forms.TextInput(attrs={"class": "form-control"}),
        }
# ---------- Teor notificação ----------
class TeorNotificacaoForm(forms.ModelForm):
    class Meta:
        model = TeorNotificacao
        fields = ['teor', 'corpo_email', 'envio_automatico']
        widgets = {
            'teor': forms.TextInput(attrs={'class': 'form-control', 'required': 'required'}),
            'corpo_email': forms.HiddenInput(attrs={'id': 'id_corpo_email'}),
            'envio_automatico': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def clean_teor(self):
        valor = self.cleaned_data.get('teor')
        if not valor:
            raise forms.ValidationError("O campo Teor é obrigatório.")
        return valor
    


# ---------- e-mail notificação ----------
EmailFormSet = inlineformset_factory(
    TeorNotificacao,
    EmailNotificacao,
    fields=['email'],
    extra=0,
    can_delete=True,
    widgets={
        'email': forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'exemplo@dominio.com'
        })
    }
)

# ---------- Causa Global ----------
class CausaGlobalForm(forms.ModelForm):
    
    class Meta:
        model = CausaGlobal
        fields = ['causa_global']
        widgets = {
            "causa_global": forms.TextInput(attrs={"class": "form-control"}),
        }

# ---------- Fator Gerador ----------
class FatorGeradorForm(forms.ModelForm):
    class Meta:
        model = FatorGerador
        fields = ['fator_gerador', 'causa_global']
        widgets = {
            "fator_gerador": forms.TextInput(attrs={"class": "form-control"}),
            "causa_global": forms.Select(attrs={"class": "form-select", "id": "id_causa_global"}),
        }

# ---------- Fator Gerador ----------
class CausaRaizForm(forms.ModelForm):
    
    class Meta:
        model = CausaRaiz
        fields = ['causa_raiz','fator_gerador']
        widgets = {
            "causa_raiz": forms.TextInput(attrs={"class": "form-control"}),
            "fator_gerador": forms.Select(attrs={"class": "form-select", "id": "id_fator_gerador"})
        }

# ---------- Responsabilidade ----------
class ResponsabilidadeForm(forms.ModelForm):
    
    class Meta:
        model = Responsabilidade
        fields = ['responsabilidade']
        widgets = {
            "responsabilidade": forms.TextInput(attrs={"class": "form-control"}),
        }

# ---------- tipo de equipamento ----------
class TipoEquipamentoForm(forms.ModelForm):
    
    class Meta:
        model = TipoEquipamento
        fields = ['tipo_equipamento']
        widgets = {
            "tipo_equipamento": forms.TextInput(attrs={"class": "form-control"}),
        }