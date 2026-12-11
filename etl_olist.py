import pandas as pd
from sqlalchemy import create_engine

# Passo 1 - Ler os CSVs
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

# Converte todas as datas para data de verdade
orders["order_purchase_timestamp"] = pd.to_datetime(orders["order_purchase_timestamp"])

for coluna in ["order_approved_at", "order_delivered_carrier_date", "order_delivered_customer_date", "order_estimated_delivery_date"]:
    orders[coluna] = pd.to_datetime(orders[coluna])

orders["Data Compra"] = orders["order_purchase_timestamp"].dt.date
orders = orders.rename(columns={"Data Compra": "Data_Compra"})

print("Pedidos depois da limpeza:", len(orders))
print("Itens depois da limpeza:", len(items))
print(orders[["order_id", "order_purchase_timestamp", "Data_Compra"]].head(5))

items["shipping_limit_date"] = pd.to_datetime(items["shipping_limit_date"])

# Passo 4 - Carregar no SQL Server
engine = create_engine("mssql+pyodbc://localhost/OLIST?driver=ODBC+Driver+17+for+SQL+Server&trusted_connection=yes")

existentes = pd.read_sql("SELECT order_id FROM Pedidos", engine)

novos = orders[~orders["order_id"].isin(existentes["order_id"])]
print("Pedidos novos pra enviar:", len(novos))
novos.to_sql("Pedidos", engine, if_exists="append", index=False)

itens_novos = items[~items["order_id"].isin(existentes["order_id"])]
print("Itens novos pra enviar:", len(itens_novos))
itens_novos.to_sql("Itens", engine, if_exists="append", index=False)

print("carga concluida com sucesso")