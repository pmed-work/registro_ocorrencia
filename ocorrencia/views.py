from django.shortcuts import render

# Create your views here.
# views.py
import re
from django.http import JsonResponse
from django.core.serializers.json import DjangoJSONEncoder
from django.shortcuts import redirect, render, get_object_or_404
from django.contrib import messages
from django.views.decorators.http import require_GET
from django.urls import reverse_lazy
from django.db.models import Count
from django.utils.timezone import now
from django.db.models.functions import TruncMonth
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView, View, TemplateView
from .models import Gestao, LocalOcorrencia, Ocorrencia, TeorNotificacao, CausaGlobal,FatorGerador,CausaRaiz, Responsabilidade, TipoEquipamento
from .forms import GestaoForm, LocalOcorrenciaForm, OcorrenciaForm,TeorNotificacaoForm, EmailFormSet, CausaGlobalForm, CausaRaizForm, FatorGeradorForm, ResponsabilidadeForm, TipoEquipamentoForm
from django.http import JsonResponse
import json
from django.core.mail import send_mail
from django.core.mail import EmailMultiAlternatives
from django.conf import settings
from .signals import preencher_variaveis  
# ---------- Ocorrencia ----------
from django.views.generic import ListView
from .models import Ocorrencia, Gestao, LocalOcorrencia, TeorNotificacao
from django.db.models import Q

class OcorrenciaListView(ListView):
    model = Ocorrencia
    template_name = "ocorrencia_list.html"
    context_object_name = "ocorrencias"
    paginate_by = 20
    ordering = ["-inicio_evento"]

    def get_queryset(self):
        queryset = super().get_queryset()

        numero = self.request.GET.get("numero")
        gestao = self.request.GET.get("gestao")
        local = self.request.GET.get("local")
        teor = self.request.GET.get("teor")

        if numero:
            queryset = queryset.filter(id=numero)

        if gestao:
            queryset = queryset.filter(gestao_id=gestao)

        if local:
            queryset = queryset.filter(local_ocorrencia_id=local)

        if teor:
            queryset = queryset.filter(teor_notificacao_id=teor)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Populando campos de filtro
        context["gestoes"] = Gestao.objects.all()
        context["locais"] = LocalOcorrencia.objects.all()
        context["teores"] = TeorNotificacao.objects.all()

        # Mantendo os filtros preenchidos no formulário
        context["numero_filtro"] = self.request.GET.get("numero", "")
        context["gestao_filtro"] = self.request.GET.get("gestao", "")
        context["local_filtro"] = self.request.GET.get("local", "")
        context["teor_filtro"] = self.request.GET.get("teor", "")

        return context


