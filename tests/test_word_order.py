from docx import Document
from pydantic import BaseModel

from doc2json.extractors import extract_text
from doc2json.llm import FakeLLM
from doc2json.pipeline import processar_documento


def _documento_intercalado(caminho):
    documento = Document()
    documento.add_paragraph('Primeira seção')
    tabela = documento.add_table(rows=2, cols=2)
    tabela.cell(0, 0).text = ' Código '
    tabela.cell(0, 1).text = 'Valor'
    tabela.cell(1, 0).text = 'A'
    tabela.cell(1, 1).text = ' '
    documento.add_paragraph(' ')
    documento.add_paragraph('Segunda seção')
    tabela = documento.add_table(rows=1, cols=1)
    tabela.cell(0, 0).text = 'B'
    documento.add_paragraph('Fim')
    documento.save(str(caminho))
    return 'Primeira seção\nCódigo | Valor\nA | \nSegunda seção\nB\nFim'


def test_extrai_paragrafos_e_tabelas_na_ordem_original(tmp_path):
    caminho = tmp_path / 'intercalado.docx'
    esperado = _documento_intercalado(caminho)

    assert extract_text(caminho) == esperado


def test_pipeline_preserva_a_ordem_no_texto_enviado_ao_llm_falso(tmp_path):
    class Saida(BaseModel):
        titulo: str

    caminho = tmp_path / 'intercalado.docx'
    esperado = _documento_intercalado(caminho)
    llm = FakeLLM(['{"titulo": "Exemplo"}'])

    resultado = processar_documento(caminho, Saida, llm)

    assert resultado.titulo == 'Exemplo'
    assert len(llm.chamadas) == 1
    assert f'<documento>\n{esperado}\n</documento>' in llm.chamadas[0]


def test_extrai_documentos_sem_tabelas_ou_sem_paragrafos(tmp_path):
    so_texto = tmp_path / 'texto.docx'
    documento = Document()
    documento.add_paragraph('  Texto  ')
    documento.add_paragraph('')
    documento.save(str(so_texto))
    assert extract_text(so_texto) == '  Texto  '

    so_tabela = tmp_path / 'tabela.docx'
    documento = Document()
    tabela = documento.add_table(rows=1, cols=2)
    tabela.cell(0, 0).text = 'X'
    tabela.cell(0, 1).text = ' Y '
    documento.save(str(so_tabela))
    assert extract_text(so_tabela) == 'X | Y'
