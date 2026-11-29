import json
import os
from urllib.error import HTTPError
from urllib.request import Request, urlopen


class OllamaLLM:
    """Executa a extração com um modelo instalado no Ollama."""

    def __init__(self, model_id: str | None = None, base_url: str | None = None):
        self.model_id = model_id or os.environ.get('OLLAMA_MODEL', 'qwen3:4b')
        self.base_url = (base_url or os.environ.get('OLLAMA_HOST', 'http://127.0.0.1:11434')).rstrip('/')
        if not self.base_url.startswith(('http://', 'https://')):
            self.base_url = f'http://{self.base_url}'

    def complete(self, prompt: str) -> str:
        request = Request(
            f'{self.base_url}/api/chat',
            data=json.dumps({
                'model': self.model_id,
                'messages': [{'role': 'user', 'content': prompt}],
                'format': 'json',
                'stream': False,
                'options': {'temperature': 0},
            }).encode('utf-8'),
            headers={'Content-Type': 'application/json'},
            method='POST',
        )
        try:
            with urlopen(request, timeout=120) as response:
                data = json.load(response)
        except HTTPError as erro:
            if erro.code == 404:
                raise RuntimeError(
                    f'Modelo {self.model_id} não encontrado. Execute ollama pull {self.model_id}.'
                ) from erro
            raise RuntimeError(f'Ollama retornou HTTP {erro.code}.') from erro
        except OSError as erro:
            raise RuntimeError('Não foi possível acessar o Ollama. Confira o serviço e OLLAMA_HOST.') from erro
        except (UnicodeDecodeError, json.JSONDecodeError) as erro:
            raise RuntimeError('Ollama retornou uma resposta inválida.') from erro

        message = data.get('message') if isinstance(data, dict) else None
        content = message.get('content') if isinstance(message, dict) else None
        if not isinstance(content, str) or not content.strip():
            raise RuntimeError('Ollama retornou uma resposta sem conteúdo.')
        return content
