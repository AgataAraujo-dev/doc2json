from pathlib import Path

from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph


def extract_word(caminho: Path) -> str:
    documento = Document(str(caminho))
    partes = []

    # Parágrafos e tabelas compartilham a mesma sequência no corpo do documento.
    for bloco in documento.iter_inner_content():
        if isinstance(bloco, Paragraph):
            if bloco.text.strip():
                partes.append(bloco.text)
        elif isinstance(bloco, Table):
            for linha in bloco.rows:
                celulas = [celula.text.strip() for celula in linha.cells]
                partes.append(' | '.join(celulas))

    return '\n'.join(partes)
