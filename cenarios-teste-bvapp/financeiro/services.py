"""
Autoria: Raquel (raquweel)
Módulo: Financeiro - Lógica CRUD em JSON (UC001)
"""
import json
import os
import uuid
from datetime import datetime

DEFAULT_DATA_PATH = os.path.join(os.path.dirname(__file__), 'contas_pagar.json')

def _ler_todos(caminho=DEFAULT_DATA_PATH):
    if not os.path.exists(caminho):
        return []
    with open(caminho, 'r', encoding='utf-8') as f:
        return json.load(f)

def _salvar_todos(dados, caminho=DEFAULT_DATA_PATH):
    with open(caminho, 'w', encoding='utf-8') as f:
        json.dump(dados, f, indent=2, ensure_ascii=False)

def listar_contas_pagar(caminho=DEFAULT_DATA_PATH):
    # Retorna apenas as contas não removidas logicamente [A3]
    return [c for c in _ler_todos(caminho) if not c.get('removida', False)]

def obter_conta_por_id(conta_id, caminho=DEFAULT_DATA_PATH):
    for c in _ler_todos(caminho):
        if c['id'] == conta_id:
            return c
    return None

def cadastrar_conta_pagar(dados, caminho=DEFAULT_DATA_PATH):
    contas = _ler_todos(caminho)
    nova_conta = {
        "id": str(uuid.uuid4())[:8],
        "tipo": dados.get("tipo", "Recorrente"),
        "nome": dados.get("nome", ""),
        "descricao": dados.get("descricao", ""),
        "fornecedor": dados.get("fornecedor", ""),
        "categoria": dados.get("categoria", ""),
        "valor": dados.get("valor", "0.00"),
        "data_lancamento": dados.get("data_lancamento", ""),
        "numero_parcelas": dados.get("numero_parcelas", "1"),
        "intervalo_parcelas": dados.get("intervalo_parcelas", "0"),
        "tipo_juros": dados.get("tipo_juros", "Simples"),
        "taxa_juros": dados.get("taxa_juros", "0"),
        "anexo": dados.get("anexo", ""),
        "status": dados.get("status", "Aberta"),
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