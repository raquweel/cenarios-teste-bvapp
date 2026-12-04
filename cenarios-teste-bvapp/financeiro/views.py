from django.shortcuts import render

# Create your views here.
"""
Autoria: Raquel (raquweel)
Módulo: Financeiro - Views (UC001)
"""
from django.shortcuts import render, redirect
from django.contrib import messages
from .services import (
    listar_contas_pagar,
    obter_conta_por_id,
    cadastrar_conta_pagar,
    editar_conta_pagar,
    remover_conta_logico,
)

def contas_pagar_list_create(request):
    if request.method == 'POST':
        tipo = request.POST.get('tipo')
        num_parcelas_raw = request.POST.get('numero_parcelas', '').strip()
        intervalo_raw = request.POST.get('intervalo_parcelas', '').strip()

        # [A4 - UC002] Validação obrigatória para conta Parcelada
        if tipo == 'Parcelada':
            if not num_parcelas_raw or not intervalo_raw or int(num_parcelas_raw) <= 1 or int(intervalo_raw) <= 0:
                messages.error(request, "Informe o número de parcelas e o intervalo corretamente!")
                return redirect('contas_pagar')

        # [A4 - UC003] Validação obrigatória para conta Recorrente
        if tipo == 'Recorrente':
            if not intervalo_raw or int(intervalo_raw) <= 0:
                messages.error(request, "Informe o intervalo em dias para conta recorrente!")
                return redirect('contas_pagar')

        anexo_nome = request.FILES['anexo'].name if 'anexo' in request.FILES else ''
        dados = {
            "tipo": tipo,
            "nome": request.POST.get('nome'),
            "descricao": request.POST.get('descricao'),
            "fornecedor": request.POST.get('fornecedor'),
            "categoria": request.POST.get('categoria'),
            "valor": request.POST.get('valor'),
            "data_lancamento": request.POST.get('data_lancamento'),
            "numero_parcelas": num_parcelas_raw or '1',
            "intervalo_parcelas": intervalo_raw or '0',
            "tipo_juros": request.POST.get('tipo_juros'),
            "taxa_juros": request.POST.get('taxa_juros', '0'),
            "anexo": anexo_nome,
            "status": request.POST.get('status', 'Aberta'),
        }
        cadastrar_conta_pagar(dados)
        messages.success(request, "Conta a pagar cadastrada com sucesso!")
        return redirect('contas_pagar')

    return render(request, 'financeiro/contas_pagar.html', {
        'contas': listar_contas_pagar()
    })

def conta_pagar_detalhe(request, conta_id):
    conta = obter_conta_por_id(conta_id)
    if request.method == 'POST':
        acao = request.POST.get('acao')
        if acao == 'editar':
            editar_conta_pagar(conta_id, {
                "nome": request.POST.get('nome', conta['nome']),
                "valor": request.POST.get('valor', conta['valor']),
                "status": request.POST.get('status', conta['status']),
            })
            messages.success(request, "Conta atualizada com sucesso!")
            return redirect('conta_detalhe', conta_id=conta_id)
        elif acao == 'remover':
            motivo = request.POST.get('motivo_remocao', 'Sem motivo informado')
            remover_conta_logico(conta_id, motivo)
            messages.success(request, "Conta removida logicamente!")
            return redirect('contas_pagar')

    return render(request, 'financeiro/conta_detalhe.html', {'conta': conta})