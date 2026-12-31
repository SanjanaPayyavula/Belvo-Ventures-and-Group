# Implementation notes — continuation pass

## Added in this pass
- Removed the shared default administrator password from seed logic and README. First-admin creation now requires explicit `ADMIN_EMAIL` and `ADMIN_PASSWORD` environment variables.
- Removed the hardcoded JWT signing key. Development generates an ephemeral key when none is configured; production refuses to start without a real `SECRET_KEY`.
- Added PBKDF2-SHA256 password hashing using Python's standard library, while retaining optional verification of existing bcrypt hashes when the bcrypt package is installed.
- Added consent-gated, self-hosted page-view analytics and an authenticated `/admin/analytics` report. No analytics request is made until the visitor opts in.
- Added a privacy/cookie notice page and cookie settings controls.
- Added `/favicon.ico`, Twitter card metadata, and article URLs to the XML sitemap.
- Added a 30-day editorial topic calendar, manual approval-gated digital promotion workflow, brochure availability register, and AWS access review.

## Not completed in this pass
- The 30 full articles have not been written; the calendar is a topic plan only.
- No venture brochures were included in the archive, so no download links were created.
- No verified event/team information was supplied for expansion.
- No Medium, Substack, X, Threads, GitHub, or AWS accounts were accessed. No posts/emails were sent and no repository was pushed.
- The configured production canonical domain still needs confirmation by BVG.

## Verification
- Python source compilation (`python -m compileall -q app tests`) completed successfully.
- Full pytest execution is blocked in this execution environment because project dependencies are not installed (`python-jose` is missing). Install `requirements.txt` in the project's virtual environment, initialize/seed a test database, then run `pytest -q`.
- This archive has not been deployed. Validate consent behavior, analytics persistence, admin access, and the privacy notice in a local browser before production.
