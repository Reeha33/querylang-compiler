INSERT INTO Runtime (Id, Type) VALUES (base, INT, 2);
INSERT INTO Runtime (Id, Type) VALUES (exp, INT, 3);
INSERT INTO Runtime (Id, Type) VALUES (result, INT, 1);

WHILE EXISTS (SELECT FROM Runtime WHERE exp > 0) BEGIN
    UPDATE Runtime SET Val = result * base WHERE Id = result;
    UPDATE Runtime SET Val = exp - 1 WHERE Id = exp;
END;

SELECT PRINT(result);
