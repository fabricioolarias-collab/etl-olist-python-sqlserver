# etl_olist.py — versão quebrada em passos pequenos
# ------------------------------------------------------
# É o MESMO script do Projeto 2, com o MESMO resultado.
# Só muda a escrita: cada ideia fica numa linha só, com um nome
# em português dizendo o que aquela linha guarda.
#
# Duas diferenças de propósito, para ler sem travar:
# 1. Não tem o símbolo ~ (o "não" rabiscado). No lugar dele,
#    usamos "== False", que se lê "é igual a falso?".
# 2. O nome da tabela (orders, items) aparece só UMA vez por
#    linha. Nada de orders dentro de orders na mesma linha.
#
# Para usar: é só apagar o conteúdo do seu etl_olist.py e colar
# este arquivo inteiro no lugar. Ou rodar este arquivo direto:
# python etl_olist_versao_quebrada.py
# O resultado esperado é o mesmo: 99.441 pedidos novos na
# primeira vez, 112.650 itens novos, e "carga concluida com sucesso".
# Na segunda vez: 0 novos e 0 novos — é o filtro funcionando.

import pandas as pd
from sqlalchemy import create_engine

# Passo 1 - Ler os CSVs
# orders = a planilha de pedidos inteira. items = a de itens inteira.
orders = pd.read_csv("olist_orders_dataset.csv")
items = pd.read_csv("olist_order_items_dataset.csv")

print("Pedidos:", len(orders))
print("Itens:", len(items))
print(items["price"].head(10))

# Passo 2 - Limpar os dados
print("Duplicados em Pedidos:", orders.duplicated().sum())
print("Duplicados em Itens:", items.duplicated().sum())

orders = orders.drop_duplicates()
items = items.drop_duplicates()

print(" ")
print("valores vazios em pedidos:")
print(orders.isnull().sum())

# Converte todas as datas para data de verdade.
# Primeiro a data da compra, porque a Data Compra nasce dela.
orders["order_purchase_timestamp"] = pd.to_datetime(orders["order_purchase_timestamp"])

# Depois as outras 4 datas, uma de cada vez.
# "coluna" é só um apelido: a cada volta do loop, ela vale
# uma coluna da lista.
for coluna in ["order_approved_at", "order_delivered_carrier_date", "order_delivered_customer_date", "order_estimated_delivery_date"]:
    orders[coluna] = pd.to_datetime(orders[coluna])

# Data Compra = só a data, sem a hora, da data da compra.
orders["Data Compra"] = orders["order_purchase_timestamp"].dt.date
# Troca o nome com espaço pelo nome com underline, igual ao SQL.
orders = orders.rename(columns={"Data Compra": "Data_Compra"})

print("Pedidos depois da limpeza:", len(orders))
print("Itens depois da limpeza:", len(items))
print(orders[["order_id", "order_purchase_timestamp", "Data_Compra"]].head(5))

items["shipping_limit_date"] = pd.to_datetime(items["shipping_limit_date"])

# Passo 4 - Carregar no SQL Server
# engine = a ponte entre o Python e o banco OLIST.
engine = create_engine("mssql+pyodbc://localhost/OLIST?driver=ODBC+Driver+17+for+SQL+Server&trusted_connection=yes")

# Passo 4a - Pergunta o que já tem no galpão (o banco).
# existentes = a lista dos códigos de pedidos que já estão no SQL.
existentes = pd.read_sql("SELECT order_id FROM Pedidos", engine)
coluna_existentes = existentes["order_id"]

# Passo 4b - Filtra os pedidos novos, em 4 linhas pequenas.
# 1. coluna_pedidos = só a coluna order_id da planilha orders.
coluna_pedidos = orders["order_id"]
# 2. ja_tem_pedido = Verdadeiro para cada pedido que JÁ está no banco.
ja_tem_pedido = coluna_pedidos.isin(coluna_existentes)
# 3. falta_pedido = o contrário: Verdadeiro só para quem NÃO está lá.
#    "== False" se lê "é igual a falso?" — é o "não" escrito por extenso.
falta_pedido = ja_tem_pedido == False
# 4. novos = a planilha orders filtrada, só com as linhas que faltam.
novos = orders[falta_pedido]

print("Pedidos novos pra enviar:", len(novos))
novos.to_sql("Pedidos", engine, if_exists="append", index=False)

# Passo 4c - O mesmo filtro para os itens, com os mesmos 4 passos.
# Item novo só vem com pedido novo: se o pedido já está no banco,
# os itens dele já estão lá também. Por isso usamos a mesma lista.
coluna_itens = items["order_id"]
ja_tem_item = coluna_itens.isin(coluna_existentes)
falta_item = ja_tem_item == False
itens_novos = items[falta_item]

print("Itens novos pra enviar:", len(itens_novos))
itens_novos.to_sql("Itens", engine, if_exists="append", index=False)

print("carga concluida com sucesso")
