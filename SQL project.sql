SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

DROP DATABASE IF EXISTS ims_db;
CREATE DATABASE ims_db CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
USE ims_db;

SET FOREIGN_KEY_CHECKS = 1;

CREATE TABLE roles (
  role_id       TINYINT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  role_name     VARCHAR(50) NOT NULL UNIQUE
) ENGINE=InnoDB;

CREATE TABLE users (
  user_id       INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  full_name     VARCHAR(120) NOT NULL,
  email         VARCHAR(120) NOT NULL UNIQUE,
  role_id       TINYINT UNSIGNED NOT NULL,
  is_active     TINYINT(1) NOT NULL DEFAULT 1,
  created_at    TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (role_id) REFERENCES roles(role_id)
) ENGINE=InnoDB;

CREATE TABLE suppliers (
  supplier_id   INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  supplier_name VARCHAR(120) NOT NULL,
  email         VARCHAR(120),
  phone         VARCHAR(30),
  address_line1 VARCHAR(120),
  city          VARCHAR(60),
  state         VARCHAR(60),
  country       VARCHAR(60),
  postal_code   VARCHAR(20),
  is_active     TINYINT(1) NOT NULL DEFAULT 1,
  UNIQUE(supplier_name)
) ENGINE=InnoDB;

CREATE TABLE customers (
  customer_id   INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  customer_name VARCHAR(120) NOT NULL,
  email         VARCHAR(120),
  phone         VARCHAR(30),
  address_line1 VARCHAR(120),
  city          VARCHAR(60),
  state         VARCHAR(60),
  country       VARCHAR(60),
  postal_code   VARCHAR(20),
  is_active     TINYINT(1) NOT NULL DEFAULT 1,
  UNIQUE(customer_name)
) ENGINE=InnoDB;

CREATE TABLE categories (
  category_id   INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  category_name VARCHAR(100) NOT NULL UNIQUE
) ENGINE=InnoDB;

