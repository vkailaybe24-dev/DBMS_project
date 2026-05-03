use inventory_db;
DELIMITER //

CREATE FUNCTION CalcSupplierRating(p_SupplierID INT) 
RETURNS VARCHAR(50)
DETERMINISTIC
BEGIN
    DECLARE v_TotalOrders INT;
    DECLARE v_CompletedOrders INT;
    DECLARE v_Score VARCHAR(50);
    
    SELECT COUNT(*) INTO v_TotalOrders FROM PURCHASE_ORDER WHERE SupplierID = p_SupplierID;
    SELECT COUNT(*) INTO v_CompletedOrders FROM PURCHASE_ORDER WHERE SupplierID = p_SupplierID AND Status = 'Completed';
    
    IF v_TotalOrders = 0 THEN
        SET v_Score = 'No History';
    ELSEIF (v_CompletedOrders / v_TotalOrders) >= 0.8 THEN
        SET v_Score = '5 Stars - Excellent';
    ELSEIF (v_CompletedOrders / v_TotalOrders) >= 0.5 THEN
        SET v_Score = '3 Stars - Average';
    ELSE
        SET v_Score = '1 Star - Poor';
    END IF;
    
    RETURN v_Score;
END //

DELIMITER ;