import re
from datetime import date, datetime
from typing import List, Optional, Union

import polars as pl


def sanitize_currency_to_float(value: Union[str, float, int, None]) -> Optional[float]:
    """
    Converte um valor monetário em formato brasileiro para float.

    Aceita:
        - str  : "R$ 1.500,50", "1.500,50", "(1.500,00)", etc.
        - float: retorna float(value)
        - int  : retorna float(value)
        - None : retorna None

    Strings vazias ou só com espaços retornam None.
    Strings que, após limpeza, não representem número válido,
    levantam ValueError com o valor original.
    """
    if value is None:
        return None

    if isinstance(value, bool):
        raise ValueError(f"Valor monetário inválido (booleano): '{value}'")

    if isinstance(value, (float, int)):
        return float(value)

    if not isinstance(value, str):
        raise ValueError(f"Tipo inesperado para valor monetário: {type(value)}")

    s = value.strip()
    if not s:
        return None

    s = s.replace("\u00A0", " ").strip()

    negative = False
    if s.startswith("(") and s.endswith(")"):
        s = s[1:-1].strip()
        negative = True
    elif "-" in s or "–" in s:
        negative = True
        s = s.replace("-", "").replace("–", "")

    s = re.sub(r"R\$\s*", "", s, flags=re.IGNORECASE)

    s = s.strip()
    if not s:
        raise ValueError(f"Valor monetário inválido: '{value}'")

    if "," in s:
        s = s.replace(".", "")
        s = s.replace(",", ".")

    s = re.sub(r"[^\d.]", "", s)

    if not s:
        raise ValueError(f"Valor monetário inválido: '{value}'")

    try:
        result = float(s)
        if negative:
            result = -result
        return result
    except ValueError:
        raise ValueError(f"Valor monetário inválido: '{value}'")


def sanitize_dataframe_currency_columns(df: pl.DataFrame, columns: List[str]) -> pl.DataFrame:
    """
    Aplica sanitize_currency_to_float a cada coluna informada,
    convertendo os valores para float. Se algum valor não puder
    ser convertido, a exceção original é propagada.
    """
    for col in columns:
        df = df.with_columns(
            pl.col(col)
            .map_elements(sanitize_currency_to_float, return_dtype=pl.Float64)
            .alias(col)
        )
    return df


def check_column_type(series: pl.Series, expected_type: str) -> float:
    """
    Calcula um score (0.0 a 1.0) que indica a proporção de valores
    da coluna que podem ser interpretados como o tipo esperado.

    Tipos aceitos:
    - "numeric" / "currency": usa sanitize_currency_to_float
    - "date": tenta interpretar com formatos comuns (dd/mm/yyyy, etc.)
    - "text": valores que não são numéricos/monetários são contabilizados
      como sucesso; números puros reduzem o score.

    Se a coluna não tiver valores não-nulos, retorna 0.0.
    """
    non_null = series.drop_nulls()
    total = non_null.len()
    if total == 0:
        return 0.0

    if expected_type in ("numeric", "currency"):
        successes = 0
        for val in non_null.to_list():
            if isinstance(val, (int, float)) and not isinstance(val, bool):
                successes += 1
            else:
                s = str(val)
                try:
                    converted = sanitize_currency_to_float(s)
                    if converted is not None:
                        successes += 1
                except ValueError:
                    pass
        return successes / total

    elif expected_type == "date":
        successes = 0
        date_formats: List[str] = [
            "%d/%m/%Y",
            "%d/%m/%y",
            "%Y-%m-%d",
            "%d-%m-%Y",
            "%d.%m.%Y",
            "%Y/%m/%d",
            "%d/%m/%Y %H:%M:%S",
            "%Y-%m-%d %H:%M:%S",
        ]
        for val in non_null.to_list():
            if isinstance(val, (datetime, date)):
                successes += 1
            else:
                s = str(val).strip()
                if _try_parse_date(s, date_formats):
                    successes += 1
        return successes / total

    elif expected_type == "text":
        successes = 0
        for val in non_null.to_list():
            if isinstance(val, (int, float)) and not isinstance(val, bool):
                continue
            s = str(val).strip()
            if not s:
                continue
            try:
                if sanitize_currency_to_float(s) is not None:
                    continue
            except ValueError:
                pass
            successes += 1
        return successes / total

    else:
        raise ValueError(
            f"Tipo esperado desconhecido: '{expected_type}'. "
            "Use 'numeric', 'currency', 'date' ou 'text'."
        )


def _try_parse_date(date_str: str, formats: List[str]) -> bool:
    """Retorna True se date_str puder ser interpretada com algum dos formatos fornecidos."""
    for fmt in formats:
        try:
            datetime.strptime(date_str, fmt)
            return True
        except ValueError:
            continue
    return False


if __name__ == "__main__":
    test_values = [
        "R$ 1.500,50",
        "R$1.500,50",
        "1.500,50",
        "- R$ 1.500,00",
        "(1.500,00)",
        "1500.50",
        1500.50,
        "N/A",
        "R$ -1.500,00",
        "R$-1.500,00",
        None,
        "",
    ]

    for val in test_values:
        try:
            result = sanitize_currency_to_float(val)
            if result is None:
                print(f"{val!r:>15} -> None")
            else:
                print(f"{val!r:>15} -> {result}")
        except ValueError as exc:
            print(f"{val!r:>15} -> ERRO: {exc}")
