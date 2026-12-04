'''
UC002 - Manter conta a pagar parcelada 

Objetivo: Permitir que o tesoureiro possa cadastrar, consultar, editar e remover logicamente contas a pagar parceladas no sistema.

Requisitos:
- RF05012

Ator:
- Tesoureiro
'''

# 🟢 [FP] - FLUXO PRINCIPAL 
# ---------------------------------------------------------------
# O ator (Tesoureiro) acessa a página de cadastro de contas a pagar e seleciona o Tipo "Parcelada".

# O sistema exibe os campos específicos para o parcelamento:
# - Valor total (R$)
# - Número de parcelas
# - Intervalo entre parcelas (dias)

# O ator preenche os dados obrigatórios da conta: Nome, Descrição, Prestador existente, Valor total (R$), Data de lançamento, 
# Número de parcelas (maior que 1), Intervalo entre parcelas (dias), Tipo de juros, Taxa de juros (%) e Status inicial "Aberta". [A4]

# Ao concluir o preenchimento, o ator seleciona a opção "Salvar". [A2][A3]

# O sistema verifica que o número de parcelas e o intervalo foram informados, calcula e gera 
# automaticamente as parcelas correspondentes ao valor total. [RN1]

# O sistema salva a conta parcelada e exibe a mensagem "Conta a pagar cadastrada com sucesso!".

# O ator acessa a consulta de detalhes da conta parcelada. [A1]

# O sistema exibe os dados da conta e a lista de todas as parcelas geradas com seus respectivos valores e vencimentos.


# 🟠 [A1] - CONSULTAR DETALHES DA CONTA PARCELADA
# ---------------------------------------------------------------
# O ator acessa a listagem geral (RF05020) e seleciona uma conta parcelada cadastrada.

# O sistema exibe o detalhe contendo os dados gerais da conta, todas as parcelas geradas, 
# os comprovantes e o histórico de alterações.


# 🟠 [A2] - EDITAR CONTA PARCELADA
# ---------------------------------------------------------------
# O ator executa [A1] e seleciona a opção para editar a conta parcelada.

# O sistema exibe o formulário de edição com os campos preenchidos.

# O ator altera o valor total da conta e seleciona "Salvar".

# O sistema atualiza a conta e recalcula automaticamente apenas o valor das parcelas ainda não pagas.


# 🟠 [A3] - REMOVER CONTA PARCELADA (EXCLUSÃO LÓGICA)
# ---------------------------------------------------------------
# O ator executa [A1] e seleciona uma conta parcelada que não possua nenhuma parcela paga e esteja com status "Aberta" ou "Atrasada".

# O ator seleciona a opção 'Remover', informa o motivo da remoção e confirma.

# O sistema realiza a remoção lógica e a conta parcelada deixa de aparecer nas listagens.


# 🟠 [A4] - CAMPOS DE PARCELAMENTO NÃO PREENCHIDOS
# ---------------------------------------------------------------
# O ator seleciona o Tipo "Parcelada", mas tenta salvar deixando o Número de parcelas ou o Intervalo 
# entre parcelas em branco.

# O sistema bloqueia o salvamento e exibe mensagem de erro exigindo o preenchimento obrigatório 
# desses campos.


# 🟣 [RN1] - GERAÇÃO E INTEGRIDADE DE PARCELAS
# ---------------------------------------------------------------
# No cadastro do tipo Parcelada, o tesoureiro informa o valor total, o número de parcelas (> 1) e o 
# intervalo em dias (> 0). O sistema divide e gera automaticamente as parcelas cuja soma equivale ao 
# valor total.

"""
Autoria: Raquel (raquweel)
Cenário: UC002 - Manter conta a pagar parcelada (RF05012)
"""
import json
import os
import time
from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

DATA_FILE = os.path.join('financeiro', 'contas_pagar.json')

class UC002ManterContaParceladaTest(StaticLiveServerTestCase):
    def setUp(self):
        os.makedirs('financeiro', exist_ok=True)
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump([], f)
        self.browser = webdriver.Chrome()
        self.browser.implicitly_wait(3)

    def tearDown(self):
        self.browser.quit()

    def test_fp_a1_a2_a4_conta_parcelada(self):
        self.browser.get(f'{self.live_server_url}/contas-pagar/')

        # [A4] Tenta salvar Parcelada sem número de parcelas (>1) ou intervalo (>0)
        Select(self.browser.find_element(By.NAME, 'tipo')).select_by_visible_text('Parcelada')
        self.browser.find_element(By.NAME, 'nome').send_keys('Compra Notebook')
        self.browser.find_element(By.NAME, 'descricao').send_keys('Equipamento TI')
        self.browser.find_element(By.NAME, 'valor').send_keys('300.00')
        self.browser.find_element(By.NAME, 'data_lancamento').send_keys('2026-12-04')
        self.browser.find_element(By.NAME, 'numero_parcelas').clear()
        self.browser.find_element(By.NAME, 'intervalo_parcelas').clear()
        self.browser.find_element(By.ID, 'btn-salvar').click()
        time.sleep(0.3)

        body_erro = self.browser.find_element(By.TAG_NAME, 'body').text
        self.assertIn('Informe o número de parcelas e o intervalo', body_erro)

        # [FP] Preenche corretamente (3 parcelas de R$ 100,00 com intervalo de 30 dias)
        Select(self.browser.find_element(By.NAME, 'tipo')).select_by_visible_text('Parcelada')
        self.browser.find_element(By.NAME, 'nome').send_keys('Compra Notebook')
        self.browser.find_element(By.NAME, 'descricao').send_keys('Equipamento TI')
        self.browser.find_element(By.NAME, 'valor').send_keys('300.00')
        self.browser.find_element(By.NAME, 'data_lancamento').send_keys('2026-12-04')
        self.browser.find_element(By.NAME, 'numero_parcelas').clear()
        self.browser.find_element(By.NAME, 'numero_parcelas').send_keys('3')
        self.browser.find_element(By.NAME, 'intervalo_parcelas').clear()
        self.browser.find_element(By.NAME, 'intervalo_parcelas').send_keys('30')
        self.browser.find_element(By.ID, 'btn-salvar').click()
        time.sleep(0.3)

        self.assertIn('Conta a pagar cadastrada com sucesso!', self.browser.find_element(By.TAG_NAME, 'body').text)

        # [A1] Consulta detalhes e verifica as 3 parcelas de R$ 100.00 geradas
        self.browser.find_element(By.CLASS_NAME, 'btn-detalhes').click()
        time.sleep(0.3)
        detalhe_text = self.browser.find_element(By.TAG_NAME, 'body').text
        self.assertIn('Parcela 1/3', detalhe_text)
        self.assertIn('Parcela 3/3', detalhe_text)
        self.assertIn('100.00', detalhe_text)

        # [A2] Edita valor total para 600.00 e verifica recálculo para 200.00 por parcela
        self.browser.find_element(By.NAME, 'valor').clear()
        self.browser.find_element(By.NAME, 'valor').send_keys('600.00')
        self.browser.find_element(By.ID, 'btn-editar').click()
        time.sleep(0.3)
        self.assertIn('200.00', self.browser.find_element(By.TAG_NAME, 'body').text)