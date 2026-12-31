# Phase 4 report

## Status
| Task | Status |
|---|---|
| GA4 (consent-gated, one config call per page load) | Partial: needs your ID and a live check |
| Cookie consent | Partial: logic tested with a stand-in browser only |
| Brochures | Blocked: no approved PDFs or URLs in the project (see BROCHURE_STATUS.md) |
| 30 articles | Partial: 3 drafts written, 27 pending; Markdown loader now supports articles without an optional related-link field |
| Belvo Digital inventory | Blocked: no article titles or URLs obtained |
| Favicon | Paths exist; PNG 64x64 and Apple icon 180x180. Official approval not verifiable |
| SEO | Partial: article og:type, favicon.ico link, organisation author added; JSON-LD text is now safely escaped |
| Performance | Partial: 6 image tags have no lazy attribute (not reviewed for above-the-fold) |
| Browser, tablet, mobile, admin, forms | Not tested |

## Publishing a draft
Review a file in app/content/articles, set `published: true`, optionally add `date: 1 January 2027`.

## Google Analytics
In analytics.google.com: Admin > Data streams > Web > copy the Measurement ID (G-...).
Put it in `.env` as GA_MEASUREMENT_ID, restart, accept cookies, then check Realtime.
If page views look doubled, review "Enhanced measurement" history-change events.

## Run
pip install -r requirements.txt
py -m pytest
py -m app.seed
py run.py

## Needed from you
GA4 ID, brochure PDFs, Belvo Digital article links, article approval, confirmation of team/intern figures.

## Tests
- Targeted article-loader and JSON-LD security tests: 5 passed.
- Python compile check: passed.
- Full project test collection: blocked because `python-jose` (`jose`) is not installed in the audit environment. It is listed in `requirements.txt`; package installation could not reach the package index in this environment.
- Team and Events template files were compared with the uploaded archive and are byte-for-byte unchanged.
- Live browser, mobile/tablet, GA4 Realtime, and production checks remain outstanding.


## Blog drafting update
- Prepared 30 original Markdown article drafts in `app/content/articles/`.
- All 30 drafts remain unpublished (`published: false`).
- Updated `docs/marketing/30_DAY_BLOG_CALENDAR.md` to reflect draft completion.
- Added `docs/marketing/BLOG_DRAFT_REVIEW.md` with publication safeguards and required approvals.
- No external publishing or deployment was performed.
- Draft completion does not replace management review, verification of venture-specific facts, image/alt-text review, SEO metadata review, or browser QA.
