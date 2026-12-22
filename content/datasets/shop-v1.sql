DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
  id INT PRIMARY KEY,
  name VARCHAR(100) NOT NULL,
  city VARCHAR(64) NOT NULL,
  signup_date DATE NOT NULL
);

CREATE TABLE products (
  id INT PRIMARY KEY,
  sku VARCHAR(32) NOT NULL UNIQUE,
  name VARCHAR(120) NOT NULL,
  category VARCHAR(64) NOT NULL,
  unit_price DECIMAL(10, 2) NOT NULL
);

CREATE TABLE orders (
  id INT PRIMARY KEY,
  customer_id INT NOT NULL,
  order_date DATE NOT NULL,
  status VARCHAR(24) NOT NULL,
  FOREIGN KEY (customer_id) REFERENCES customers(id)
);

CREATE TABLE order_items (
  id INT PRIMARY KEY,
  order_id INT NOT NULL,
  product_id INT NOT NULL,
  quantity INT NOT NULL,
  unit_price DECIMAL(10, 2) NOT NULL,
  FOREIGN KEY (order_id) REFERENCES orders(id),
  FOREIGN KEY (product_id) REFERENCES products(id)
);

INSERT INTO customers (id, name, city, signup_date) VALUES
  (1, 'Kavya Menon', 'Kochi', '2025-01-12'),
  (2, 'Arjun Patel', 'Ahmedabad', '2025-03-04'),
  (3, 'Priya Das', 'Kolkata', '2025-06-19');

INSERT INTO products (id, sku, name, category, unit_price) VALUES
  (10, 'BK-001', 'SQL Pocket Guide', 'Books', 19.99),
  (11, 'KB-010', 'Mechanical Keyboard', 'Hardware', 89.50),
  (12, 'MS-020', 'Wireless Mouse', 'Hardware', 29.00);

INSERT INTO orders (id, customer_id, order_date, status) VALUES
  (1001, 1, '2026-11-01', 'completed'),
  (1002, 2, '2026-11-05', 'completed'),
  (1003, 1, '2026-12-02', 'pending');

INSERT INTO order_items (id, order_id, product_id, quantity, unit_price) VALUES
  (1, 1001, 10, 2, 19.99),
  (2, 1001, 12, 1, 29.00),
  (3, 1002, 11, 1, 89.50),
  (4, 1003, 10, 1, 19.99);
