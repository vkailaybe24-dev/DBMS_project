-- 1. WIPE AND REBUILD
DROP DATABASE IF EXISTS inventory_db;
CREATE DATABASE inventory_db;
USE inventory_db;

-- 2. CREATE TABLES (Normalized to 3NF)
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    role ENUM('Admin', 'Inventory Manager', 'Sales') NOT NULL
);

CREATE TABLE CATEGORY (
    CategoryID INT AUTO_INCREMENT PRIMARY KEY,
    CategoryName VARCHAR(100) NOT NULL
);

CREATE TABLE SUPPLIER (
    SupplierID INT AUTO_INCREMENT PRIMARY KEY,
    SupplierName VARCHAR(100) NOT NULL,
    ContactInfo VARCHAR(150),
    Rating INT DEFAULT 5
);

CREATE TABLE PRODUCT (
    ProductID INT AUTO_INCREMENT PRIMARY KEY,
    Name VARCHAR(150) NOT NULL,
    CategoryID INT,
    SupplierID INT,
    UnitPrice DECIMAL(10,2) NOT NULL,
    ReorderLevel INT NOT NULL,
    FOREIGN KEY (CategoryID) REFERENCES CATEGORY(CategoryID),
    FOREIGN KEY (SupplierID) REFERENCES SUPPLIER(SupplierID)
);

CREATE TABLE BRANCH (
    BranchID INT AUTO_INCREMENT PRIMARY KEY,
    BranchName VARCHAR(100) NOT NULL,
    Location VARCHAR(150)
);

CREATE TABLE INVENTORY (
    BranchID INT,
    ProductID INT,
    Quantity INT NOT NULL,
    ExpiryDate DATE, 
    PRIMARY KEY (BranchID, ProductID),
    FOREIGN KEY (BranchID) REFERENCES BRANCH(BranchID),
    FOREIGN KEY (ProductID) REFERENCES PRODUCT(ProductID)
);

CREATE TABLE SALE (
    SaleID INT AUTO_INCREMENT PRIMARY KEY,
    BranchID INT,
    SaleDate DATETIME DEFAULT CURRENT_TIMESTAMP,
    TotalAmount DECIMAL(10,2) DEFAULT 0.00,
    FOREIGN KEY (BranchID) REFERENCES BRANCH(BranchID)
);

CREATE TABLE SALE_ITEM (
    SaleID INT,
    ProductID INT,
    Quantity INT NOT NULL,
    UnitPrice DECIMAL(10,2) NOT NULL,
    PRIMARY KEY (SaleID, ProductID),
    FOREIGN KEY (SaleID) REFERENCES SALE(SaleID),
    FOREIGN KEY (ProductID) REFERENCES PRODUCT(ProductID)
);

CREATE TABLE PURCHASE_ORDER (
    OrderID INT AUTO_INCREMENT PRIMARY KEY,
    SupplierID INT,
    ProductID INT,
    OrderDate DATETIME DEFAULT CURRENT_TIMESTAMP,
    OrderQty INT DEFAULT 50,
    Status ENUM('Pending', 'Completed') DEFAULT 'Pending',
    FOREIGN KEY (SupplierID) REFERENCES SUPPLIER(SupplierID),
    FOREIGN KEY (ProductID) REFERENCES PRODUCT(ProductID)
);

-- We need a table to hold the results of our Expiry Cursor
CREATE TABLE EXPIRY_ALERTS (
    AlertID INT AUTO_INCREMENT PRIMARY KEY,
    BranchID INT,
    ProductID INT,
    AlertDate DATETIME DEFAULT CURRENT_TIMESTAMP,
    Message VARCHAR(255)
);

-- 3. INSERT BASE DATA FOR TESTING
INSERT INTO users (username, password, role) VALUES ('admin_user', 'admin123', 'Admin'), ('sales_rep', 'sales123', 'Sales');
INSERT INTO CATEGORY (CategoryName) VALUES ('Dairy'), ('Electronics');
INSERT INTO SUPPLIER (SupplierName, ContactInfo) VALUES ('FreshFarms', 'fresh@farms.com'), ('TechCorp', 'sales@techcorp.com');
INSERT INTO PRODUCT (Name, CategoryID, SupplierID, UnitPrice, ReorderLevel) VALUES ('Milk 1L', 1, 1, 60.00, 20), ('Wireless Mouse', 2, 2, 500.00, 10);
INSERT INTO BRANCH (BranchName, Location) VALUES ('Campus Store', 'North Block'), ('City Center', 'Main Market');
-- Insert Milk (expiring soon) and Mouse (no expiry)
INSERT INTO INVENTORY (BranchID, ProductID, Quantity, ExpiryDate) VALUES (1, 1, 25, DATE_ADD(CURDATE(), INTERVAL 10 DAY));
INSERT INTO INVENTORY (BranchID, ProductID, Quantity, ExpiryDate) VALUES (1, 2, 15, NULL);
