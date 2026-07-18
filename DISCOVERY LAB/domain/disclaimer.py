STANDARD_DISCLAIMER = (
    "A análise considera apenas os dados quantitativos fornecidos, como giro de estoque "
    "e valor imobilizado calculados a partir das planilhas enviadas. Ela não leva em conta "
    "contexto estratégico do negócio, como contratos especiais, sazonalidade, "
    "relacionamento com fornecedores ou decisões de posicionamento de mercado. "
    "Por isso, você pode excluir manualmente qualquer item antes de agir sobre a recomendação."
)


def get_disclaimer() -> str:
    return STANDARD_DISCLAIMER
