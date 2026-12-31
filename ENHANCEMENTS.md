# BVG Website Enhancements

This update is built on the existing BELVO SYNAPSE FastAPI + Jinja2 project. The existing homepage, visual design system, CSS, JavaScript, logos, fonts, and existing pages have been retained.

## Added public pages

- `/blogs` — dedicated index for the existing editorial articles.
- `/blogs/{slug}` — blog-friendly URLs for existing articles.
- `/team` — team-facing page using the existing leadership presentation and only the currently verified founder profile.
- `/events` — events page that reads only records already stored as `Achievement` entries with `type="event"`. It intentionally shows an empty state when no verified event records exist; it does not invent events.

## Navigation and discoverability

- Added links to Blogs, Events, and Team in the existing navigation and footer.
- Added the new public routes to `sitemap.xml`.
- Reused the existing page hero, cards, typography, spacing, colours, and shared site layout.

## Run locally

From the project directory, with the existing virtual environment activated:

```powershell
pip install -r requirements.txt
python -m app.seed
python run.py
```

Open `http://127.0.0.1:8000`.

## Important publishing notes

- The Events page is intentionally empty until BVG confirms and enters event records. Do not add unverified dates, registration URLs, or event claims.
- The Team page currently shows only the verified founder profile. Add other people only after BVG confirms their names, roles, photos, and permission to publish.
- Existing default admin credentials and development secrets must be changed before any public deployment. Keep `.env` private and never commit it.
- This ZIP is a local development update. It has not been pushed or deployed to the live website.
