-- Day 3 - Data check after the D3.4 run (10 users x 3 iterations)
-- Database: eShopCatalog_RohitSharavan on (localdb)\MSSQLLocalDB
-- Run:      sqlcmd -S "(localdb)\MSSQLLocalDB" -E -d eShopCatalog_RohitSharavan -i notes/day03-data-check.sql
--
-- The script adds one item to a basket in every iteration and then checks out. Checkout turns
-- the basket into an order and DELETES the basket, so the rows the script created now live in
-- Orders / OrderItems. The run started at 2026-12-02 05:29:50 UTC (11:00 in Chennai); older
-- test orders are left out by the date filter.

-- Q1. Basket rows left behind by the test users. Expected 0, because checkout deletes the basket.
SELECT COUNT(*) AS basket_rows_left
FROM Baskets
WHERE BuyerId LIKE 'perfdata%';
-- Result: 0

-- Q2. Orders created during the run. Expected 30 = 10 users x 3 iterations.
SELECT COUNT(*) AS orders_in_run
FROM Orders
WHERE BuyerId LIKE 'perfdata%'
  AND OrderDate >= '2026-12-02 05:29:50 +00:00';
-- Result: 30

-- Q3. The same per user. Expected 3 each.
SELECT BuyerId, COUNT(*) AS orders
FROM Orders
WHERE BuyerId LIKE 'perfdata%'
  AND OrderDate >= '2026-12-02 05:29:50 +00:00'
GROUP BY BuyerId
ORDER BY BuyerId;
-- Result: perfdata001@example.com ... perfdata010@example.com, 3 orders each

-- Q4. Items and units in those orders. Expected 30 and 30 (one item, quantity 1, per iteration).
SELECT COUNT(*) AS order_items, SUM(i.Units) AS units
FROM OrderItems AS i
JOIN Orders AS o ON o.Id = i.OrderId
WHERE o.BuyerId LIKE 'perfdata%'
  AND o.OrderDate >= '2026-12-02 05:29:50 +00:00';
-- Result: order_items = 30, units = 30

-- Q5. Orders from before this run (my earlier 1-user and 2-user test runs and the Day 2 checkout).
SELECT COUNT(*) AS earlier_orders
FROM Orders
WHERE OrderDate < '2026-12-02 05:29:50 +00:00';
-- Result: 6

-- Conclusion: 30 orders match the script's 10 x 3 = 30 iterations, and no basket rows remain.
-- (The 10 test accounts are in eShopIdentity_RohitSharavan, table AspNetUsers: 10 rows 'perfdata%'.)
