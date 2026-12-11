USE OLIST;
GO

CREATE VIEW vw_Pedidos AS
SELECT
    order_id,
    customer_id,
    order_status,
    order_purchase_timestamp,
    Data_Compra,
    order_approved_at,
    order_delivered_carrier_date,
    order_delivered_customer_date,
    order_estimated_delivery_date
FROM Pedidos;
GO

CREATE VIEW vw_Itens AS
SELECT
    order_id,
    order_item_id,
    product_id,
    seller_id,
    shipping_limit_date,
    price,
    freight_value
FROM Itens;
GO
