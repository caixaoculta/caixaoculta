"""Renderização do relatório executivo final.

A separação entre cálculo e comunicação é fundamental nesta camada:
valores, rankings e totais são calculados deterministicamente em Python
com base nos objetos Finding, enquanto o template Jinja2 apenas posiciona
o texto já formatado no relatório final.
"""

from __future__ import annotations

from typing import Any

from jinja2 import Template

from domain.disclaimer import get_disclaimer
from domain.finding import Finding
from synthesis.executive_summary import _format_brazilian_currency


def render_executive_report(
    findings: list[Finding],
    ai_context_paragraph: str,
) -> str:
    """Renderiza o relatório executivo final a partir de findings e do contexto IA.

    Args:
        findings: Lista de findings já calculados pelo motor determinístico.
        ai_context_paragraph: Parágrafo de contexto gerado pela IA, inserido
            literalmente no relatório.

    Returns:
        String contendo o relatório final renderizado.
    """
    findings_to_render: list[Finding] = [
        finding for finding in findings if finding.excluded_by_user is not True
    ]

    total_capital_parado: float = sum(
        finding.valor_imobilizado for finding in findings_to_render
    )
    top_3: list[Finding] = sorted(
        findings_to_render,
        key=lambda finding: finding.priority_score,
        reverse=True,
    )[:3]

    top_3_rows: list[dict[str, Any]] = []
    for finding in top_3:
        top_3_rows.append(
            {
                "nome_produto": finding.nome_produto or "Sem nome",
                "sku": finding.sku,
                "valor_imobilizado": _format_brazilian_currency(
                    finding.valor_imobilizado
                ),
                "giro": f"{finding.giro:.2f}",
                "acao_recomendada": finding.acao_recomendada,
            }
        )

    template_text: str = """
Descoberta Executiva — Capital Parado em Estoque

Resumo consolidado:
- Capital parado total: {{ total_capital_parado }}
- Itens de baixo giro identificados: {{ total_itens }}

Top 3 por prioridade:
{% for item in top_3 %}
- {{ item.nome_produto }} | SKU: {{ item.sku }} | Valor imobilizado: {{ item.valor_imobilizado }} | Giro: {{ item.giro }} | Ação recomendada: {{ item.acao_recomendada }}
{% endfor %}

Contexto
{{ ai_context_paragraph }}

{{ disclaimer }}
"""

    template: Template = Template(template_text)
    rendered_report: str = template.render(
        total_capital_parado=_format_brazilian_currency(total_capital_parado),
        total_itens=len(findings_to_render),
        top_3=top_3_rows,
        ai_context_paragraph=ai_context_paragraph,
        disclaimer=get_disclaimer(),
    )

    return rendered_report.strip()
