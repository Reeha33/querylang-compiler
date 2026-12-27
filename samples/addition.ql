INSERT INTO Runtime (Id, Type) VALUES (n, INT, 5);
INSERT INTO Runtime (Id, Type) VALUES (sum, INT, 0);

WHILE EXISTS (SELECT FROM Runtime WHERE n > 0) BEGIN
    UPDATE Runtime SET Val = sum + n WHERE Id = sum;
    UPDATE Runtime SET Val = n - 1 WHERE Id = n;
END;

SELECT PRINT(sum);
