use inventory_db;
DELIMITER //
CREATE PROCEDURE ProcessSale(
    IN p_BranchID INT,
    IN p_ProductID INT,
    IN p_Quantity INT,
    IN p_UnitPrice DECIMAL(10,2)
)
BEGIN
    DECLARE v_SaleID INT;
    DECLARE v_TotalAmount DECIMAL(10,2);
    
    -- Rollback everything if an error occurs (e.g., constraint violation)
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    START TRANSACTION;

    SET v_TotalAmount = p_Quantity * p_UnitPrice;

    INSERT INTO SALE (BranchID, TotalAmount) VALUES (p_BranchID, v_TotalAmount);
    SET v_SaleID = LAST_INSERT_ID();

    INSERT INTO SALE_ITEM (SaleID, ProductID, Quantity, UnitPrice) 
    VALUES (v_SaleID, p_ProductID, p_Quantity, p_UnitPrice);

    UPDATE INVENTORY 
    SET Quantity = Quantity - p_Quantity
    WHERE BranchID = p_BranchID AND ProductID = p_ProductID;

    COMMIT;
END //

DELIMITER ;