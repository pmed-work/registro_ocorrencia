"""
URL configuration for app project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from ocorrencia import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path(
        "ocorrencias/",
        views.OcorrenciaListView.as_view(),
        name="ocorrencia_list",
    ),
    path("ocorrencias/nova/", views.OcorrenciaCreateView.as_view(), name="ocorrencia_create"),
    path("ocorrencias/<int:pk>/", views.OcorrenciaDetailView.as_view(), name="ocorrencia_detail"),
    path(
        "ocorrencias/<int:pk>/excluir/",
        views.OcorrenciaDeleteView.as_view(),
        name="ocorrencia_delete",
    ),
    path('ocorrencias/<int:pk>/enviar/', views.OcorrenciaEnviarView.as_view(), name='ocorrencia_enviar'),
    path('ocorrencias/<int:pk>/concluir/', views.OcorrenciaConcluirView.as_view(), name='ocorrencia_concluir'),

    
    path("gestoes/", views.GestaoListView.as_view(),   name="gestao_list"),
    path("gestoes/nova/", views.GestaoCreateView.as_view(), name="gestao_create"),
    path("gestoes/<int:pk>/editar/", views.GestaoUpdateView.as_view(), name="gestao_edit"),
    path("gestoes/<int:pk>/excluir/", views.GestaoDeleteView.as_view(), name="gestao_delete"),

    path("locais/",views.LocalListView.as_view(),    name="local_list"),
    path("locais/novo/",views.LocalCreateView.as_view(),  name="local_create"),
    path("locais/<int:pk>/editar/", views.LocalUpdateView.as_view(), name="local_edit"),
    path("locais/<int:pk>/excluir/", views.LocalDeleteView.as_view(), name="local_delete"), 
     
    path(
        "ajax/gestao/<int:gestao_id>/locais/",
        views.locais_por_gestao,
        name="ajax_locais_por_gestao",
    ),
    path('teores/', views.TeorNotificacaoListView.as_view(), name='teor_notificacao_list'),
    path('teores/novo/', views.TeorNotificacaoCreateView.as_view(), name='teor_notificacao_create'),
    path('teores/<int:pk>/editar/', views.TeorNotificacaoUpdateView.as_view(), name='teor_notificacao_update'),
    path('teor-notificacao/<int:pk>/excluir/', views.TeorNotificacaoDeleteView.as_view(), name='teor_notificacao_delete'),

    path("responsabilidade/", views.CausaGlobalListView.as_view(),   name="causa_global_list"),
    path("causa-global/nova/", views.CausaGlobalCreateView.as_view(), name="causa_global_create"),
    path("causa-global/<int:pk>/editar/", views.CausaGlobalUpdateView.as_view(), name="causa_global_edit"),
    path("causa-global/<int:pk>/excluir/", views.CausaGlobalDeleteView.as_view(), name="causa_global_delete"),

    path("causas-raiz/", views.CausaRaizListView.as_view(),   name="causa_raiz_list"),
    path("causa-raiz/nova/", views.CausaRaizCreateView.as_view(), name="causa_raiz_create"),
    path("causa-raiz/<int:pk>/editar/", views.CausaRaizUpdateView.as_view(), name="causa_raiz_edit"),
    path("causa-raiz/<int:pk>/excluir/", views.CausaRaizDeleteView.as_view(), name="causa_raiz_delete"),

    path("fatores_gerador/", views.FatorGeradorListView.as_view(),   name="fator_gerador_list"),
    path("fator_gerador/novo/", views.FatorGeradorCreateView.as_view(), name="fator_gerador_create"),
    path("fator_gerador/<int:pk>/editar/", views.FatorGeradorUpdateView.as_view(), name="fator_gerador_edit"),
    path("fator_gerador/<int:pk>/excluir/", views.FatorGeradorDeleteView.as_view(), name="fator_gerador_delete"),

    path("responsabilidades/", views.ResponsabilidadeListView.as_view(),   name="responsabilidade_list"),
    path("responsabilidade/nova/", views.ResponsabilidadeCreateView.as_view(), name="responsabilidade_create"),
    path("responsabilidade/<int:pk>/editar/", views.ResponsabilidadeUpdateView.as_view(), name="responsabilidade_edit"),
    path("responsabilidade/<int:pk>/excluir/", views.ResponsabilidadeDeleteView.as_view(), name="responsabilidade_delete"),

    path("tipos-equipamento/", views.TipoEquipamentoListView.as_view(),   name="tipo_equipamento_list"),
    path("tipo-equipamento/nova/", views.TipoEquipamentoCreateView.as_view(), name="tipo_equipamento_create"),
    path("tipo-equipamento/<int:pk>/editar/", views.TipoEquipamentoUpdateView.as_view(), name="tipo_equipamento_edit"),
    path("tipo-equipamento/<int:pk>/excluir/", views.TipoEquipamentoDeleteView.as_view(), name="tipo_equipamento_delete"),

    path('dashboard/ocorrencias/', views.OcorrenciaDashboardView.as_view(), name='dashboard_ocorrencias'),


]

