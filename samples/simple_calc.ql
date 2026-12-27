INSERT INTO Runtime (Id, Type) VALUES (a, INT, 10);
INSERT INTO Runtime (Id, Type) VALUES (b, INT, 20);
INSERT INTO Runtime (Id, Type) VALUES (sum, INT, 0);

UPDATE Runtime SET Val = a + b WHERE Id = sum;

SELECT PRINT(sum);
