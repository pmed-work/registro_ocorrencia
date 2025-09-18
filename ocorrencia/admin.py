
# Register your models here.
from django.contrib import admin
from .models import TeorNotificacao, EmailNotificacao

class EmailNotificacaoInline(admin.TabularInline):
    model = EmailNotificacao
    extra = 1

@admin.register(TeorNotificacao)
class TeorNotificacaoAdmin(admin.ModelAdmin):
    inlines = [EmailNotificacaoInline]