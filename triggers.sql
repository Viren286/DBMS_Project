USE HUSN;

DELIMITER //

DROP TRIGGER IF EXISTS log_weight_update_trigger//

CREATE TRIGGER log_weight_update_trigger
AFTER UPDATE ON users
FOR EACH ROW
BEGIN
    -- If the user's weight has changed, log a new health metric entry.
    -- We insert 0.0 for BMI because the BEFORE INSERT trigger on health_metric
    -- will automatically calculate and overwrite it!
    IF OLD.weight != NEW.weight THEN
        INSERT INTO health_metric (user_id, bmi, body_fat_percentage, recorded_date)
        VALUES (NEW.user_id, 0.0, 0.0, CURDATE());
    END IF;
END//

DROP TRIGGER IF EXISTS calculate_bmi_trigger//

CREATE TRIGGER calculate_bmi_trigger
BEFORE INSERT ON health_metric
FOR EACH ROW
BEGIN
    DECLARE user_height DECIMAL(5,2);
    DECLARE user_weight DECIMAL(5,2);

    -- Fetch the correct height and weight for the user
    SELECT height, weight INTO user_height, user_weight
    FROM users
    WHERE user_id = NEW.user_id;

    -- Calculate BMI: weight / (height_in_meters)^2
    -- The height in the users table is currently in cm
    IF user_height > 0 THEN
        SET NEW.bmi = user_weight / ((user_height / 100) * (user_height / 100));
    END IF;
END//

DELIMITER ;
