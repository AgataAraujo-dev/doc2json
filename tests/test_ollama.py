import io
import json
from unittest.mock import Mock
from urllib.error import HTTPError, URLError

import pytest

from doc2json.cli import criar_llm
from doc2json.llm.ollama import OllamaLLM


def test_ollama_config_e_chamada_json(monkeypatch):
    monkeypatch.setenv('OLLAMA_HOST', '127.0.0.1:11435/')
    monkeypatch.setenv('OLLAMA_MODEL', 'modelo-local')
    opener = Mock(return_value=io.BytesIO(b'{"message":{"content":"{}"}}'))
    monkeypatch.setattr('doc2json.llm.ollama.urlopen', opener)

    assert criar_llm('ollama').complete('Extraia os dados.') == '{}'
    request = opener.call_args.args[0]
    assert request.full_url == 'http://127.0.0.1:11435/api/chat'
    assert request.get_method() == 'POST'
    assert json.loads(request.data) == {
        'model': 'modelo-local',
        'messages': [{'role': 'user', 'content': 'Extraia os dados.'}],
        'format': 'json',
        'stream': False,
        'options': {'temperature': 0},
    }


@pytest.mark.parametrize(
    ('failure', 'expected'),
    [
        (URLError('offline'), 'Confira o serviço'),
        (HTTPError(None, 404, 'missing model', None, None), 'ollama pull modelo-local'),
        (HTTPError(None, 503, 'unavailable', None, None), 'HTTP 503'),
    ],
)
def test_falhas_do_ollama(monkeypatch, failure, expected):
    opener = Mock(side_effect=failure)
    monkeypatch.setattr('doc2json.llm.ollama.urlopen', opener)
    with pytest.raises(RuntimeError, match=expected):
        OllamaLLM(model_id='modelo-local').complete('Teste')


@pytest.mark.parametrize(
    ('payload', 'expected'),
    [(b'<html>', 'resposta inv'), (b'{"message":{"content":""}}', 'sem conteúdo')],
)
def test_respostas_invalidas(monkeypatch, payload, expected):
    opener = Mock(return_value=io.BytesIO(payload))
    monkeypatch.setattr('doc2json.llm.ollama.urlopen', opener)
    with pytest.raises(RuntimeError, match=expected):
        OllamaLLM(model_id='modelo-local').complete('Teste')
