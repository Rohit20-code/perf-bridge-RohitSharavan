# Week 1 Practice Challenge - Conduit API

Script: [week1-challenge.jmx](../scripts/week1-challenge.jmx)  
Test data: [week1-challenge-users.csv](../data/week1-challenge-users.csv) (20 users registered in `setUp`)  
Command:
```powershell
jmeter -n -t scripts/week1-challenge.jmx -l results/W1C-01_conduit_20u.jtl -e -o results/W1C-01-report -j results/W1C-01.log -Jusers=20 -Jrampup=20 -Jduration=300
```

## 5-Line Run Summary (20 Users, 5 Minutes)

1. **p95 per transaction:** `TX_01_Login` **6,724 ms**, `TX_02_CreateArticle` **6,529 ms**, `TX_03_GlobalFeedAndFavourite` **5,645 ms**, `TX_04_AddComment` **6,418 ms**, `TX_05_GetMyFeed` **360 ms**, `TX_06_DeleteOwnArticle` **6,089 ms** (Total p95: **5,797 ms**).
2. **Throughput:** **7.80 req/s** overall across 2,499 samples (~1.20–1.22 iterations/s per transaction).
3. **Error %:** **1.80%** overall (45 errors out of 2,499 samples; 0% on 5 of 6 transactions, 12.78% on `03b_POST_favourite_article`).
4. **One observation:** All 45 errors were `404` on `03b_POST_favourite_article` caused by a cross-user race condition: Thread A picked a random slug from `03a_GET_global_feed` that Thread B deleted in `TX_06_DeleteOwnArticle` before Thread A called `/favorite`. Also, write endpoints (`login`, `create`, `favorite`, `comment`, `delete`) were much slower (~940–1,620 ms median) than reads (`03a_GET_global_feed` 8 ms, `05_GET_my_feed` 8.5 ms) due to SQLite write locking under 20 concurrent threads.
5. **One open question:** Should `03a_GET_global_feed` filter out freshly created test articles (or favourite a pre-seeded static article) so concurrent deletes do not produce false `404`s in load tests?

## Closed-Notes Self-Check Answers

### (a) Where each extractor sits and why
- **Token (`token` ← `$.user.token`):** Child of `01_POST_login` inside `TX_01_Login`, because the token is returned at login and needed by every subsequent authenticated request (`create`, `favorite`, `comment`, `feed`, `delete`).
- **Own article slug (`mySlug` ← `$.article.slug`):** Child of `02_POST_create_article` inside `TX_02_CreateArticle`, because the newly created article's slug is needed to add a comment (`TX_04`) and delete that same article (`TX_06`).
- **Random global-feed slug (`favSlug` ← `$.articles[*].slug`, Match No. `0`):** Child of `03a_GET_global_feed` inside `TX_03_GlobalFeedAndFavourite`, scoped directly to the sampler that returns the global feed so it picks a random slug right before `03b_POST_favourite_article` (with default `${mySlug}` if the feed were empty).
- **Comment ID (`commentId` ← `$.comment.id`):** Child of `04_POST_add_comment` inside `TX_04_AddComment`, capturing the created comment's ID right after posting.

### (b) Users needed for 20 TPS with 0.5 s response time and 3 s think time
$$N = \lambda \times (R + Z) = 20 \times (0.5 + 3.0) = 20 \times 3.5 = \mathbf{70\text{ users}}$$

## Self-Check Checklist

- [ ] Flow works for 10+ users with 0% errors *(20/20 `setUp` passed with 0% errors, and 5/6 main transactions had 0% errors, but `03b_POST_favourite_article` hit 45 `404`s from the concurrent delete race condition—noted in `day05.md` to revise)*
- [x] Correlation complete, nothing hard-coded (`token`, `mySlug`, `favSlug`, `commentId`)
- [x] Every sampler asserted; transactions named per SOP (`TX_01_Login` .. `TX_06_DeleteOwnArticle`)
- [x] Test data parameterised from CSV (`data/week1-challenge-users.csv`)
- [x] Workload: properties (`users`, `rampup`, `duration`, `host`, `port`, `protocol`), think time (`0.5–1.5 s`), scheduler enabled
- [x] Non-GUI run with HTML report (`results/W1C-01-report/index.html`)
- [x] Run summary complete
- [x] Both written answers correct (`70 users` and extractor placements)