CREATE TABLE units (
  unit_code     VARCHAR(10) PRIMARY KEY,      -- e.g., 'EA','BOX','KG'
  unit_name     VARCHAR(50) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE warehouses (
  warehouse_id  INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  warehouse_code VARCHAR(20) NOT NULL UNIQUE,
  warehouse_name VARCHAR(120) NOT NULL,
  address_line1  VARCHAR(120),
  city           VARCHAR(60),
  state          VARCHAR(60),
  country        VARCHAR(60)
) ENGINE=InnoDB;

CREATE TABLE products (
  product_id     INT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  sku            VARCHAR(50) NOT NULL UNIQUE,
  product_name   VARCHAR(200) NOT NULL,
  category_id    INT UNSIGNED,
  unit_code      VARCHAR(10) NOT NULL,
  reorder_point  DECIMAL(12,2) NOT NULL DEFAULT 0,
  safety_stock   DECIMAL(12,2) NOT NULL DEFAULT 0,
  standard_cost  DECIMAL(12,2) NOT NULL DEFAULT 0,   -- moving average baseline
  list_price     DECIMAL(12,2) NOT NULL DEFAULT 0,
  is_active      TINYINT(1) NOT NULL DEFAULT 1,
  created_at     TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (category_id) REFERENCES categories(category_id),
  FOREIGN KEY (unit_code)   REFERENCES units(unit_code)
) ENGINE=InnoDB;

/* ---------- 2) STOCK & TRANSACTION CORE ---------- */
CREATE TABLE stock_levels (
  stock_id      BIGINT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  product_id    INT UNSIGNED NOT NULL,
  warehouse_id  INT UNSIGNED NOT NULL,
  on_hand       DECIMAL(14,2) NOT NULL DEFAULT 0,   -- physically available
  allocated     DECIMAL(14,2) NOT NULL DEFAULT 0,   -- reserved for SOs
  avg_cost      DECIMAL(12,4) NOT NULL DEFAULT 0,   -- moving average cost
  UNIQUE(product_id, warehouse_id),
  FOREIGN KEY (product_id)   REFERENCES products(product_id),
  FOREIGN KEY (warehouse_id) REFERENCES warehouses(warehouse_id)
) ENGINE=InnoDB;

-- Generic immutable movement ledger; procedures will populate this.
CREATE TABLE inventory_movements (
  movement_id    BIGINT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  product_id     INT UNSIGNED NOT NULL,
  warehouse_id   INT UNSIGNED NOT NULL,
  movement_type  ENUM('PURCHASE_RECEIPT','SALES_SHIPMENT','TRANSFER_IN','TRANSFER_OUT','ADJUSTMENT_IN','ADJUSTMENT_OUT') NOT NULL,
  ref_table      ENUM('PO','SO','ADJUSTMENT','TRANSFER') NULL,
  ref_id         BIGINT UNSIGNED NULL,    -- points to PO/SO/etc header when applicable
  qty            DECIMAL(14,2) NOT NULL CHECK (qty > 0),
  unit_cost      DECIMAL(12,4) NOT NULL DEFAULT 0,  -- cost per unit for valuation (receipts/adjustments_in)
  note           VARCHAR(255),
  acted_by       INT UNSIGNED,
  acted_at       TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (product_id)   REFERENCES products(product_id),
  FOREIGN KEY (warehouse_id) REFERENCES warehouses(warehouse_id),
  FOREIGN KEY (acted_by)     REFERENCES users(user_id),
  INDEX (product_id, warehouse_id, acted_at)
) ENGINE=InnoDB;

CREATE TABLE purchase_orders (
  po_id          BIGINT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  supplier_id    INT UNSIGNED NOT NULL,
  warehouse_id   INT UNSIGNED NOT NULL, -- target receiving warehouse
  status         ENUM('DRAFT','PLACED','PARTIALLY_RECEIVED','RECEIVED','CANCELLED') NOT NULL DEFAULT 'DRAFT',
  created_by     INT UNSIGNED NOT NULL,
  created_at     TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at     TIMESTAMP NULL DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (supplier_id)  REFERENCES suppliers(supplier_id),
  FOREIGN KEY (warehouse_id) REFERENCES warehouses(warehouse_id),
  FOREIGN KEY (created_by)   REFERENCES users(user_id)
) ENGINE=InnoDB;

CREATE TABLE purchase_order_items (
  po_item_id     BIGINT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  po_id          BIGINT UNSIGNED NOT NULL,
  product_id     INT UNSIGNED NOT NULL,
  ordered_qty    DECIMAL(14,2) NOT NULL CHECK (ordered_qty > 0),
  received_qty   DECIMAL(14,2) NOT NULL DEFAULT 0,
  unit_cost      DECIMAL(12,4) NOT NULL CHECK (unit_cost >= 0),
  FOREIGN KEY (po_id)      REFERENCES purchase_orders(po_id) ON DELETE CASCADE,
  FOREIGN KEY (product_id) REFERENCES products(product_id),
  UNIQUE(po_id, product_id)
) ENGINE=InnoDB;

-- Sales Orders (header + lines)
CREATE TABLE sales_orders (
  so_id          BIGINT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  customer_id    INT UNSIGNED NOT NULL,
  warehouse_id   INT UNSIGNED NOT NULL, -- source shipping warehouse
  status         ENUM('DRAFT','CONFIRMED','PARTIALLY_SHIPPED','SHIPPED','CANCELLED') NOT NULL DEFAULT 'DRAFT',
  created_by     INT UNSIGNED NOT NULL,
  created_at     TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at     TIMESTAMP NULL DEFAULT NULL ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (customer_id)  REFERENCES customers(customer_id),
  FOREIGN KEY (warehouse_id) REFERENCES warehouses(warehouse_id),
  FOREIGN KEY (created_by)   REFERENCES users(user_id)
) ENGINE=InnoDB;

CREATE TABLE sales_order_items (
  so_item_id     BIGINT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  so_id          BIGINT UNSIGNED NOT NULL,
  product_id     INT UNSIGNED NOT NULL,
  ordered_qty    DECIMAL(14,2) NOT NULL CHECK (ordered_qty > 0),
  shipped_qty    DECIMAL(14,2) NOT NULL DEFAULT 0,
  unit_price     DECIMAL(12,2) NOT NULL CHECK (unit_price >= 0),
  FOREIGN KEY (so_id)      REFERENCES sales_orders(so_id) ON DELETE CASCADE,
  FOREIGN KEY (product_id) REFERENCES products(product_id),
  UNIQUE(so_id, product_id)
) ENGINE=InnoDB;


CREATE TABLE adjustments (
  adjustment_id  BIGINT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  warehouse_id   INT UNSIGNED NOT NULL,
  reason         VARCHAR(120) NOT NULL, -- e.g., "Cycle Count", "Damage"
  created_by     INT UNSIGNED NOT NULL,
  created_at     TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (warehouse_id) REFERENCES warehouses(warehouse_id),
  FOREIGN KEY (created_by)   REFERENCES users(user_id)
) ENGINE=InnoDB;

CREATE TABLE adjustment_items (
  adj_item_id    BIGINT UNSIGNED PRIMARY KEY AUTO_INCREMENT,
  adjustment_id  BIGINT UNSIGNED NOT NULL,
  product_id     INT UNSIGNED NOT NULL,
  qty_change     DECIMAL(14,2) NOT NULL, -- +ve for gain, -ve for loss
  adj_unit_cost  DECIMAL(12,4) NOT NULL DEFAULT 0, -- required for positive adjustments
  FOREIGN KEY (adjustment_id) REFERENCES adjustments(adjustment_id) ON DELETE CASCADE,
  FOREIGN KEY (product_id)    REFERENCES products(product_id)
) ENGINE=InnoDB;

INSERT IGNORE INTO units (unit_code, unit_name) VALUES
('EA','Each'),
('KG','Kilogram'),
('BOX','Box');
INSERT IGNORE INTO categories (category_name) VALUES
('Electronics'),
('Grocery'),
('Health & Hygiene');

INSERT INTO products
(sku, product_name, category_id, unit_code, reorder_point, safety_stock, standard_cost, list_price, is_active)
VALUES
('SKU-101', 'iPhone 15 Pro',
 (SELECT category_id FROM categories WHERE category_name='Electronics'),
 'EA', 10, 20, 950.00, 1299.00, 1);
 
 INSERT INTO products
(sku, product_name, category_id, unit_code, reorder_point, safety_stock, standard_cost, list_price, is_active)
VALUES
('SKU-201', 'Basmati Rice 5kg',
 (SELECT category_id FROM categories WHERE category_name='Grocery'),
 'KG', 30, 50, 3.20, 4.50, 1);
 
 INSERT INTO products
(sku, product_name, category_id, unit_code, reorder_point, safety_stock, standard_cost, list_price, is_active)
VALUES
('SKU-401', 'Dettol 500ml',
 (SELECT category_id FROM categories WHERE category_name='Health & Hygiene'),
 'EA', 15, 30, 3.20, 6.50, 1);