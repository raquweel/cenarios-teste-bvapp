'''
UC001 - Manter contas a pagar 

Objetivo: Permitir que o tesoureiro possa cadastrar, consultar, editar e remover logicamente contas a pagar no sistema.

Requisitos:
- RF05012

Ator:
- Tesoureiro
'''

# 🟢 [FP] - FLUXO PRINCIPAL (CRUD COMPLETO)
# ---------------------------------------------------------------
# O ator (Tesoureiro) acessa a página de cadastro de contas a pagar. Ele verifica que existem os campos:
# - Tipo (Parcelada ou Recorrente)
# - Nome
# - Descrição
# - Prestador  
# - Valor (R$)
# - Data de lançamento
# - Número de parcelas (exibido quando Parcelada)
# - Intervalo entre parcelas (dias)
# - Tipo de juros
# - Taxa de juros (%)
# - Anexo da nota fiscal ou boleto (opcional)
# - Status inicial (Aberta ou Cancelada)
# - Opções: Botão "Salvar" e Botão "Cancelar"

# O ator seleciona o Tipo "Recorrente" e define o Intervalo entre parcelas como "0" dias 
# para caracterizar uma conta única (sem recorrência e sem número de parcelas).

# O ator preenche os demais dados: Nome, Descrição, Prestador existente, 
# Valor (R$), Data de lançamento, Tipo de juros, Taxa de juros (%) e Status inicial "Aberta". 
# Quando o tesoureiro preenche o formulário, antes de clicar em salvar, 
# ele pode escolher anexar um boleto [A4].

# Ao concluir o cadastro, ele seleciona a opção "Salvar". [A2][A3]

# O sistema verifica que os dados estão corretos. [RN1]

# O sistema salva a conta a pagar e exibe a mensagem "Conta a pagar cadastrada com sucesso!".

# O ator acessa a consulta de detalhes da conta.

# O sistema exibe os dados da conta, sua parcela única, os comprovantes e o histórico de alterações.


# 🟠 [A1] - CONSULTAR DETALHES DA CONTA A PAGAR
# ---------------------------------------------------------------
# O ator acessa a listagem geral (RF05020) e seleciona uma conta cadastrada.
# O sistema exibe o detalhe contendo os dados da conta, suas parcelas, os comprovantes e o histórico de alterações.


# 🟠 [A2] - EDITAR CONTA A PAGAR
# ---------------------------------------------------------------
# O ator executa [A1] e seleciona a opção para editar a conta.
# O sistema exibe o formulário de edição com os campos preenchidos.
# O ator altera o valor da conta e seleciona "Salvar".
# O sistema atualiza a conta e as parcelas ainda não pagas.


# 🟠 [A3] - REMOVER CONTA A PAGAR (EXCLUSÃO LÓGICA)
# ---------------------------------------------------------------
# O ator (Tesoureiro) executa [A1] e seleciona uma conta sem parcela paga e com status "Aberta" ou "Atrasada".
# O ator seleciona a opção 'Remover', informa o motivo da remoção e confirma.
# O sistema realiza a remoção lógica e a conta deixa de aparecer nas listagens.


# 🟠 [A4] - ANEXAR NOTA FISCAL OU BOLETO
# ---------------------------------------------------------------
# O ator seleciona o campo "Anexo da nota fiscal ou boleto" e escolhe um arquivo nos formatos PDF, JPEG, JPG ou PNG.
# O sistema anexa o arquivo ao cadastro da conta.


# 🟣 [RN1] - REGRAS DE CADASTRO E PERMISSÃO
# ---------------------------------------------------------------
# Somente o Tesoureiro cadastra e remove contas a pagar. Fornecedor e Categoria vêm dos cadastros existentes.
# Uma conta única é cadastrada selecionando o tipo Recorrente com intervalo de 0 dias (sem recorrência). 
# Anexo é opcional (PDF, JPEG, JPG, PNG).

"""
Autoria: Raquel (raquweel)
Cenário: UC001 - Manter contas a pagar (RF05012)
"""
import json
import os
import time
from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

DATA_FILE = os.path.join('financeiro', 'contas_pagar.json')

class UC001ManterContasPagarTest(StaticLiveServerTestCase):
    def setUp(self):
        os.makedirs('financeiro', exist_ok=True)
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump([], f)
        self.browser = webdriver.Chrome()
        self.browser.implicitly_wait(3)

    def tearDown(self):
        self.browser.quit()

    def test_fp_a1_a2_a3_crud_contas_a_pagar(self):
        # [FP] Tesoureiro acessa a página de cadastro de contas a pagar
        self.browser.get(f'{self.live_server_url}/contas-pagar/')

        # Preenche formulário de conta única (Recorrente + intervalo 0)
        Select(self.browser.find_element(By.NAME, 'tipo')).select_by_visible_text('Recorrente')
        self.browser.find_element(By.NAME, 'nome').send_keys('Internet Fibra')
        self.browser.find_element(By.NAME, 'descricao').send_keys('Mensalidade link dedicado')
        Select(self.browser.find_element(By.NAME, 'fornecedor')).select_by_visible_text('Vivo Empresas')
        Select(self.browser.find_element(By.NAME, 'categoria')).select_by_visible_text('Telecomunicações')
        self.browser.find_element(By.NAME, 'valor').send_keys('250.00')
        self.browser.find_element(By.NAME, 'data_lancamento').send_keys('2026-12-04')
        self.browser.find_element(By.NAME, 'intervalo_parcelas').clear()
        self.browser.find_element(By.NAME, 'intervalo_parcelas').send_keys('30')
        Select(self.browser.find_element(By.NAME, 'tipo_juros')).select_by_visible_text('Simples')
        self.browser.find_element(By.NAME, 'taxa_juros').send_keys('1.5')
        Select(self.browser.find_element(By.NAME, 'status')).select_by_visible_text('Aberta')

        self.browser.find_element(By.ID, 'btn-salvar').click()

        # Verifica mensagem de sucesso [FP]
        body_text = self.browser.find_element(By.TAG_NAME, 'body').text
        self.assertIn('Conta a pagar cadastrada com sucesso!', body_text)
        self.assertIn('Internet Fibra', body_text)

        # [A1] Consultar detalhes
        self.browser.find_element(By.CLASS_NAME, 'btn-detalhes').click()
        self.assertIn('Mensalidade link dedicado', self.browser.find_element(By.TAG_NAME, 'body').text)

        # [A2] Editar valor da conta
        self.browser.find_element(By.NAME, 'valor').clear()
        self.browser.find_element(By.NAME, 'valor').send_keys('299.90')
        self.browser.find_element(By.ID, 'btn-editar').click()
        self.assertIn('299.90', self.browser.find_element(By.TAG_NAME, 'body').text)

       # [A3] Remoção lógica com motivo
        self.browser.find_element(By.NAME, 'motivo_remocao').send_keys('Contrato cancelado')
        self.browser.find_element(By.ID, 'btn-remover').click()
        time.sleep(0.5)
        body_final = self.browser.find_element(By.TAG_NAME, 'body').text
        self.assertIn('Conta removida logicamente!', body_final)
        self.assertNotIn('Internet Fibra', body_final)