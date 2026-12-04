from django.test import TestCase

# Create your tests here.
"""
Autoria: Raquel (raquweel)
Módulo: Financeiro - Testes Unitários CRUD em JSON (UC001)
"""
import os
import json
from django.test import SimpleTestCase
from financeiro.services import (
    cadastrar_conta_pagar,
    listar_contas_pagar,
    obter_conta_por_id,
    editar_conta_pagar,
    remover_conta_logico,
)

ARQUIVO_TESTE = 'test_contas_pagar.json'

class TestCrudContasPagarJson(SimpleTestCase):
    def setUp(self):
        with open(ARQUIVO_TESTE, 'w', encoding='utf-8') as f:
            json.dump([], f)

    def tearDown(self):
        if os.path.exists(ARQUIVO_TESTE):
            os.remove(ARQUIVO_TESTE)

    def test_fluxo_completo_crud_json(self):
        # 1. Cadastrar (RF05012)
        dados = {
            "tipo": "Recorrente",
            "nome": "Conta de Energia",
            "descricao": "Fatura mensal Energisa",
            "fornecedor": "Energisa",
            "categoria": "Utilidades",
            "valor": "350.00",
            "data_lancamento": "2026-12-01",
            "intervalo_parcelas": "0",
            "tipo_juros": "Simples",
            "taxa_juros": "2.0",
            "status": "Aberta",
        }
        conta = cadastrar_conta_pagar(dados, ARQUIVO_TESTE)
        self.assertEqual(len(listar_contas_pagar(ARQUIVO_TESTE)), 1)

        # 2. Consultar detalhes [A1]
        detalhe = obter_conta_por_id(conta['id'], ARQUIVO_TESTE)
        self.assertEqual(detalhe['nome'], "Conta de Energia")

        # 3. Editar [A2]
        editar_conta_pagar(conta['id'], {"valor": "400.00"}, ARQUIVO_TESTE)
        self.assertEqual(obter_conta_por_id(conta['id'], ARQUIVO_TESTE)['valor'], "400.00")

        # 4. Remover logicamente [A3]
        remover_conta_logico(conta['id'], "Lançada em duplicidade", ARQUIVO_TESTE)
        self.assertEqual(len(listar_contas_pagar(ARQUIVO_TESTE)), 0)