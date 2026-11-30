-- Day 1 (D1.6): prove the basket row created through the eShopOnWeb UI exists.
-- Run in SSMS against the catalog database: eShopCatalog_<name>
--
-- When a logged-in user adds an item, eShopOnWeb stores the basket with
-- BuyerId = the user's login name (demouser@microsoft.com).
-- Anonymous baskets use a GUID from the basket cookie as BuyerId instead.

USE [eShopCatalog_<name>];   -- TODO: replace <name> with your database suffix
GO

-- 1. The basket and every item in it, with product name and line total
SELECT  b.Id            AS BasketId,
        b.BuyerId,
        bi.Id           AS BasketItemId,
        bi.CatalogItemId,
        c.Name          AS ProductName,
        bi.UnitPrice,
        bi.Quantity,
        bi.UnitPrice * bi.Quantity AS LineTotal
FROM    dbo.Baskets      AS b
JOIN    dbo.BasketItems  AS bi ON bi.BasketId = b.Id
JOIN    dbo.Catalog      AS c  ON c.Id        = bi.CatalogItemId
WHERE   b.BuyerId = 'demouser@microsoft.com'
ORDER BY bi.Id DESC;

-- 2. Quick check: does the basket header exist at all, and how many items does it hold?
SELECT  b.Id, b.BuyerId, COUNT(bi.Id) AS ItemCount
FROM    dbo.Baskets     AS b
LEFT JOIN dbo.BasketItems AS bi ON bi.BasketId = b.Id
WHERE   b.BuyerId = 'demouser@microsoft.com'
GROUP BY b.Id, b.BuyerId;
