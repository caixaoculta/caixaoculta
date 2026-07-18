from pathlib import Path

from ingestion.reader import read_spreadsheet

# Gera um CSV de teste com acentuação, salvo propositalmente em latin-1
conteudo = "produto,categoria\nAção Promoção,Descrição Ínçomum\n"
caminho_teste = Path("teste_latin1.csv")
caminho_teste.write_bytes(conteudo.encode("latin-1"))

df = read_spreadsheet(caminho_teste)
print(df)

caminho_teste.unlink()  # limpa o arquivo de teste
