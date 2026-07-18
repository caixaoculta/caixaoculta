"""Validação de parágrafos de síntese executiva gerados por IA.

Este módulo implementa uma checagem leve e determinística para garantir que o
texto produzido por um provedor generativo respeite os guardrails de síntese.
Ele nunca deve lançar exceções: em caso de entrada inválida ou texto malformado,
a validação retorna um resultado explícito e seguro.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from domain.finding import Finding


@dataclass(frozen=True)
class ValidationResult:
    """Resultado de validação de um parágrafo gerado por IA."""

    is_valid: bool
    reason: str | None = None


def extract_monetary_values(text: str) -> list[float]:
    """Extrai valores monetários no formato brasileiro R$ X.XXX,XX.

    A função usa uma regex restrita para localizar apenas valores no formato
    brasileiro esperado. Se a conversão falhar para alguma ocorrência, ela é
    ignorada silenciosamente para que a validação nunca quebre por causa de um
    texto malformado.
    """

    values: list[float] = []
    pattern = re.compile(r"R\$\s*(\d{1,3}(?:\.\d{3})*|\d+),(\d{2})")

    for match in pattern.finditer(text):
        try:
            integer_part = match.group(1).replace(".", "")
            decimal_part = match.group(2)
            value = float(f"{integer_part}.{decimal_part}")
        except ValueError:
            continue

        values.append(value)

    return values


def extract_mentioned_skus(text: str, known_skus: set[str]) -> set[str]:
    """Retorna o subconjunto de SKUs conhecidos que aparecem no texto.

    A checagem é feita por regex de token completo para evitar falsos positivos
    como "A1" dentro de "A10".
    """

    mentioned: set[str] = set()
    for sku in known_skus:
        pattern = re.compile(rf"(?<!\w){re.escape(sku)}(?!\w)")
        if pattern.search(text):
            mentioned.add(sku)

    return mentioned


def has_forbidden_list_markers(text: str) -> bool:
    """Detecta marcadores de lista em linhas do texto.

    O guardrail exige um parágrafo corrido, portanto qualquer linha iniciando
    com lista, bullet ou numeração é considerada inválida.
    """

    for line in text.splitlines():
        stripped = line.lstrip()
        if stripped.startswith(("-", "*", "•")):
            return True
        if re.match(r"^\d+\.", stripped):
            return True

    return False


def validate_ai_paragraph(
    ai_paragraph: str,
    findings_considerados: list[Finding],
    total_capital_parado: float,
) -> ValidationResult:
    """Valida se um parágrafo gerado pela IA respeita os guardrails.

    A validação é sequencial: a primeira regra que falhar interrompe a análise
    e retorna o motivo correspondente. A função nunca lança exceções; em caso
    de entrada inconsistente, ela retorna um resultado explícito.
    """

    if not ai_paragraph.strip() or ai_paragraph.strip() == "SINTESE_INDISPONIVEL":
        return ValidationResult(
            is_valid=False,
            reason="Provider sinalizou indisponibilidade ou retornou texto vazio.",
        )

    if has_forbidden_list_markers(ai_paragraph):
        return ValidationResult(
            is_valid=False,
            reason="Texto contém marcadores de lista, viola guardrail de parágrafo corrido.",
        )

    allowed_values = {
        round(finding.valor_imobilizado, 2) for finding in findings_considerados
    }
    allowed_values.add(round(total_capital_parado, 2))

    extracted_values = extract_monetary_values(ai_paragraph)
    if extracted_values:
        for value in extracted_values:
            candidate_matches = [
                allowed_value
                for allowed_value in allowed_values
                if abs(value - allowed_value) <= 0.01
            ]
            if not candidate_matches:
                return ValidationResult(
                    is_valid=False,
                    reason="Valor monetário mencionado no texto não corresponde a nenhum valor calculado.",
                )

    # Limitação aceita por ora: só temos acesso aos SKUs dos findings
    # considerados aqui. Idealmente esta função receberia também os SKUs
    # excluídos para detectar vazamento de informação e impedir a menção de
    # itens fora do escopo considerado.
    allowed_skus = {finding.sku for finding in findings_considerados}
    text_sku_candidates = {
        token
        for token in re.findall(r"\b[A-Za-z]{1,10}\d{1,10}\b", ai_paragraph)
    }
    known_skus_for_check = allowed_skus | text_sku_candidates
    mentioned_skus = extract_mentioned_skus(ai_paragraph, known_skus_for_check)
    if any(sku not in allowed_skus for sku in mentioned_skus):
        return ValidationResult(
            is_valid=False,
            reason="SKU mencionado no texto não corresponde a nenhum finding considerado.",
        )

    return ValidationResult(is_valid=True, reason=None)


def get_neutral_fallback_text(quantidade_itens: int) -> str:
    """Retorna um texto neutro de fallback para resumos inválidos."""

    return (
        f"Foram identificados {quantidade_itens} itens de baixo giro nesta análise. "
        "Consulte o ranking detalhado abaixo para os valores e ações recomendadas "
        "de cada item."
    )
