"""
Autoria: Raquel (raquweel)
Módulo: Financeiro - Lógica CRUD em JSON (UC001 e UC002)
"""
import json
import os
import uuid
from datetime import datetime, timedelta

DEFAULT_DATA_PATH = os.path.join(os.path.dirname(__file__), 'contas_pagar.json')

def _ler_todos(caminho=DEFAULT_DATA_PATH):
    if not os.path.exists(caminho):
        return []
    with open(caminho, 'r', encoding='utf-8') as f:
        return json.load(f)

def _salvar_todos(dados, caminho=DEFAULT_DATA_PATH):
    with open(caminho, 'w', encoding='utf-8') as f:
        json.dump(dados, f, indent=2, ensure_ascii=False)

def _gerar_parcelas(valor_total, num_parcelas, intervalo_dias, data_base_str):
    try:
        data_base = datetime.strptime(data_base_str, '%Y-%m-%d')
    except (ValueError, TypeError):
        data_base = datetime.now()

    valor_parcela = round(float(valor_total) / num_parcelas, 2)
    parcelas = []
    for i in range(1, num_parcelas + 1):
        vencimento = data_base + timedelta(days=intervalo_dias * i)
        parcelas.append({
            "numero": f"{i}/{num_parcelas}",
            "valor": f"{valor_parcela:.2f}",
            "vencimento": vencimento.strftime('%Y-%m-%d'),
            "status": "Aberta"
        })
    return parcelas

def listar_contas_pagar(caminho=DEFAULT_DATA_PATH):
    return [c for c in _ler_todos(caminho) if not c.get('removida', False)]

def obter_conta_por_id(conta_id, caminho=DEFAULT_DATA_PATH):
    for c in _ler_todos(caminho):
        if c['id'] == conta_id:
            return c
    return None

def cadastrar_conta_pagar(dados, caminho=DEFAULT_DATA_PATH):
    contas = _ler_todos(caminho)
    tipo = dados.get("tipo", "Recorrente")
    num_parcelas = int(dados.get("numero_parcelas") or 1)
    intervalo = int(dados.get("intervalo_parcelas") or 0)

    if tipo == "Parcelada":
        parcelas = _gerar_parcelas(dados.get("valor", 0), num_parcelas, intervalo, dados.get("data_lancamento"))
    else:
        parcelas = _gerar_parcelas(dados.get("valor", 0), 1, 0, dados.get("data_lancamento"))

    nova_conta = {
        "id": str(uuid.uuid4())[:8],
        "tipo": tipo,
        "nome": dados.get("nome", ""),
        "descricao": dados.get("descricao", ""),
        "fornecedor": dados.get("fornecedor", ""),
        "categoria": dados.get("categoria", ""),
        "valor": f"{float(dados.get('valor', 0)):.2f}",
        "data_lancamento": dados.get("data_lancamento", ""),
        "numero_parcelas": num_parcelas,
        "intervalo_parcelas": intervalo,
        "tipo_juros": dados.get("tipo_juros", "Simples"),
        "taxa_juros": dados.get("taxa_juros", "0"),
        "anexo": dados.get("anexo", ""),
        "status": dados.get("status", "Aberta"),
        "parcelas": parcelas,
        "removida": False,
        "motivo_remocao": "",
        "historico": [f"Cadastrada em {datetime.now().strftime('%d/%m/%Y %H:%M')}"]
    }
    contas.append(nova_conta)
    _salvar_todos(contas, caminho)
    return nova_conta

def editar_conta_pagar(conta_id, novos_dados, caminho=DEFAULT_DATA_PATH):
    contas = _ler_todos(caminho)
    for c in contas:
        if c['id'] == conta_id:
            c.update(novos_dados)
            if 'valor' in novos_dados and c.get('parcelas'):
                abertas = [p for p in c['parcelas'] if p['status'] != 'Paga']
                if abertas:
                    novo_val_parc = round(float(c['valor']) / len(abertas), 2)
                    for p in abertas:
                        p['valor'] = f"{novo_val_parc:.2f}"
            c['historico'].append(f"Editada em {datetime.now().strftime('%d/%m/%Y %H:%M')}")
            break
    _salvar_todos(contas, caminho)

def remover_conta_logico(conta_id, motivo, caminho=DEFAULT_DATA_PATH):
    contas = _ler_todos(caminho)
    for c in contas:
        if c['id'] == conta_id:
            c['removida'] = True
            c['motivo_remocao'] = motivo
            c['historico'].append(f"Removida logicamente: {motivo}")
            break
    _salvar_todos(contas, caminho)