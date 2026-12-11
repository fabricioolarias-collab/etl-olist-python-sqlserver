# Automação em Python + SQL Server — ETL da Olist

Automatizei a carga dos dados da Olist com Python e SQL Server, com validação de valores antes de atualizar o dashboard.

## Resultado conferido

- **Pedidos carregados:** 99.441
- **Itens carregados:** 112.650
- **Faturamento conferido no SQL:** R$ 13.581.643,70 (R$ 13,59 milhões)
- **Banco:** OLIST (SQL Server)
- **Tabelas:** Pedidos, Itens
- **Views de leitura:** vw_Pedidos, vw_Itens
- **Dashboard:** Power BI ligado às views, não aos CSVs

## O que o ETL faz

1. **Ler** os CSVs da Olist com pandas e conferir os números (99.441 pedidos, 112.650 itens, preço com centavos, ex.: 19.90 — não 1990).
2. **Limpar** em Python: tirar duplicados (0 em Pedidos e em Itens), ver valores vazios e converter as datas para data de verdade. A coluna `Data_Compra` é criada a partir de `order_purchase_timestamp`, só com a data.
3. **Criar** as tabelas no SQL Server (ver `sql/create_tables.sql`), com chave primária em `order_id` (Pedidos) e em `order_id` + `order_item_id` (Itens).
4. **Carregar** só o que é novo (carga incremental): antes de enviar, o script lê os `order_id` que já estão no banco e manda só os novos. Rodar de novo dá 0 novos, não duplica nada.
5. **Proteger** com views `vw_Pedidos` e `vw_Itens` (ver `sql/create_views.sql`): o Power BI lê pelas views, não direto nas tabelas.

## Valores vazios — por que não apaguei

Os vazios são normais e ficam no banco:

- `order_approved_at`: 160
- `order_delivered_carrier_date`: 1.783
- `order_delivered_customer_date`: 2.965

São pedidos cancelados antes da aprovação ou que nunca foram entregues. O pedido existe, só não completou aquela etapa. Apagar essas linhas faria o total cair de 99.441 e quebraria a conferência com o dashboard.

## Como rodar

### Pré-requisitos

- Python 3 com pandas, SQLAlchemy e pyodbc:
  ```
  pip install pandas sqlalchemy pyodbc
  ```
- SQL Server instalado, com o banco `OLIST` criado
- ODBC Driver 17 for SQL Server
- Os 9 CSVs da Olist na mesma pasta do script (não estão neste repositório)

### Fonte dos dados

Olist — Brazilian E-Commerce (Kaggle): https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

Baixe os CSVs de lá e coloque na mesma pasta do `etl_olist.py`.

### Passos

1. No SQL Server, rode `sql/create_tables.sql` e depois `sql/create_views.sql`.
2. Rode o ETL:
   ```
   python etl_olist.py
   ```
3. Confira no SQL:
   ```sql
   USE OLIST;
   SELECT COUNT(*) AS Total_Pedidos FROM Pedidos;
   SELECT COUNT(*) AS Total_Itens FROM Itens;
   SELECT SUM(price) AS Faturamento_Total FROM Itens;
   ```
   Esperado: 99.441 / 112.650 / 13581643.70

## Arquivos

- `etl_olist.py` — script completo do ETL
- `etl_olist_versao_quebrada.py` — mesma lógica, escrita em passos pequenos, com nomes em português e sem o símbolo `~`, para ler e aprender
- `sql/create_tables.sql` — tabelas Pedidos e Itens
- `sql/create_views.sql` — views vw_Pedidos e vw_Itens
- `requirements.txt` — bibliotecas Python

## Ferramentas

Python (automação de processos de dados), pandas, SQLAlchemy, pyodbc, SQL Server, Power BI.
