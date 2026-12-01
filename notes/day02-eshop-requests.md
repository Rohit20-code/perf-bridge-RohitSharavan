# Day 2 - eShopOnWeb web flow: every request

Flow: open the store, log in as `demouser@microsoft.com`, filter by brand .NET and type T-Shirt, add an
item to the basket, check out. Captured on 2026-12-01 in Google Chrome through the DevTools protocol
(the data behind the DevTools Network tab), with a script doing the clicks, a fresh browser profile and
the cache disabled. The full capture is `results/day02/eshop.har` (not committed).

## Page requests

Cookie names used below:
**AF** = `.AspNetCore.Antiforgery.UYZbSkgWgS8`, **ID** = `EshopIdentifier`.

| # | Step | Method and URL (`https://localhost:5001`) | Status | Cookies sent | Form fields / query | Response sets |
|---|---|---|---|---|---|---|
| 1 | Home | GET `/` | 200 | none | - | **AF** cookie; token in the page |
| 34 | Login page | GET `/Identity/Account/Login` | 200 | AF | - | new token in the page; deletes `Identity.External` and the TempData cookie |
| 54 | Log in | POST `/Identity/Account/Login` | 302 to `/` | AF | `Input.Email`, `Input.Password`, `__RequestVerificationToken`, `Input.RememberMe` | **ID** cookie |
| 55 | After login | GET `/` | 200 | AF, ID | - | new token in the page |
| 88 | Filter | GET `/?CatalogModel.BrandFilterApplied=2&CatalogModel.TypesFilterApplied=2&x=16&y=16` | 200 | AF, ID | brand 2, type 2, click position x, y | new token in the page |
| 114 | Add to basket | POST `/Basket` | 302 to `/Basket` | AF, ID | `id`, `name`, `pictureUri`, `price`, `__RequestVerificationToken` | - |
| 115 | Basket | GET `/Basket` | 200 | AF, ID | - | new token in the page |
| 137 | Checkout | GET `/Basket/Checkout` | 200 | AF, ID | - | new token and basket fields in the page |
| 159 | Pay Now | POST `/Basket/Checkout` | 302 to `/Basket/Success` | AF, ID | `Items[0].Id`, `Items[0].Quantity`, `__RequestVerificationToken` | - |
| 160 | Confirmation | GET `/Basket/Success` | 200 | AF, ID | - | new token in the page |

The other 170 requests were static files (CSS, scripts, images, fonts, icon). All returned 200. All
180 requests are listed at the end.

The checkout ordered 2 of the same item: one was already in this user's basket from Day 1, so that
basket row is now part of an order.

## Screenshots

![Logged in](screenshots/day02-store-logged-in.png)
![Filtered catalog](screenshots/day02-store-filtered.png)
![Basket](screenshots/day02-store-basket.png)
![Checkout](screenshots/day02-store-checkout.png)
![Order confirmation](screenshots/day02-store-success.png)

## The two values to find

### `__RequestVerificationToken` (hidden form field)

- **Created by:** every HTML page that contains a form. Each response carried a different value.
- **Sent back by:** the form POSTs, as a form field:

| POST | Token came from |
|---|---|
| #54 Log in | #34 login page |
| #114 Add to basket | #88 filtered catalog |
| #159 Pay Now | #137 checkout page |

- It works only together with the **AF cookie**, which was created by response #1 and sent with every
  later request.
- It is also tied to the logged-in user: the tokens issued after login are longer, and a token taken
  before login is rejected afterwards.

### Login cookie

- The task calls it `.AspNetCore.Identity.Application`. **The store renames it `EshopIdentifier`**
  (`ConfigureCookieSettings.cs`).
- **Created by:** response #54, the 302 answer to the login POST.
- **Sent back by:** every request from #55 onwards, including static files.
- Attributes: `Secure`, `SameSite=Strict`, session cookie. It is not marked `HttpOnly`.
- A cookie with the name `.AspNetCore.Identity.Application` does appear in the **Public API** (port
  5099), created by `POST /api/authenticate`. See [day02-api-calls.md](day02-api-calls.md).

## Static or dynamic

