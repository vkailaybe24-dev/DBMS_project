use inventory_db;
DELIMITER //
CREATE TRIGGER After_Inventory_Update
AFTER UPDATE ON INVENTORY
FOR EACH ROW
BEGIN
    DECLARE v_ReorderLevel INT;
    DECLARE v_SupplierID INT;
    
    -- Check if the stock just dropped below the reorder threshold
    SELECT ReorderLevel, SupplierID INTO v_ReorderLevel, v_SupplierID
    FROM PRODUCT WHERE ProductID = NEW.ProductID;
    
    IF NEW.Quantity <= v_ReorderLevel AND OLD.Quantity > v_ReorderLevel THEN
        -- Automatically generate a Purchase Order
        INSERT INTO PURCHASE_ORDER (SupplierID, ProductID, OrderQty, Status)
        VALUES (v_SupplierID, NEW.ProductID, 50, 'Pending');
    END IF;
END //

DELIMITER ;