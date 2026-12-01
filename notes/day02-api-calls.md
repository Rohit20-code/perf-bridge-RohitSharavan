# Day 2 - JWT API calls: eShop Public API and Conduit

Captured on 2026-12-01 in Swagger UI in Google Chrome. A script did the clicks (Try it out, Execute,
Authorize) and recorded the requests through the DevTools protocol, with a fresh browser profile for
each application. Full captures: `results/day02/publicapi.har` and `conduit.har` (not committed).

## D2.2 - Running Conduit

- Cloned into `apps/aspnetcore-realworld-example-app` (ignored by git).
- The current code needs .NET SDK 10.0.403 or later, so I installed 10.0.404 in my user folder (no
  admin rights; the system install is unchanged).
- It also needs a signing key (`Jwt__SigningKey`). [run-conduit.ps1](../scripts/run-conduit.ps1)
  creates a random one, then runs `dotnet run` in `src/Conduit`.
- Port 5000 is used by the eShop store, so Conduit listens on `http://localhost:5050`.
- Data is stored in SQLite.
- I registered `perfuser1` through Swagger: **201**.

![Conduit registration in Swagger](screenshots/conduit-register.png)

### Self-check

> Which Conduit endpoints need a token, and how does Swagger show that?

| Needs a token (12) | Public (7) |
|---|---|
| GET and PUT `/api/user` | POST `/api/users` (register) |
| GET `/api/articles/feed` | POST `/api/users/login` |
| POST `/api/articles` | GET `/api/articles` |
| PUT and DELETE `/api/articles/{slug}` | GET `/api/articles/{slug}` |
| POST `/api/articles/{slug}/comments` | GET `/api/articles/{slug}/comments` |
| DELETE `/api/articles/{slug}/comments/{id}` | GET `/api/profiles/{username}` |
| POST and DELETE `/api/articles/{slug}/favorite` | GET `/api/tags` |
| POST and DELETE `/api/profiles/{username}/follow` | |

Swagger shows an **Authorize** button and a padlock, but the padlock is on **all 19** endpoints,
because the app adds the security requirement to the whole document. So the padlock does not tell me
which endpoints need a token. I got the list from the `[Authorize]` attributes in the controllers.
Without a token, `/api/user` and `/api/articles/feed` returned 401 and `/api/articles` returned 200.

![Conduit Swagger padlocks](screenshots/conduit-swagger-padlocks.png)

## eShop Public API (`https://localhost:5099`)

| # | Call | Authorization | Body | Status |
|---|---|---|---|---|
| 1 | POST `/api/authenticate` | none | `username`, `password` | 200, returns `token` |
| 2 | POST `/api/catalog-items` | Bearer token | brand, type, name, description, price, picture fields | **201**, item id 21 |
| 3 | PUT `/api/catalog-items` | Bearer token | same fields plus `id`, price 12 | **200** |
| 4 | PUT `/api/catalog-items` | **none** (Swagger logout) | same as #3 | **401**, `WWW-Authenticate: Bearer` |

![Create with token: 201](screenshots/day02-publicapi-create-201.png)
![Update without token: 401](screenshots/day02-publicapi-put-401.png)

### Cookies

- `POST /api/authenticate` also set a cookie, **`.AspNetCore.Identity.Application`** (`Secure`,
  `HttpOnly`, `SameSite=Lax`), and the browser sent it with calls #2 to #4.
- The API ignores it: call #4 sent the cookie and still got 401. Only the bearer token counts.
- This browser profile had first been used on the store, so the store's cookies were also sent to port
  5099. Cookies belong to the host name (`localhost`), not the port.

### Repeated with curl

Call #3 repeated with `curl.exe`:

```
curl.exe -i -X PUT https://localhost:5099/api/catalog-items -H "Content-Type: application/json" -H "Authorization: Bearer <token>" --data @curl-update.json
```

| Request | Result |
|---|---|
| With the token | `HTTP/1.1 200 OK`, the updated item |
| Without the `Authorization` header | `HTTP/1.1 401 Unauthorized`, `WWW-Authenticate: Bearer` |

## Conduit (`http://localhost:5050`)

| # | Call | Authorization | Body | Status |
|---|---|---|---|---|
| 1 | POST `/api/users` | none | `user.username`, `user.email`, `user.password` | 201, returns `token` |
| 2 | POST `/api/users/login` | none | `user.email`, `user.password` | 200, returns a new `token` |
| 3 | POST `/api/articles` | Bearer token from #2 | `article.title`, `description`, `body`, `tagList` | 201, returns `slug` |
| 4 | PUT `/api/articles/day-2-article` | Bearer token from #2 | `article.body` | 200 |
| 5 | DELETE `/api/articles/day-2-article` | Bearer token from #2 | none | 204 |

Conduit used no cookies. It accepts both `Bearer <token>` and `Token <token>` in the `Authorization`
header.

## Static or dynamic

| Value | Static / dynamic | Source response | Return request | If hard-coded |
|---|---|---|---|---|
| eShop `username`, `password` | Static (test data) | - | authenticate | fine while the account exists |
| eShop JWT `token` | **Dynamic**, valid 7 days | authenticate | `Authorization` header of #2, #3 | works until it expires, then 401 |
| `.AspNetCore.Identity.Application` | **Dynamic** | authenticate `Set-Cookie` | later Public API calls | no effect: the API does not use it |
| New catalog item `id` (21) | **Dynamic** | create response (body and `Location`) | PUT body | updates the wrong item |
| Item `name` | **Dynamic** (must be unique; I added a timestamp) | made by the client | create and PUT | creating the same name again is rejected |
| `catalogBrandId`, `catalogTypeId` | Static data in this database | catalog brand and type lists | create and PUT | fails if the data changes |
| Description, price | Static (test data) | - | create and PUT | fine |
| `pictureBase64`, `pictureName` | Static (sent empty) | - | create and PUT | fine |
| `pictureUri` | Sent empty on create; the server assigns a default picture. I sent that file name in the PUT | create response shows the assigned picture | PUT body | fine while the default picture name stays the same |
| Conduit `username`, `email` | **Must be unique** per registration | made by the client | register | **409 Conflict** (already in use) |
| Conduit `password` | Static (test data) | - | register, login | fine |
| Conduit JWT `token` | **Dynamic**, valid **5 minutes** | register or login | `Authorization` header of #3 to #5 | 401 once expired |
| Article `slug` | **Dynamic** | create response | PUT and DELETE URL | wrong article, or not found after deletion |
| Article title, description, body, tags | Static (test data) | - | create, update | a repeated title gets a new slug (`-1`, `-2`) |

What this means for my scripts: extract both tokens and the new ids with a JSON Extractor. Conduit
tokens last only 5 minutes, so any longer test has to log in again before the token expires.

## Self-check

> Pick one dynamic value: where is it created, where is it sent back, and what breaks if you hard-code
> it?

The Conduit JWT is created by the login response (`user.token`) and sent back in the `Authorization`
header of the create, update and delete article requests. If I paste a captured token into the script,
it works for at most 5 minutes. After that every protected request returns 401, while public requests
still return 200, so part of the test silently stops doing its work.
