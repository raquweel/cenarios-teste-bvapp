'''
UC003 - Manter conta a pagar recorrente 

Objetivo: Permitir que o tesoureiro possa cadastrar, consultar, editar e remover logicamente contas a pagar recorrentes no sistema.

Requisitos:
- RF05012

Ator:
- Tesoureiro
'''

# 🟢 [FP] - FLUXO PRINCIPAL (CRUD COMPLETO - CONTA RECORRENTE)
# ---------------------------------------------------------------

# O ator (Tesoureiro) acessa a página de cadastro de contas a pagar e seleciona o Tipo "Recorrente".

# O ator preenche os dados obrigatórios da conta: Nome, Descrição, Prestador existente, Valor (R$), Data de lançamento, 
# Intervalo entre parcelas (dias maior que 0), Tipo de juros, Taxa de juros (%) e Status inicial "Aberta". [A4]

# Ao concluir o preenchimento, o ator seleciona a opção "Salvar". [A2][A3]

# O sistema valida que o intervalo entre parcelas (dias) foi preenchido e salva a conta recorrente. [RN1]

# O sistema exibe a mensagem "Conta a pagar cadastrada com sucesso!".

# O ator acessa a consulta de detalhes da conta recorrente. [A1]

# O sistema exibe os dados da conta recorrente, as parcelas já geradas por ciclo, os comprovantes e o histórico de alterações.


# 🟠 [A1] - CONSULTAR DETALHES DA CONTA RECORRENTE
# ---------------------------------------------------------------
# O ator acessa a listagem geral (RF05020) e seleciona uma conta recorrente cadastrada.

# O sistema exibe o detalhe contendo a periodicidade em dias, os dados da conta e as parcelas vinculadas.


# 🟠 [A2] - EDITAR CONTA RECORRENTE
# ---------------------------------------------------------------
# O ator executa [A1] e seleciona a opção para editar a conta recorrente.

# O sistema exibe o formulário de edição com os campos preenchidos.

# O ator altera o valor ou o intervalo em dias da conta e seleciona "Salvar".

# O sistema atualiza a conta e aplica os novos dados às parcelas em aberto e aos próximos ciclos gerados.


# 🟠 [A3] - REMOVER CONTA RECORRENTE (EXCLUSÃO LÓGICA)
# ---------------------------------------------------------------
# O ator executa [A1] e seleciona uma conta recorrente sem parcela paga e com status "Aberta" ou "Atrasada".

# O ator seleciona a opção 'Remover', informa o motivo da remoção e confirma.

# O sistema realiza a remoção lógica, interrompendo novos ciclos e ocultando a conta das listagens.


# 🟠 [A4] - INTERVALO DE RECORRÊNCIA NÃO PREENCHIDO
# ---------------------------------------------------------------
# O ator seleciona o Tipo "Recorrente", mas tenta salvar sem informar o Intervalo entre parcelas (dias).

# O sistema bloqueia o salvamento e exige o preenchimento do intervalo em dias.


# 🟣 [RN1] - REGRA DE CONTA RECORRENTE
# ---------------------------------------------------------------
# Conta recorrente exige intervalo entre parcelas (dias > 0) e gera uma nova parcela a cada ciclo 
# pela rotina automática do sistema (mesma rotina do RF05004).

"""
Autoria: Raquel (raquweel)
Cenário: UC003 - Manter conta a pagar recorrente (RF05012)
"""
import json
import os
import time
from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

DATA_FILE = os.path.join('financeiro', 'contas_pagar.json')

class UC003ManterContaRecorrenteTest(StaticLiveServerTestCase):
    def setUp(self):
        os.makedirs('financeiro', exist_ok=True)
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump([], f)
        self.browser = webdriver.Chrome()
        self.browser.implicitly_wait(3)

    def tearDown(self):
        self.browser.quit()

    def test_fp_a1_a2_a3_a4_conta_recorrente(self):
        self.browser.get(f'{self.live_server_url}/contas-pagar/')

        # [A4] Tenta salvar Recorrente sem intervalo (>0)
        Select(self.browser.find_element(By.NAME, 'tipo')).select_by_visible_text('Recorrente')
        self.browser.find_element(By.NAME, 'nome').send_keys('Aluguel Sala')
        self.browser.find_element(By.NAME, 'descricao').send_keys('Aluguel comercial mensal')
        self.browser.find_element(By.NAME, 'valor').send_keys('1500.00')
        self.browser.find_element(By.NAME, 'data_lancamento').send_keys('2026-12-04')
        self.browser.find_element(By.NAME, 'intervalo_parcelas').clear()
        self.browser.find_element(By.ID, 'btn-salvar').click()
        time.sleep(0.3)

        body_erro = self.browser.find_element(By.TAG_NAME, 'body').text
        self.assertIn('Informe o intervalo em dias para conta recorrente', body_erro)

        # [FP] Preenche corretamente com intervalo de 30 dias
        Select(self.browser.find_element(By.NAME, 'tipo')).select_by_visible_text('Recorrente')
        self.browser.find_element(By.NAME, 'nome').send_keys('Aluguel Sala')
        self.browser.find_element(By.NAME, 'descricao').send_keys('Aluguel comercial mensal')
        self.browser.find_element(By.NAME, 'valor').send_keys('1500.00')
        self.browser.find_element(By.NAME, 'data_lancamento').send_keys('2026-12-04')
        self.browser.find_element(By.NAME, 'intervalo_parcelas').clear()
        self.browser.find_element(By.NAME, 'intervalo_parcelas').send_keys('30')
        self.browser.find_element(By.ID, 'btn-salvar').click()
        time.sleep(0.3)

        self.assertIn('Conta a pagar cadastrada com sucesso!', self.browser.find_element(By.TAG_NAME, 'body').text)

        # [A1] Consulta detalhes e verifica periodicidade em dias
        self.browser.find_element(By.CLASS_NAME, 'btn-detalhes').click()
        time.sleep(0.3)
        detalhe_text = self.browser.find_element(By.TAG_NAME, 'body').text
        self.assertIn('Periodicidade: 30 dias', detalhe_text)

        # [A2] Edita valor e verifica atualização
        self.browser.find_element(By.NAME, 'valor').clear()
        self.browser.find_element(By.NAME, 'valor').send_keys('1650.00')
        self.browser.find_element(By.ID, 'btn-editar').click()
        time.sleep(0.3)
        self.assertIn('1650.00', self.browser.find_element(By.TAG_NAME, 'body').text)

        # [A3] Remoção lógica
        self.browser.find_element(By.NAME, 'motivo_remocao').send_keys('Encerramento de contrato')
        self.browser.find_element(By.ID, 'btn-remover').click()
        time.sleep(0.3)
        body_final = self.browser.find_element(By.TAG_NAME, 'body').text
        self.assertIn('Conta removida logicamente!', body_final)
        self.assertNotIn('Aluguel Sala', body_final)