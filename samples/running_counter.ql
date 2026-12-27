INSERT INTO Runtime (Id, Type) VALUES (i, INT, 1);

WHILE EXISTS (SELECT FROM Runtime WHERE i <= 3) BEGIN
    SELECT PRINT(i);
    UPDATE Runtime SET Val = i + 1 WHERE Id = i;
END;