| Value | Static / dynamic | Source response | Return request | In JMeter |
|---|---|---|---|---|
| `__RequestVerificationToken` | **Dynamic** | the page before each POST (#34, #88, #137) | #54, #114, #159 | extract from each page |
| AF cookie value | **Dynamic** | #1 `Set-Cookie` | every later request | Cookie Manager |
| AF cookie name | Static on this install | #1 | - | nothing to do |
| `EshopIdentifier` value | **Dynamic** | #54 `Set-Cookie` | #55 onwards | Cookie Manager |
| `Input.Email`, `Input.Password` | Static per user (test data) | - | #54 | CSV file, one user per thread |
| `Input.RememberMe` = false | Static | login form | #54 | type as is |
| Brand and type filter ids (2, 2) | Data: fixed in this seeded database | `<option>` lists in #55 | #88 | read from the page or test data |
| `x`, `y` | Static (any value; where the button was clicked) | - | #88 | type as is |
| `id`, `name`, `pictureUri`, `price` | **Dynamic data**: depends on the product chosen | product form in #88 | #114 | extract from the page |
| `Items[0].Id` (basket row id) | **Dynamic** | checkout page #137 | #159 | extract |
| `Items[0].Quantity` | **Dynamic** (depends on the basket) | checkout page #137 | #159 | extract |
| Redirect addresses `/`, `/Basket`, `/Basket/Success` | Static in this flow | `Location` header of #54, #114, #159 | next GET | Follow Redirects |
| Static file URLs | Static for this build (`site.js?v=...` changes with the file) | HTML pages | later GETs | Retrieve All Embedded Resources |

## Self-check

> Pick one dynamic value: where is it created, where is it sent back, and what breaks if you hard-code
> it?

`__RequestVerificationToken` is created by the server in the login page (response #34) and sent back as
a form field in the login POST (#54), together with the antiforgery cookie. If I hard-code the captured
value, a new session has a different antiforgery cookie, so the pair no longer matches and the server
answers **400 Bad Request**. The user is not logged in, and every later step that needs the login fails.

I checked this by replaying requests:

| Test | Result |
|---|---|
| New session, token captured earlier | **400** |
| New session, token read from the current login page | 302 (logged in) |
| After login, token read from the page before login | **400** |

## All 180 requests

| # | Step | Method | URL | Status | Cookies sent | Form fields |
|---|---|---|---|---|---|---|
| 1 | 1 | GET | `/` | 200 | none | - |
| 2 | 1 | GET | `/lib/bootstrap/dist/css/bootstrap.css` | 200 | AF | - |
| 3 | 1 | GET | `/css/app.css` | 200 | AF | - |
| 4 | 1 | GET | `/css/app.component.css` | 200 | AF | - |
| 5 | 1 | GET | `/css/shared/components/header/header.css` | 200 | AF | - |
| 6 | 1 | GET | `/css/shared/components/identity/identity.css` | 200 | AF | - |
| 7 | 1 | GET | `/css/shared/components/pager/pager.css` | 200 | AF | - |
| 8 | 1 | GET | `/css/basket/basket.component.css` | 200 | AF | - |
| 9 | 1 | GET | `/css/basket/basket-status/basket-status.component.css` | 200 | AF | - |
| 10 | 1 | GET | `/css/catalog/catalog.component.css` | 200 | AF | - |
| 11 | 1 | GET | `/css/orders/orders.component.css` | 200 | AF | - |
| 12 | 1 | GET | `/images/brand.png` | 200 | AF | - |
| 13 | 1 | GET | `/images/cart.png` | 200 | AF | - |
| 14 | 1 | GET | `/images/main_banner_text.png` | 200 | AF | - |
| 15 | 1 | GET | `/images/arrow-right.svg` | 200 | AF | - |
| 16 | 1 | GET | `/images/products/1.png` | 200 | AF | - |
| 17 | 1 | GET | `/images/products/2.png` | 200 | AF | - |
| 18 | 1 | GET | `/images/products/3.png` | 200 | AF | - |
| 19 | 1 | GET | `/images/products/4.png` | 200 | AF | - |
| 20 | 1 | GET | `/images/products/5.png` | 200 | AF | - |
| 21 | 1 | GET | `/images/products/6.png` | 200 | AF | - |
| 22 | 1 | GET | `/images/products/7.png` | 200 | AF | - |
| 23 | 1 | GET | `/images/products/8.png` | 200 | AF | - |
| 24 | 1 | GET | `/images/products/9.png` | 200 | AF | - |
| 25 | 1 | GET | `/images/products/10.png` | 200 | AF | - |
| 26 | 1 | GET | `/lib/jquery/jquery.js` | 200 | AF | - |
| 27 | 1 | GET | `/lib/bootstrap/dist/js/bootstrap.js` | 200 | AF | - |
| 28 | 1 | GET | `/js/site.js?v=Ynfdc1vuMNOWZfqTj4N3SPcebazoGXiIPgtfE-b2TO4` | 200 | AF | - |
| 29 | 1 | GET | `/images/main_banner.png` | 200 | AF | - |
| 30 | 1 | GET | `/images/arrow-down.png` | 200 | AF | - |
| 31 | 1 | GET | `/fonts/Montserrat-Regular.woff` | 200 | AF | - |
| 32 | 1 | GET | `/fonts/Montserrat-Bold.woff` | 200 | AF | - |
| 33 | 1 | GET | `/favicon.ico` | 200 | AF | - |
| 34 | 2 | GET | `/Identity/Account/Login` | 200 | AF | - |
| 35 | 2 | GET | `/lib/bootstrap/dist/css/bootstrap.css` | 200 | AF | - |
| 36 | 2 | GET | `/css/app.css` | 200 | AF | - |
| 37 | 2 | GET | `/css/app.component.css` | 200 | AF | - |
| 38 | 2 | GET | `/css/shared/components/header/header.css` | 200 | AF | - |
| 39 | 2 | GET | `/css/shared/components/identity/identity.css` | 200 | AF | - |
| 40 | 2 | GET | `/css/shared/components/pager/pager.css` | 200 | AF | - |
| 41 | 2 | GET | `/css/basket/basket.component.css` | 200 | AF | - |
| 42 | 2 | GET | `/css/basket/basket-status/basket-status.component.css` | 200 | AF | - |
| 43 | 2 | GET | `/css/catalog/catalog.component.css` | 200 | AF | - |
| 44 | 2 | GET | `/css/orders/orders.component.css` | 200 | AF | - |
| 45 | 2 | GET | `/images/brand.png` | 200 | AF | - |
| 46 | 2 | GET | `/images/cart.png` | 200 | AF | - |
| 47 | 2 | GET | `/lib/jquery/jquery.js` | 200 | AF | - |
| 48 | 2 | GET | `/lib/bootstrap/dist/js/bootstrap.js` | 200 | AF | - |
| 49 | 2 | GET | `/js/site.js?v=Ynfdc1vuMNOWZfqTj4N3SPcebazoGXiIPgtfE-b2TO4` | 200 | AF | - |
| 50 | 2 | GET | `/Identity/lib/jquery-validation/dist/jquery.validate.js` | 200 | AF | - |
| 51 | 2 | GET | `/Identity/lib/jquery-validation-unobtrusive/jquery.validate.unobtrusive.js` | 200 | AF | - |
| 52 | 2 | GET | `/fonts/Montserrat-Regular.woff` | 200 | AF | - |
| 53 | 2 | GET | `/fonts/Montserrat-Bold.woff` | 200 | AF | - |
| 54 | 3 | POST | `/Identity/Account/Login` | 302 | AF | Input.Email, Input.Password, __RequestVerificationToken, Input.RememberMe |
| 55 | 3 | GET | `/` | 200 | AF, ID | - |
| 56 | 3 | GET | `/lib/bootstrap/dist/css/bootstrap.css` | 200 | AF, ID | - |
| 57 | 3 | GET | `/css/app.css` | 200 | AF, ID | - |
| 58 | 3 | GET | `/css/app.component.css` | 200 | AF, ID | - |
| 59 | 3 | GET | `/css/shared/components/header/header.css` | 200 | AF, ID | - |
| 60 | 3 | GET | `/css/shared/components/identity/identity.css` | 200 | AF, ID | - |
| 61 | 3 | GET | `/css/shared/components/pager/pager.css` | 200 | AF, ID | - |
| 62 | 3 | GET | `/css/basket/basket.component.css` | 200 | AF, ID | - |
| 63 | 3 | GET | `/css/basket/basket-status/basket-status.component.css` | 200 | AF, ID | - |
| 64 | 3 | GET | `/css/catalog/catalog.component.css` | 200 | AF, ID | - |
| 65 | 3 | GET | `/css/orders/orders.component.css` | 200 | AF, ID | - |
| 66 | 3 | GET | `/images/brand.png` | 200 | AF, ID | - |
| 67 | 3 | GET | `/images/arrow-down.png` | 200 | AF, ID | - |
| 68 | 3 | GET | `/images/logout.png` | 200 | AF, ID | - |
| 69 | 3 | GET | `/images/cart.png` | 200 | AF, ID | - |
| 70 | 3 | GET | `/images/main_banner_text.png` | 200 | AF, ID | - |
| 71 | 3 | GET | `/images/arrow-right.svg` | 200 | AF, ID | - |
| 72 | 3 | GET | `/images/products/1.png` | 200 | AF, ID | - |
| 73 | 3 | GET | `/images/products/2.png` | 200 | AF, ID | - |
| 74 | 3 | GET | `/images/products/3.png` | 200 | AF, ID | - |
| 75 | 3 | GET | `/images/products/4.png` | 200 | AF, ID | - |
| 76 | 3 | GET | `/images/products/5.png` | 200 | AF, ID | - |
| 77 | 3 | GET | `/images/products/6.png` | 200 | AF, ID | - |
| 78 | 3 | GET | `/images/products/7.png` | 200 | AF, ID | - |
| 79 | 3 | GET | `/images/products/8.png` | 200 | AF, ID | - |
| 80 | 3 | GET | `/images/products/9.png` | 200 | AF, ID | - |
| 81 | 3 | GET | `/images/products/10.png` | 200 | AF, ID | - |
| 82 | 3 | GET | `/lib/jquery/jquery.js` | 200 | AF, ID | - |
| 83 | 3 | GET | `/lib/bootstrap/dist/js/bootstrap.js` | 200 | AF, ID | - |
| 84 | 3 | GET | `/js/site.js?v=Ynfdc1vuMNOWZfqTj4N3SPcebazoGXiIPgtfE-b2TO4` | 200 | AF, ID | - |
| 85 | 3 | GET | `/images/main_banner.png` | 200 | AF, ID | - |
| 86 | 3 | GET | `/fonts/Montserrat-Regular.woff` | 200 | AF, ID | - |
| 87 | 3 | GET | `/fonts/Montserrat-Bold.woff` | 200 | AF, ID | - |
| 88 | 4 | GET | `/?CatalogModel.BrandFilterApplied=2&CatalogModel.TypesFilterApplied=2&x=16&y=16` | 200 | AF, ID | - |
| 89 | 4 | GET | `/lib/bootstrap/dist/css/bootstrap.css` | 200 | AF, ID | - |
| 90 | 4 | GET | `/css/app.css` | 200 | AF, ID | - |
| 91 | 4 | GET | `/css/app.component.css` | 200 | AF, ID | - |
| 92 | 4 | GET | `/css/shared/components/header/header.css` | 200 | AF, ID | - |
| 93 | 4 | GET | `/css/shared/components/identity/identity.css` | 200 | AF, ID | - |
| 94 | 4 | GET | `/css/shared/components/pager/pager.css` | 200 | AF, ID | - |
| 95 | 4 | GET | `/css/basket/basket.component.css` | 200 | AF, ID | - |
| 96 | 4 | GET | `/css/basket/basket-status/basket-status.component.css` | 200 | AF, ID | - |
| 97 | 4 | GET | `/css/catalog/catalog.component.css` | 200 | AF, ID | - |
| 98 | 4 | GET | `/css/orders/orders.component.css` | 200 | AF, ID | - |
| 99 | 4 | GET | `/images/brand.png` | 200 | AF, ID | - |
| 100 | 4 | GET | `/images/arrow-down.png` | 200 | AF, ID | - |
| 101 | 4 | GET | `/images/logout.png` | 200 | AF, ID | - |
| 102 | 4 | GET | `/images/cart.png` | 200 | AF, ID | - |
| 103 | 4 | GET | `/images/main_banner_text.png` | 200 | AF, ID | - |
| 104 | 4 | GET | `/images/arrow-right.svg` | 200 | AF, ID | - |
| 105 | 4 | GET | `/images/products/1.png` | 200 | AF, ID | - |
| 106 | 4 | GET | `/images/products/4.png` | 200 | AF, ID | - |
| 107 | 4 | GET | `/images/products/6.png` | 200 | AF, ID | - |
| 108 | 4 | GET | `/lib/jquery/jquery.js` | 200 | AF, ID | - |
| 109 | 4 | GET | `/lib/bootstrap/dist/js/bootstrap.js` | 200 | AF, ID | - |
| 110 | 4 | GET | `/js/site.js?v=Ynfdc1vuMNOWZfqTj4N3SPcebazoGXiIPgtfE-b2TO4` | 200 | AF, ID | - |
| 111 | 4 | GET | `/images/main_banner.png` | 200 | AF, ID | - |
| 112 | 4 | GET | `/fonts/Montserrat-Regular.woff` | 200 | AF, ID | - |
| 113 | 4 | GET | `/fonts/Montserrat-Bold.woff` | 200 | AF, ID | - |
| 114 | 5 | POST | `/Basket` | 302 | AF, ID | id, name, pictureUri, price, __RequestVerificationToken |
| 115 | 5 | GET | `/Basket` | 200 | AF, ID | - |
| 116 | 5 | GET | `/lib/bootstrap/dist/css/bootstrap.css` | 200 | AF, ID | - |
| 117 | 5 | GET | `/css/app.css` | 200 | AF, ID | - |
| 118 | 5 | GET | `/css/app.component.css` | 200 | AF, ID | - |
| 119 | 5 | GET | `/css/shared/components/header/header.css` | 200 | AF, ID | - |
| 120 | 5 | GET | `/css/shared/components/identity/identity.css` | 200 | AF, ID | - |
| 121 | 5 | GET | `/css/shared/components/pager/pager.css` | 200 | AF, ID | - |
| 122 | 5 | GET | `/css/basket/basket.component.css` | 200 | AF, ID | - |
| 123 | 5 | GET | `/css/basket/basket-status/basket-status.component.css` | 200 | AF, ID | - |
| 124 | 5 | GET | `/css/catalog/catalog.component.css` | 200 | AF, ID | - |
| 125 | 5 | GET | `/css/orders/orders.component.css` | 200 | AF, ID | - |
| 126 | 5 | GET | `/images/brand.png` | 200 | AF, ID | - |
| 127 | 5 | GET | `/images/arrow-down.png` | 200 | AF, ID | - |
| 128 | 5 | GET | `/images/logout.png` | 200 | AF, ID | - |
| 129 | 5 | GET | `/images/cart.png` | 200 | AF, ID | - |
| 130 | 5 | GET | `/images/main_banner_text.png` | 200 | AF, ID | - |
| 131 | 5 | GET | `/images/products/1.png` | 200 | AF, ID | - |
| 132 | 5 | GET | `/lib/jquery/jquery.js` | 200 | AF, ID | - |
| 133 | 5 | GET | `/lib/bootstrap/dist/js/bootstrap.js` | 200 | AF, ID | - |
| 134 | 5 | GET | `/js/site.js?v=Ynfdc1vuMNOWZfqTj4N3SPcebazoGXiIPgtfE-b2TO4` | 200 | AF, ID | - |
| 135 | 5 | GET | `/images/main_banner.png` | 200 | AF, ID | - |
| 136 | 5 | GET | `/fonts/Montserrat-Regular.woff` | 200 | AF, ID | - |
| 137 | 6 | GET | `/Basket/Checkout` | 200 | AF, ID | - |
| 138 | 6 | GET | `/lib/bootstrap/dist/css/bootstrap.css` | 200 | AF, ID | - |
| 139 | 6 | GET | `/css/app.css` | 200 | AF, ID | - |
| 140 | 6 | GET | `/css/app.component.css` | 200 | AF, ID | - |
| 141 | 6 | GET | `/css/shared/components/header/header.css` | 200 | AF, ID | - |
| 142 | 6 | GET | `/css/shared/components/identity/identity.css` | 200 | AF, ID | - |
| 143 | 6 | GET | `/css/shared/components/pager/pager.css` | 200 | AF, ID | - |
| 144 | 6 | GET | `/css/basket/basket.component.css` | 200 | AF, ID | - |
| 145 | 6 | GET | `/css/basket/basket-status/basket-status.component.css` | 200 | AF, ID | - |
| 146 | 6 | GET | `/css/catalog/catalog.component.css` | 200 | AF, ID | - |
| 147 | 6 | GET | `/css/orders/orders.component.css` | 200 | AF, ID | - |
| 148 | 6 | GET | `/images/brand.png` | 200 | AF, ID | - |
| 149 | 6 | GET | `/images/arrow-down.png` | 200 | AF, ID | - |
| 150 | 6 | GET | `/images/logout.png` | 200 | AF, ID | - |
| 151 | 6 | GET | `/images/cart.png` | 200 | AF, ID | - |
| 152 | 6 | GET | `/images/main_banner_text.png` | 200 | AF, ID | - |
| 153 | 6 | GET | `/images/products/1.png` | 200 | AF, ID | - |
| 154 | 6 | GET | `/lib/jquery/jquery.js` | 200 | AF, ID | - |
| 155 | 6 | GET | `/lib/bootstrap/dist/js/bootstrap.js` | 200 | AF, ID | - |
| 156 | 6 | GET | `/js/site.js?v=Ynfdc1vuMNOWZfqTj4N3SPcebazoGXiIPgtfE-b2TO4` | 200 | AF, ID | - |
| 157 | 6 | GET | `/images/main_banner.png` | 200 | AF, ID | - |
| 158 | 6 | GET | `/fonts/Montserrat-Regular.woff` | 200 | AF, ID | - |
| 159 | 7 | POST | `/Basket/Checkout` | 302 | AF, ID | Items[0].Id, Items[0].Quantity, __RequestVerificationToken |
| 160 | 7 | GET | `/Basket/Success` | 200 | AF, ID | - |
| 161 | 7 | GET | `/lib/bootstrap/dist/css/bootstrap.css` | 200 | AF, ID | - |
| 162 | 7 | GET | `/css/app.css` | 200 | AF, ID | - |
| 163 | 7 | GET | `/css/app.component.css` | 200 | AF, ID | - |
| 164 | 7 | GET | `/css/shared/components/header/header.css` | 200 | AF, ID | - |
| 165 | 7 | GET | `/css/shared/components/identity/identity.css` | 200 | AF, ID | - |
| 166 | 7 | GET | `/css/shared/components/pager/pager.css` | 200 | AF, ID | - |
| 167 | 7 | GET | `/css/basket/basket.component.css` | 200 | AF, ID | - |
| 168 | 7 | GET | `/css/basket/basket-status/basket-status.component.css` | 200 | AF, ID | - |
| 169 | 7 | GET | `/css/catalog/catalog.component.css` | 200 | AF, ID | - |
| 170 | 7 | GET | `/css/orders/orders.component.css` | 200 | AF, ID | - |
| 171 | 7 | GET | `/images/brand.png` | 200 | AF, ID | - |
| 172 | 7 | GET | `/images/arrow-down.png` | 200 | AF, ID | - |
| 173 | 7 | GET | `/images/logout.png` | 200 | AF, ID | - |
| 174 | 7 | GET | `/images/cart.png` | 200 | AF, ID | - |
| 175 | 7 | GET | `/images/main_banner_text.png` | 200 | AF, ID | - |
| 176 | 7 | GET | `/lib/jquery/jquery.js` | 200 | AF, ID | - |
| 177 | 7 | GET | `/lib/bootstrap/dist/js/bootstrap.js` | 200 | AF, ID | - |
| 178 | 7 | GET | `/js/site.js?v=Ynfdc1vuMNOWZfqTj4N3SPcebazoGXiIPgtfE-b2TO4` | 200 | AF, ID | - |
| 179 | 7 | GET | `/images/main_banner.png` | 200 | AF, ID | - |
| 180 | 7 | GET | `/fonts/Montserrat-Regular.woff` | 200 | AF, ID | - |

Step: 1 open home, 2 login page, 3 log in, 4 filter, 5 add to basket, 6 checkout page, 7 pay now.
