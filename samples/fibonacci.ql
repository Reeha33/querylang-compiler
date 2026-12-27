INSERT INTO Runtime (Id, Type) VALUES (a, INT, 0);
INSERT INTO Runtime (Id, Type) VALUES (b, INT, 1);
INSERT INTO Runtime (Id, Type) VALUES (temp, INT, 0);
INSERT INTO Runtime (Id, Type) VALUES (i, INT, 0);
INSERT INTO Runtime (Id, Type) VALUES (n, INT, 5);

WHILE EXISTS (SELECT FROM Runtime WHERE i < n) BEGIN
    UPDATE Runtime SET Val = a + b WHERE Id = temp;
    UPDATE Runtime SET Val = b WHERE Id = a;
    UPDATE Runtime SET Val = temp WHERE Id = b;
    UPDATE Runtime SET Val = i + 1 WHERE Id = i;
END;

SELECT PRINT(b);
