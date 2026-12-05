ALTER TABLE products ADD COLUMN stock INT NOT NULL DEFAULT 0;

-- High enough that ordinary order-creation tests across other tickets never
-- run it out; the concurrency test for ticket 16 drains one product down to
-- a small number itself before testing the oversell scenario. Kept well
-- under the total NUMERIC(12,2) column's range when multiplied by a price.
UPDATE products SET stock = 2000;
