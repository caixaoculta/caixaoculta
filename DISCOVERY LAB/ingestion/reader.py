from pathlib import Path

import io
import polars as pl

class SpreadsheetReadError(Exception):
    """Levantada quando um arquivo de planilha não pode ser lido
    por nenhuma engine disponível, ou está vazio."""
    pass


def read_spreadsheet(file_path: Path) -> pl.DataFrame:
    """
    Lê arquivos .csv, .xls ou .xlsx com tolerância a falhas.

    Para CSV: tenta UTF-8, depois Latin-1.
    Para Excel: tenta engine "calamine" (rápida) e depois "openpyxl" (fallback).
    Levanta SpreadsheetReadError se o arquivo não puder ser lido ou estiver vazio.
    """
    suffix = file_path.suffix.lower()
    if suffix == ".csv":
        df = _read_csv(file_path)
    elif suffix in (".xls", ".xlsx"):
        df = _read_excel(file_path)
    else:
        # Não esperado, mas por segurança
        raise SpreadsheetReadError(f"Extensão não suportada: {suffix}")

    if df.is_empty():
        raise SpreadsheetReadError(f"Planilha vazia (0 linhas): {file_path}")

    return df


def _read_csv(file_path: Path) -> pl.DataFrame:
    try:
        return pl.read_csv(file_path, encoding="utf8")
    except Exception as first_error:
        pass

    try:
        raw_bytes = file_path.read_bytes()
        decoded_text = raw_bytes.decode("latin-1")
        reencoded = decoded_text.encode("utf-8")
        return pl.read_csv(io.BytesIO(reencoded))
    except Exception as second_error:
        raise SpreadsheetReadError(
            f"Não foi possível ler o arquivo CSV '{file_path}' com "
            f"UTF-8 ou Latin-1. Erro UTF-8: {first_error}. "
            f"Erro Latin-1: {second_error}"
        )


def _read_excel(file_path: Path) -> pl.DataFrame:
    engines = ["calamine", "openpyxl"]
    last_error = None

    for engine in engines:
        try:
            return pl.read_excel(file_path, engine=engine)
        except Exception as e:
            last_error = e

    raise SpreadsheetReadError(
        f"Não foi possível ler o arquivo Excel '{file_path}' "
        f"com as engines 'calamine' e 'openpyxl'. Último erro: {last_error}"
    )
