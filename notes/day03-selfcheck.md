# Day 3 - Self-check

> Drafted with Claude's help on 2026-12-02, so these were **not** written without notes. Read them, then
> rewrite them in your own words before you submit.

## 1. Why did the recording fail, and what exactly fixed it?

**Why it failed.** The recording replays the values of one old session. When I logged in during
recording, the login form carried a hidden `__RequestVerificationToken`, and the server had also given
my browser an antiforgery cookie. On replay JMeter gets a new cookie, but the script still sends the
**old token**. The pair no longer matches, so the server answers **400** and the login never happens.
After that every step that needs a login quietly lands on the login page with a 200, so the error
rate hides most of the damage.

**What fixed it.**
- Read the token from the page that renders each form (login, add to basket, checkout, logout) with a
  Regular Expression Extractor into `${token}`, and send `${token}` back in the form.
- Keep the **Cookie Manager**, because the token only works with the cookie the server sent with the
  same page.
- Use the user's own email and password from `users.csv`, and read the other dynamic values (product
  id, price, basket row id) from the pages.
- Give each extractor the default `NOT_FOUND` and add an assertion that fails on it, and check page
  content, so a wrong page cannot pass as a 200.

## 2. What breaks when one Conduit value is hard-coded?

Take the article **slug**. The server creates it when the article is made, and it is different for
every user and every run.
- If the article no longer exists, GET, PUT and DELETE all return **404**.
- If it belongs to another user, GET returns 200 with the wrong article, and PUT and DELETE return
  **403**.

The same happens with the other values: a hard-coded **token** stops working after 5 minutes (401),
and a hard-coded username or email can only be registered once, then gives **409**. So the script
works once, for one user, then fails or tests the wrong thing.

## 3. Explain correlation to a manual tester in one minute.

When you log in by hand, the page hands your browser a secret code that is only valid for you, for
this visit. Your browser sends it back with the Login button without you noticing. A recorded script
copies the code from yesterday's visit, so today the server says "this is not my code" and refuses.

Correlation means the script does what your browser does: **take the value the server just gave
you, and hand it back on the next request.** In JMeter I find the value in the response with an
extractor, keep it in a variable for that one user, and use the variable in the next request. It
applies to security tokens, session cookies, and ids the server creates, like a new article's slug.

Without it a script works only once, for one user, which is not a performance test.
