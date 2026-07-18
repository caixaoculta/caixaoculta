"""Implementação concreta de provedor de síntese usando a API da Groq.

Esta classe satisfaz o contrato de SynthesisProvider definido em
synthesis.executive_summary e pode ser trocada por outro provedor
(Anthropic, OpenAI, etc.) sem alterar a função generate_executive_summary.
"""

from __future__ import annotations

import os
from typing import Any

import requests


class GroqSynthesisProvider:
    """Provedor concreto de síntese textual via API da Groq.

    Esta implementação é substituível para o protocolo SynthesisProvider (T16)
    e encapsula a integração com o endpoint compatível com OpenAI da Groq.
    """

    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
        timeout_seconds: float = 15.0,
    ) -> None:
        """Inicializa o provedor com credenciais e modelo.

        Args:
            api_key: Chave da API da Groq. Se não for fornecida, tenta usar a
                variável de ambiente GROQ_API_KEY.
            model: Nome do modelo Groq a ser usado. Se não for fornecido, tenta
                usar a variável de ambiente GROQ_MODEL ou o padrão
                "llama-3.3-70b-versatile".
            timeout_seconds: Timeout em segundos para a requisição HTTP.

        Raises:
            ValueError: Quando a chave da API não estiver disponível.
        """
        resolved_api_key: str | None = api_key or os.environ.get("GROQ_API_KEY")
        if not resolved_api_key:
            raise ValueError(
                "GROQ_API_KEY não foi fornecida nem definida na variável de ambiente."
            )

        resolved_model: str | None = model or os.environ.get(
            "GROQ_MODEL", "llama-3.3-70b-versatile"
        )
        if not resolved_model:
            resolved_model = "llama-3.3-70b-versatile"

        self.api_key: str = resolved_api_key
        self.model: str = resolved_model
        self.timeout_seconds: float = timeout_seconds

    def synthesize(self, prompt: str) -> str:
        """Envia um prompt para a API da Groq e retorna o texto sintetizado."""
        payload: dict[str, Any] = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.3,
            "max_tokens": 300,
        }
        headers: dict[str, str] = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            json=payload,
            headers=headers,
            timeout=self.timeout_seconds,
        )

        if response.status_code != 200:
            body_excerpt: str = response.text[:300]
            raise RuntimeError(
                f"Erro ao chamar Groq API (status {response.status_code}): {body_excerpt}"
            )

        try:
            content: str = response.json()["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise RuntimeError(
                "Resposta inesperada da API da Groq: estrutura de choices/message/content não encontrada."
            ) from exc

        if not isinstance(content, str):
            raise RuntimeError("Resposta inesperada da API da Groq: conteúdo não é uma string.")

        return content.strip()
