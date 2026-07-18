"""Camada de síntese para resumos executivos.

O princípio desta camada é simples: cálculo e comunicação nunca se misturam.
A lógica determinística e os valores numéricos já foram calculados pelo motor
em domain.finding e devem ser apenas traduzidos aqui para um texto executivo,
sem qualquer reprocessamento ou decisão de negócio.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from domain.finding import Finding
from synthesis.validator import get_neutral_fallback_text, validate_ai_paragraph


SYNTHESIS_GUARDRAILS: str = (
    "Instruções obrigatórias para a síntese executiva:\n"
    "- NUNCA alterar, arredondar, recalcular ou inventar qualquer valor "
    "monetário. Os valores em R$ fornecidos são finais e auditados.\n"
    "- NUNCA reordenar o ranking de prioridade apresentado — a ordem já "
    "reflete o priority_score calculado pelo motor.\n"
    "- NUNCA sugerir uma ação diferente da que já está em acao_recomendada "
    "para cada item (liquidar, renegociar, ajustar_compra) — não inventar "
    "uma quarta opção nem contradizer a ação já definida.\n"
    "- A resposta deve ser APENAS um parágrafo corrido de contexto executivo "
    "(2 a 4 frases), sem repetir a lista completa de itens (isso já será "
    "renderizado separadamente por template determinístico em T18) e sem "
    "usar marcadores, listas ou tabelas.\n"
    "- Se não for possível cumprir essas restrições, responder apenas com a "
    'string exata: "SINTESE_INDISPONIVEL".'
)


class SynthesisProvider(Protocol):
    """Contrato mínimo para um provedor de síntese textual."""

    def synthesize(self, prompt: str) -> str:
        """Recebe um prompt e retorna um texto resumido."""


@dataclass(frozen=True)
class ExecutiveSummaryResult:
    """Resultado padronizado da geração de um resumo executivo."""

    summary_text: str
    findings_considered: int
    provider_used: str
    fallback_used: bool


def _format_brazilian_currency(value: float) -> str:
    """Formata um valor monetário no padrão brasileiro para o prompt."""
    return f"R$ {value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def generate_executive_summary(
    findings: list[Finding],
    provider: SynthesisProvider,
) -> ExecutiveSummaryResult:
    """Gera um resumo executivo a partir de findings já calculados.

    A função nunca recalcula giro, valor imobilizado, priority_score ou ação
    recomendada. Ela apenas filtra exclusões aplicadas pelo usuário e traduz
    os achados em um prompt para um provedor de síntese.
    """

    findings_considerados: list[Finding] = [
        finding for finding in findings if finding.excluded_by_user is not True
    ]

    if not findings_considerados:
        return ExecutiveSummaryResult(
            summary_text=(
                "Nenhum item de baixo giro identificado após exclusões "
                "aplicadas."
            ),
            findings_considered=0,
            provider_used="none",
            fallback_used=True,
        )

    findings_para_prompt: list[Finding] = sorted(
        findings_considerados,
        key=lambda finding: finding.valor_imobilizado,
        reverse=True,
    )

    linhas_prompt: list[str] = []
    for finding in findings_para_prompt:
        nome_produto: str = finding.nome_produto or "Sem nome"
        linhas_prompt.append(
            "- "
            f"sku={finding.sku}; nome_produto={nome_produto}; "
            f"categoria={finding.categoria}; "
            f"valor_imobilizado={_format_brazilian_currency(finding.valor_imobilizado)}; "
            f"giro={finding.giro:.2f}; acao_recomendada={finding.acao_recomendada}"
        )

    lista_formatada: str = "\n".join(linhas_prompt)
    prompt: str = (
        f"{SYNTHESIS_GUARDRAILS}\n\n"
        "Achados considerados, ordenados por valor imobilizado decrescente:\n"
        f"{lista_formatada}\n\n"
        "Escreva apenas um parágrafo corrido de contexto executivo, em português, "
        "em 2 a 4 frases, sem repetir a lista completa de itens."
    )
    # TODO T18b: tratar "SINTESE_INDISPONIVEL" como equivalente a fallback.

    try:
        summary_text: str = provider.synthesize(prompt)
    except Exception:
        return ExecutiveSummaryResult(
            summary_text="Resumo executivo não disponível no momento.",
            findings_considered=len(findings_considerados),
            provider_used=provider.__class__.__name__,
            fallback_used=True,
        )

    validation_result = validate_ai_paragraph(
        ai_paragraph=summary_text,
        findings_considerados=findings_considerados,
        total_capital_parado=sum(
            finding.valor_imobilizado for finding in findings_considerados
        ),
    )
    if not validation_result.is_valid:
        return ExecutiveSummaryResult(
            summary_text=get_neutral_fallback_text(len(findings_considerados)),
            findings_considered=len(findings_considerados),
            provider_used=provider.__class__.__name__,
            fallback_used=True,
        )

    return ExecutiveSummaryResult(
        summary_text=summary_text,
        findings_considered=len(findings_considerados),
        provider_used=provider.__class__.__name__,
        fallback_used=False,
    )
