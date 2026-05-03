use inventory_db;
DELIMITER //

CREATE PROCEDURE AuditExpiringStock()
BEGIN
    DECLARE done INT DEFAULT FALSE;
    DECLARE v_Branch INT;
    DECLARE v_Product INT;
    DECLARE v_Expiry DATE;
    
    -- Define the cursor to find items expiring in the next 30 days
    DECLARE cur_expiry CURSOR FOR 
        SELECT BranchID, ProductID, ExpiryDate 
        FROM INVENTORY 
        WHERE ExpiryDate IS NOT NULL AND ExpiryDate <= DATE_ADD(CURDATE(), INTERVAL 30 DAY);
        
    -- Handle the end of the loop
    DECLARE CONTINUE HANDLER FOR NOT FOUND SET done = TRUE;
    
    -- Clear old alerts
    TRUNCATE TABLE EXPIRY_ALERTS;
    
    OPEN cur_expiry;
    
    read_loop: LOOP
        FETCH cur_expiry INTO v_Branch, v_Product, v_Expiry;
        
        IF done THEN
            LEAVE read_loop;
        END IF;
        
        -- Generate the alert for each row
        INSERT INTO EXPIRY_ALERTS (BranchID, ProductID, Message)
        VALUES (v_Branch, v_Product, CONCAT('Warning: Product expires on ', v_Expiry));
    END LOOP;
    
    CLOSE cur_expiry;
END //

DELIMITER ;