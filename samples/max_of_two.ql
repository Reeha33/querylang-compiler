INSERT INTO Runtime (Id, Type) VALUES (a, INT, 10);
INSERT INTO Runtime (Id, Type) VALUES (b, INT, 20);
INSERT INTO Runtime (Id, Type) VALUES (max, INT, 0);

UPDATE Runtime SET Val = a WHERE Id = max AND a > b;
UPDATE Runtime SET Val = b WHERE Id = max AND b >= a;

SELECT PRINT(max);
