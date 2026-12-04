# **Data Dictionary for E-Commerce Performance Decoder**

## Document Overview

> This document describes the database schema, including tables, columns, primary keys, foreign keys, and relationships between data for the E-Commerce Performance Decoder Project.

## ER Diagram

> [`ER Diagram`](https://shadiyapp.github.io/Decoding-E-Commerce-Performance/)


## Table Relationships

1. One to One Relationship
    - Customers (1) → (M) Orders
    - Product_Category_Translation (1) → (M) Products
    - Products (1) → (M) Order_Items
    - Sellers (1) → (M) Order_Items

2. One to Many Relatioship
    - Orders (1) → (M) Order_Items
    - Orders (1) → (M) Order_Payments
    - Orders (1) → (M) Order_Reviews
    - Geolocation (1) → (M) Customers
    - Geolocation (1) → (M) Sellers

3. Many to One Relationship
    - Products & Sellers & Orders → Order_Item


## Table summary

| Table | Purpose | Columns | Primary key shown |
|---|---|---|---|
| `CUSTOMERS` | Customer records associated with orders. | 5 | `customer_id` |
| `ORDERS` | Order headers and purchase/delivery timestamps. | 6 | `order_id` |
| `ORDER_ITEMS` | Individual items within an order, including product, seller, and item charges. | 7 | `order_item_id` |
| `ORDER_PAYMENTS` | Payment entries associated with orders. | 5 | `payment_sequential` |
| `ORDER_REVIEWS` | Customer reviews associated with orders. | 5 | `review_id` |
| `PRODUCTS` | Product identifiers, category assignments, and selected physical attributes. | 5 | `product_id` |
| `SELLERS` | Seller identifiers and location attributes. | 4 | `seller_id` |
| `GEOLOCATION` | Geographic coordinates and locality information associated with postal-code prefixes. | 5 | `geolocation_zip_code_prefix` |
| `PRODUCT_CATEGORY_TRANSLATION` | Mapping of product category names to English names. | 2 | `product_category_name` |
---



## Table: Customers

> This table holds all the customer related information such as their Id, State, City and Zip Code Prefix

| Column Name | Data Type | Key | Description |
|---|---|---|---|
| `customer_id` | `string` | PK | Unique customer identifier and primary key of this table |
| `customer_unique_id` | `string` | | Customer first name |
| `customer_zip_code_prefix` | `string` | FK | Customer Zip Code Prefix |
| `customer_city` | `string` | | Customer Residing City |
| `customer_state` | `string` | | Customer Residing State |


---

## Table: Orders

>This table holds the customers's order related information such as the Order Id, Customer Id, Order Status, Order Purchase Timestamp, Order Delivered Customer Date, Order Estmated Delivery date.

>Note - This table shares a relationship with the customers table

| Column Name | Data Type | Key | Description |
|---|---|---|---|
| `order_id` | `string` | PK | Unique order identifier and primary key of this table |
| `customer_id` | `string` | FK | Customer identifier and foreign key of this table that relates to customer table |
| `order_status` | `string` | | Current status of the order customer placed |
| `order_purchase_timestamp` | `datetime` | | The date and time when the order was placed |
| `order_delivered_customer_date` | `datetime` | | The Actual order delivery date |
| `order_estimated_delivery_date` | `datetime` | | The expected order delivery date |


---

## Order_Items

>This table has information related to individual items within an order, including product, seller, and item charges.

>Note - This table shares a relationship with the order, order_item, product and seller table.

| Column | Data type | Key | Description |
|---|---|---|---|
| `order_id` | `string` | FK | Order identifier and forign key of this table that relates to order table |
| `order_item_id` | `int` | PK | Unique Ordered item identifier and primary key of this table |
| `product_id` | `string` | FK | Purchased product identifier and this is a forign key relating to products table |
| `seller_id` | `string` | FK | Seller Id of the item and this is a foreigh key relating to seller table |
| `shipping_limit_date` | `datetime` | | Shipping deadline for the ordered item |
| `price` | `float` | | Ordered item price |
| `freight_value` | `float` | | Freight/shipping charge for the item |


---

### ORDER_PAYMENTS

>This table holds information about payment entries associated with the orders.

>Note - This table shares a relationship with the order table.

| Column | Data type | Key | Description |
|---|---|---|---|
| `order_id` | `string` | FK | Order identifier and forign key of this table that relates to order table |
| `payment_sequential` | `int` | PK | Unique Payment sequence identifier and primary key of this table |
| `payment_type` | `string` | | Payment method/type used for payment |
| `payment_installments` | `int` | | Number of payment installments. |
| `payment_value` | `float` | | Payment amount |


---

## ORDER_REVIEWS

>This table holds information about customer reviews associated with orders.

| Column | Data type | Key | Description |
|---|---|---|---|
| `review_id` | `string` | PK | Unique review identifier and primary key of this table |
| `order_id` | `string` | FK | Reviewed order identifier and foreign key of this table relating to order table |
| `review_score` | `int` | | Numeric review score from 1 to 5 |
| `review_comment_message` | `string` | — | Written review/comment text. |
| `review_creation_date` | `datetime` | — | Date and time the review was created. |


---

## Table: Products

>This table holds the product specific information such as the Product Id, Product Catergory Name, Product Weight in grams, Product Length in cm, Product Photos Quantity.

>Note - This table shares a relationship with the Product Catergory Translation table

| Column Name | Data Type | Key | Description |
|---|---|---|---|
| `product_id` | `string` | PK | Unique product identifier |
| `product_category_name` | `string` | FK | Defines product category |
| `product_weight_g` | `int` | | Weight of the product |
| `product_length_cm` | `int` | | Length of the product |
| `product_photos_qty` | `int` | | No of product photos available |


---

## Table: Sellers

>This table holds the seller information such as the Seller Id, Seller Zip Code Prefix, Seller City, Seller State.

>Note - This table shares a relationship with the Geolocation table with seller zip code mapping to Geolocation zip code prefix.

| Column Name | Data Type | Key | Description |
|---|---|---|---|
| `seller_id` | `string` | PK | Unique seller identifier |
| `seller_zip_code_prefix` | `string` | FK | Seller's zip code prefix |
| `seller_city` | `string` | | Seller residing city |
| `seller_state` | `string` | | Seller residing state |


---

## Table: Geolocation

>This table has geographic coordinates and locality information associated with zip code prefixes.

| Column | Data type | Key | Description |
|---|---|---|---|
| `geolocation_zip_code_prefix` | `string` | PK | zip code prefix and primary key of this table |
| `geolocation_lat` | `float` | | Latitude of the postal location |
| `geolocation_lng` | `float` | | Longitude of the postal location |
| `geolocation_city` | `string` | | City associated with the geographic record. |
| `geolocation_state` | `string` | | State associated with the geographic record. |


---

## Table: Product_Category_Transaction

>This table has translation mapping of product category names to English names.

| Column | Data type | Key | Description |
|---|---|---|---|
| `product_category_name` | `string` | PK | Product category name used by PRODUCTS. |
| `product_category_name_english` | `string` | | English translation of the product category name. |


---

## Primary Keys

| Table | Primary Key |
|---|---|
| Customers | customer_id |
| Orders | order_id |
| Order_Items | order_item_id |
| Order_Payments | payment_sequential |
| Order_Reviews | review_id |
| Products | product_id |
| Sellers | seller_id |
| Product_Category_Translation | product_category_name |
| Geolocation | geolocation_zip_code_prefix |


---

## Foreign Keys

| Table | Foreign Key | References |
|---|---|---|
| Orders | customer_id | Customers.customer_id |
| Order_Items | order_id | Orders.order_id |
| Order_Items | product_id | Products.product_id |
| Order_Items | seller_id | Sellers.seller_id |
| Order_Payments | order_id | Orders.order_id |
| Order_Reviews | order_id | Orders.order_id |
| Products | product_category_name | Product_Category_Translation.product_category_name |
| Customers | customer_zip_code_prefix | Geolocation.geolocation_zip_code_prefix |
| Sellers | seller_zip_code_prefix | Geolocation.geolocation_zip_code_prefix |
---