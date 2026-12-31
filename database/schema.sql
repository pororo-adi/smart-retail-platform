CREATE DATABASE IF NOT EXISTS smart_retail;
USE smart_retail;

CREATE TABLE stores (
    store_id VARCHAR(10) PRIMARY KEY,
    region   VARCHAR(30) NOT NULL
);

CREATE TABLE store_products (
    store_id   VARCHAR(10) NOT NULL,
    product_id VARCHAR(10) NOT NULL,
    category   VARCHAR(50) NOT NULL,
    PRIMARY KEY (store_id, product_id),
    FOREIGN KEY (store_id) REFERENCES stores(store_id)
);

CREATE TABLE daily_sales (
    sale_date          DATE NOT NULL,
    store_id           VARCHAR(10) NOT NULL,
    product_id         VARCHAR(10) NOT NULL,
    inventory_level    INT NOT NULL CHECK (inventory_level >= 0),
    units_sold         INT NOT NULL CHECK (units_sold >= 0),
    units_ordered      INT NOT NULL CHECK (units_ordered >= 0),
    price              DECIMAL(10,2) NOT NULL CHECK (price >= 0),
    discount           DECIMAL(5,2) NOT NULL,
    weather_condition  VARCHAR(30),
    promotion          TINYINT,
    competitor_pricing DECIMAL(10,2),
    seasonality        VARCHAR(20),
    epidemic           TINYINT,
    demand             INT,
    PRIMARY KEY (sale_date, store_id, product_id),
        FOREIGN KEY (store_id, product_id)
        REFERENCES store_products(store_id, product_id)
);

USE smart_retail;

CREATE TABLE users (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    email         VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(100) NOT NULL,
    role          ENUM('admin','user') NOT NULL DEFAULT 'user',
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);