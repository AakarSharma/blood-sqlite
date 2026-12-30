BEGIN;
CREATE TABLE items (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    price_cents INTEGER NOT NULL CHECK (price_cents >= 0)
) STRICT;
CREATE TABLE sales (
    item_id INTEGER PRIMARY KEY,
    units INTEGER NOT NULL CHECK (units > 0)
) STRICT;
INSERT INTO items VALUES (1, 'Tea', 250), (2, 'Coffee', 400), (3, 'Cocoa', 350);
INSERT INTO sales VALUES (1, 3), (2, 2), (1, 2)
ON CONFLICT(item_id) DO UPDATE SET units = units + excluded.units;
COMMIT;

SELECT i.name, coalesce(s.units, 0) AS sold,
       coalesce(s.units * i.price_cents, 0) AS revenue_cents
FROM items AS i
LEFT JOIN sales AS s ON s.item_id = i.id
ORDER BY revenue_cents DESC, i.id;