class OcorrenciaCreateView(CreateView):
    model = Ocorrencia
    form_class = OcorrenciaForm
    template_name = "ocorrencia_form.html"
    success_url = reverse_lazy("ocorrencia_list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
         # Dados de Causa Global, Fator Gerador e Causa Raiz
        fatores = FatorGerador.objects.all().values('id', 'fator_gerador', 'causa_global_id')
        causas_raiz = CausaRaiz.objects.all().values('id', 'causa_raiz', 'fator_gerador_id')
        locais = LocalOcorrencia.objects.all().values('id', 'estado', 'municipio', 'endereco')

        context['fatores_json'] = json.dumps(list(fatores), cls=DjangoJSONEncoder)
        context['causas_raiz_json'] = json.dumps(list(causas_raiz), cls=DjangoJSONEncoder)
        context['locais_json'] = json.dumps(list(locais), cls=DjangoJSONEncoder)
     
        return context

class OcorrenciaDetailView(DetailView):
    model = Ocorrencia
    template_name = "ocorrencia_form.html"
    context_object_name = "oc"


class OcorrenciaDeleteView(DeleteView):
    model = Ocorrencia
    template_name = "ocorrencia_confirm_delete.html"
    success_url = reverse_lazy("ocorrencia_list")

class OcorrenciaEnviarView(View):
   
    def post(self, request, pk):
        print("test")
        ocorrencia = get_object_or_404(Ocorrencia, pk=pk)
        teor = ocorrencia.teor_notificacao
        remetente = getattr(settings, "DEFAULT_FROM_EMAIL", None)
        if teor and ocorrencia.status == "Aberto":
           
            lista_emails = [e.email for e in teor.emails.all()]
            corpo_html = preencher_variaveis(teor.corpo_email, ocorrencia)
            corpo_texto = re.sub(r'<[^>]+>', '', corpo_html)
            email = EmailMultiAlternatives(
                subject=f"Registro de Ocorrencia Nº{ocorrencia.id}: {teor.teor}",
                body=corpo_texto,
                from_email= remetente,
                to= lista_emails

            )
            email.attach_alternative(corpo_html, "text/html")
            email.send(fail_silently=False)
            ocorrencia.status = "Enviado"
         
            ocorrencia.save()
            messages.success(request, "Notificação enviada com sucesso!")
        return redirect("ocorrencia_detail", pk=pk)

class OcorrenciaConcluirView(View):
    def post(self, request, pk):
        ocorrencia = get_object_or_404(Ocorrencia, pk=pk)
        teor = ocorrencia.teor_notificacao
        termino_evento = request.POST.get("termino_evento")
        remetente = getattr(settings, "DEFAULT_FROM_EMAIL", None)

        if teor and ocorrencia.status == "Enviado" and termino_evento:
            lista_emails = [e.email for e in teor.emails.all()]
            corpo_html = preencher_variaveis(teor.corpo_email, ocorrencia)
            corpo_texto =  corpo_texto = re.sub(r'<[^>]+>', '', corpo_html)
            email = EmailMultiAlternatives(
                subject=f"Ocorrencia Nº{ocorrencia.id} concluída: {teor.teor}",
                body=corpo_texto,
                from_email= remetente,
                to= lista_emails

            )
            email.attach_alternative(corpo_html, "text/html")
            email.send(fail_silently=False)
            ocorrencia.status = "Concluída"
            ocorrencia.termino_evento = termino_evento
            ocorrencia.save()
            messages.success(request, "Ocorrência concluída e notificação enviada!")
        return redirect("ocorrencia_detail", pk=pk)

# ---------- Gestão ----------
class GestaoListView(ListView):
    model = Gestao
    template_name = "gestao_list.html"
    context_object_name = "gestoes"


class GestaoCreateView(CreateView):
    model = Gestao
    form_class = GestaoForm
    template_name = "gestao_form.html"
    success_url = reverse_lazy("gestao_list")


class GestaoUpdateView(UpdateView):
    model = Gestao
    form_class = GestaoForm
    template_name = "gestao_form.html"
    success_url = reverse_lazy("gestao_list")


class GestaoDeleteView(DeleteView):
    model = Gestao
    template_name = "gestao_confirm_delete.html"
    success_url = reverse_lazy("gestao_list")


# ---------- Local de Ocorrência ----------
class LocalListView(ListView):
    model = LocalOcorrencia
    template_name = "local_list.html"
    context_object_name = "locais"


class LocalCreateView(CreateView):
    model = LocalOcorrencia
    form_class = LocalOcorrenciaForm
    template_name = "local_form.html"
    success_url = reverse_lazy("local_list")


class LocalUpdateView(UpdateView):
    model = LocalOcorrencia
    form_class = LocalOcorrenciaForm
    template_name = "local_form.html"
    success_url = reverse_lazy("local_list")


class LocalDeleteView(DeleteView):
    model = LocalOcorrencia
    template_name = "local_confirm_delete.html"
    success_url = reverse_lazy("local_list")

@require_GET     
def locais_por_gestao(request, gestao_id):
    locais = (
        LocalOcorrencia.objects
        .filter(gestao_id=gestao_id)
        .values("id", "nome")
        .order_by("nome")
    )
    return JsonResponse(list(locais), safe=False)

# ---------- Teor da Ocorrencia ----------

class TeorNotificacaoListView(ListView):
    model = TeorNotificacao
    template_name = 'teor_notificacao_list.html'
    context_object_name = 'teores'

class TeorNotificacaoCreateView(CreateView):
    model = TeorNotificacao
    form_class = TeorNotificacaoForm
    template_name = 'teor_notificacao_form.html'



    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        print(context['corpo_email'])
        if self.request.POST:
            context['email_formset'] = EmailFormSet(self.request.POST, instance=self.object)
        else:
            context['email_formset'] = EmailFormSet(instance=self.object)
        return context

    def form_valid(self, form):
        context = self.get_context_data()
        email_formset = context['email_formset']
        if email_formset.is_valid():
            self.object = form.save()
            email_formset.instance = self.object
            email_formset.save()
            return redirect('teor_notificacao_list')
        else:
            return self.render_to_response(self.get_context_data(form=form))

class TeorNotificacaoUpdateView(UpdateView):
    model = TeorNotificacao
    form_class = TeorNotificacaoForm
    template_name = 'teor_notificacao_form.html'
    success_url = reverse_lazy('teor_notificacao_list')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.POST:
            context['email_formset'] = EmailFormSet(self.request.POST, instance=self.object)
        else:
            context['email_formset'] = EmailFormSet(instance=self.object)
        return context

    def form_valid(self, form):
        print("Valor recebido no corpo_email:", form.cleaned_data.get('corpo_email'))
        context = self.get_context_data()
        email_formset = context['email_formset']
        print(context['email_formset'])
        if email_formset.is_valid():
            self.object = form.save()
            email_formset.instance = self.object
            email_formset.save()
            return redirect(self.success_url)
        else:
            return self.render_to_response(self.get_context_data(form=form))


class TeorNotificacaoDeleteView(DeleteView):
    model = TeorNotificacao
    template_name = 'teor_notificacao_confirm_delete.html'
    success_url = reverse_lazy('teor_notificacao_list')


class CausaGlobalListView(ListView):
    model = CausaGlobal
    template_name = "causa_Global/list.html"
    context_object_name = "causas_globais"


class CausaGlobalCreateView(CreateView):
    model = CausaGlobal
    form_class = CausaGlobalForm
    template_name = "Causa_Global/form.html"
    success_url = reverse_lazy("causa_global_list")


class CausaGlobalUpdateView(UpdateView):
    model = CausaGlobal
    form_class = CausaGlobalForm
    template_name = "Causa_Global/form.html"
    success_url = reverse_lazy("causa_global_list")


class CausaGlobalDeleteView(DeleteView):
    model = CausaGlobal
    template_name = "Causa_Global/confirm_delete.html"
    success_url = reverse_lazy("causa_global_list")

class CausaRaizListView(ListView):
    model = CausaRaiz
    template_name = "causa_raiz/list.html"
    context_object_name = "causas_raiz"


class CausaRaizCreateView(CreateView):
    model = CausaRaiz
    form_class = CausaRaizForm
    template_name = "causa_raiz/form.html"
    success_url = reverse_lazy("causa_raiz_list")


class CausaRaizUpdateView(UpdateView):
    model = CausaRaiz
    form_class = CausaRaizForm
    template_name = "causa_raiz/form.html"
    success_url = reverse_lazy("causa_raiz_list")


class CausaRaizDeleteView(DeleteView):
    model = CausaRaiz
    template_name = "causa_raiz/confirm_delete.html"
    success_url = reverse_lazy("causa_raiz_list")

class FatorGeradorListView(ListView):
    model = FatorGerador
    template_name = "fator_gerador/list.html"
    context_object_name = "fatores_gerador"


class FatorGeradorCreateView(CreateView):
    model = FatorGerador
    form_class = FatorGeradorForm
    template_name = "fator_gerador/form.html"
    success_url = reverse_lazy("fator_gerador_list")


class FatorGeradorUpdateView(UpdateView):
    model = FatorGerador
    form_class = FatorGeradorForm
    template_name = "fator_gerador/form.html"
    success_url = reverse_lazy("fator_gerador_list")


class FatorGeradorDeleteView(DeleteView):
    model = FatorGerador
    template_name = "fator_gerador/confirm_delete.html"
    success_url = reverse_lazy("fator_gerador_list")


class ResponsabilidadeListView(ListView):
    model = Responsabilidade
    template_name = "responsabilidade/list.html"
    context_object_name = "responsabilidades"


class ResponsabilidadeCreateView(CreateView):
    model = Responsabilidade
    form_class = ResponsabilidadeForm
    template_name = "responsabilidade/form.html"
    success_url = reverse_lazy("responsabilidade_list")


class ResponsabilidadeUpdateView(UpdateView):
    model = Responsabilidade
    form_class = ResponsabilidadeForm
    template_name = "responsabilidade/form.html"
    success_url = reverse_lazy("responsabilidade_list")


class ResponsabilidadeDeleteView(DeleteView):
    model = Responsabilidade
    template_name = "responsabilidade/confirm_delete.html"
    success_url = reverse_lazy("responsabilidade_list")



class TipoEquipamentoListView(ListView):
    model = TipoEquipamento
    template_name = "tipo_equipamento/list.html"
    context_object_name = "tipos_equipamento"


class TipoEquipamentoCreateView(CreateView):
    model = TipoEquipamento
    form_class = TipoEquipamentoForm
    template_name = "tipo_equipamento/form.html"
    success_url = reverse_lazy("tipo_equipamento_list")


class TipoEquipamentoUpdateView(UpdateView):
    model = TipoEquipamento
    form_class =TipoEquipamentoForm
    template_name = "tipo_equipamento/form.html"
    success_url = reverse_lazy("tipo_equipamento_list")


class TipoEquipamentoDeleteView(DeleteView):
    model = TipoEquipamento
    template_name = "tipo_equipamento/confirm_delete.html"
    success_url = reverse_lazy("tipo_equipamento_list")

class OcorrenciaDashboardView(TemplateView):
    template_name = "dashboard_ocorrencias.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Totais por status
        total = Ocorrencia.objects.count()
        abertas = Ocorrencia.objects.filter(status="Aberto").count()
        enviadas = Ocorrencia.objects.filter(status="Enviado").count()
        concluidas = Ocorrencia.objects.filter(status="Concluída").count()

        context.update({
            "total_ocorrencias": total,
            "abertas": abertas,
            "enviadas": enviadas,
            "concluidas": concluidas,
        })

        # Ocorrências por Causa Global
        causas = Ocorrencia.objects.values("causa_global__causa_global").annotate(total=Count("id"))
        context["causas_labels"] = [c["causa_global__causa_global"] for c in causas]
        context["causas_data"] = [c["total"] for c in causas]

        # Ocorrências por Gestão
        gestoes = Ocorrencia.objects.values("gestao__nome").annotate(total=Count("id"))
        context["gestao_labels"] = [g["gestao__nome"] for g in gestoes]
        context["gestao_data"] = [g["total"] for g in gestoes]

        # Ocorrências por Estado
        estados = Ocorrencia.objects.values("estado").annotate(total=Count("id"))
        context["estados_labels"] = [e["estado"] for e in estados]
        context["estados_data"] = [e["total"] for e in estados]

        # Ocorrências por Mês
        from django.db.models.functions import TruncMonth
        from django.utils.timezone import localtime

        meses = (
            Ocorrencia.objects.annotate(mes=TruncMonth("inicio_evento"))
            .values("mes")
            .annotate(total=Count("id"))
            .order_by("mes")
        )
        context["meses_labels"] = [localtime(m["mes"]).strftime("%b/%Y") for m in meses]
        context["meses_data"] = [m["total"] for m in meses]

        # Ocorrências por Teor de Notificação
        teores = Ocorrencia.objects.values("teor_notificacao__teor").annotate(total=Count("id"))
        context["teor_labels"] = [t["teor_notificacao__teor"] for t in teores]
        context["teor_data"] = [t["total"] for t in teores]

        return context