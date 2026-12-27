INSERT INTO Runtime (Id, Type) VALUES (n, INT, 5);
INSERT INTO Runtime (Id, Type) VALUES (fact, INT, 1);
INSERT INTO Runtime (Id, Type) VALUES (step, INT, 1);

WHILE EXISTS (SELECT FROM Runtime WHERE n > 1) BEGIN

    UPDATE Runtime SET Val = fact * n WHERE Id = fact;
    UPDATE Runtime SET Val = step + 1 WHERE Id = step;
    UPDATE Runtime SET Val = n - 1 WHERE Id = n;

END;

SELECT PRINT(fact);
SELECT PRINT(step);
