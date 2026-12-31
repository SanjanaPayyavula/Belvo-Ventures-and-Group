from fastapi import APIRouter, Request, Depends, HTTPException
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from pathlib import Path

from app.database import get_db
from app.content.team_members import TEAM_MEMBERS
from app.models.company import Company, Venture, Person, Achievement, ProductService, FAQ
from app.models.seo import ExternalProfile, PageSEO
from app.services.seo_service import SEOService
from app.services.insights_service import InsightsService
from app.config import settings
from app.services.search_service import filter_articles, matches
from datetime import date, datetime
import json
from app.services.belqora_catalog import BELQORA_ECOSYSTEM

templates = Jinja2Templates(directory=str(Path(__file__).parent.parent / "templates"))

router = APIRouter()
templates.env.globals["ga_id"] = settings.GA_MEASUREMENT_ID


def article_schema(article: dict) -> str:
    url = f"{settings.BASE_URL}/insights/{article['slug']}"
    data = {
        "@context": "https://schema.org",
        "@type": "BlogPosting",
        "headline": article["title"],
        "description": article["summary"],
        "author": {"@type": "Person", "name": article["author"]},
        "publisher": {"@type": "Organization", "name": settings.COMPANY_NAME},
        "mainEntityOfPage": url,
    }
    if article["author"] == settings.COMPANY_NAME:
        data["author"]["@type"] = "Organization"
    try:
        data["datePublished"] = datetime.strptime(article["date"], "%d %B %Y").date().isoformat()
    except ValueError:
        pass
    # Escape "<" so text can never close the surrounding <script> tag.
    return json.dumps(data).replace("<", "\\u003c")

STATIC_DIR = Path(__file__).parent.parent / "static"

def venture_art(slug: str) -> dict:
    """Logo files for a division, if present in static/img/ventures/.
    '<slug>-mark.*' = icon beside the name (also the dot background by default),
    '<slug>-bg.*'   = optional different image for the dot background (e.g. a full wordmark),
    '<slug>.*'      = full logo kept for reference."""
    art = {}
    for kind, stem in (("mark", f"{slug}-mark"), ("bg", f"{slug}-bg"), ("full", slug)):
        for ext in ("svg", "png", "webp", "jpg"):
            if (STATIC_DIR / "img" / "ventures" / f"{stem}.{ext}").exists():
                art[kind] = f"/static/img/ventures/{stem}.{ext}"
                break
    return art

@router.get("/")
def home_page(request: Request, db: Session = Depends(get_db)):
    company = db.query(Company).first()
    ventures = db.query(Venture).filter(Venture.is_published == True).order_by(Venture.display_order).all()
    faqs = db.query(FAQ).filter(FAQ.is_published == True).order_by(FAQ.display_order).all()
    profiles = db.query(ExternalProfile).all()

    schema_json = SEOService.get_organization_schema(company, ventures, profiles)

    return templates.TemplateResponse(
        request=request,
        name="public/index.html",
        context={
            "company": company,
            "ventures": ventures,
            "art": {v.slug: venture_art(v.slug) for v in ventures},
            "faqs": faqs,
            "schema_json": schema_json,
            "seo_title": "Belvo Synapse | Belvo Ventures Group Knowledge Base",
            "meta_description": company.one_line_definition if company else "Mumbai-based group of ventures founded by Hrishikesh in 2022.",
            "canonical_url": f"{settings.BASE_URL}/"
        }
    )

@router.get("/about")
def about_page(request: Request, db: Session = Depends(get_db)):
    company = db.query(Company).first()

    return templates.TemplateResponse(
        request=request,
        name="public/about.html",
        context={
            "company": company,
            "seo_title": "About Belvo Ventures Group | Mumbai Ecosystem",
            "meta_description": "Belvo Ventures Group began on 14 February 2022 in Mumbai, founded by Hrishikesh. Operating 10 divisions with over 1,000 interns trained.",
            "canonical_url": f"{settings.BASE_URL}/about"
        }
    )

@router.get("/ventures")
def ventures_directory(request: Request, db: Session = Depends(get_db)):
    ventures = db.query(Venture).filter(Venture.is_published == True).order_by(Venture.display_order).all()

    return templates.TemplateResponse(
        request=request,
        name="public/ventures.html",
        context={
            "ventures": ventures,
            "seo_title": "The 10 Operating Divisions | Belvo Ventures Group",
            "meta_description": "Explore the ten specialized divisions of Belvo Ventures Group across digital marketing, funding support, software, interiors, gifting and more.",
            "canonical_url": f"{settings.BASE_URL}/ventures"
        }
    )

@router.get("/ventures/{slug}")
def venture_detail(slug: str, request: Request, db: Session = Depends(get_db)):
    venture = db.query(Venture).filter(Venture.slug == slug, Venture.is_published == True).first()
    if not venture:
        raise HTTPException(status_code=404, detail="Division not found")

    siblings = db.query(Venture).filter(Venture.id != venture.id, Venture.is_published == True).order_by(Venture.display_order).all()
    venture_schema = SEOService.get_venture_schema(venture)

    return templates.TemplateResponse(
        request=request,
        name="public/venture_detail.html",
        context={
            "venture": venture,
            "siblings": siblings,
            "schema_json": venture_schema,
            "seo_title": f"{venture.name} | Division of Belvo Ventures Group",
            "meta_description": f"{venture.name} is the {venture.sector.lower()} division of Belvo Ventures Group in Mumbai. {venture.one_line}",
            "canonical_url": f"{settings.BASE_URL}/ventures/{venture.slug}"
        }
    )

@router.get("/leadership")
def leadership_page(request: Request, db: Session = Depends(get_db)):
    people = db.query(Person).filter(Person.consent_to_publish == True).all()

    return templates.TemplateResponse(
        request=request,
        name="public/leadership.html",
        context={
            "people": people,
            "seo_title": "Executive Leadership | Belvo Ventures Group",
            "meta_description": "Founder and leadership directory for Belvo Ventures Group. Founded by Hrishikesh in 2022 in Mumbai, India.",
            "canonical_url": f"{settings.BASE_URL}/leadership"
        }
    )

@router.get("/achievements")
def achievements_page(request: Request, db: Session = Depends(get_db)):
    achievements = db.query(Achievement).all()

    return templates.TemplateResponse(
        request=request,
        name="public/achievements.html",
        context={
            "achievements": achievements,
            "seo_title": "Milestones & Achievements | Belvo Ventures Group",
            "meta_description": "Verified operational milestones, timeline, and achievements of Belvo Ventures Group from 2022 to present.",
            "canonical_url": f"{settings.BASE_URL}/achievements"
        }
    )

@router.get("/products-services")
def products_services_page(request: Request, db: Session = Depends(get_db)):
    ORDER = [
        "belvo-digital",
        "capvanta",
        "fyndra",
        "verdict",
        "tatva",
        "belqora",
        "klyro",
        "hridayam",
        "amora",
        "sahay"
    ]
    order_map = {slug: idx for idx, slug in enumerate(ORDER)}
    ventures = db.query(Venture).filter(Venture.is_published == True).all()
    ventures = sorted(ventures, key=lambda v: order_map.get(v.slug, 99))

    return templates.TemplateResponse(
        request=request,
        name="public/products_services.html",
        context={
            "ventures": ventures,
            "belqora": BELQORA_ECOSYSTEM,
            "belqora_total": sum(len(c["products"]) for c in BELQORA_ECOSYSTEM),
            "seo_title": "Products & Services | Belvo Ventures Group",
            "meta_description": "Directory of capabilities and services offered across Belvo Ventures Group's ten divisions.",
            "canonical_url": f"{settings.BASE_URL}/products-services"
        }
    )

@router.get("/faq")
def faq_page(request: Request, db: Session = Depends(get_db)):
    faqs = db.query(FAQ).filter(FAQ.is_published == True).order_by(FAQ.display_order).all()
    faq_schema = SEOService.get_faq_schema(faqs)

    return templates.TemplateResponse(
        request=request,
        name="public/faq.html",
        context={
            "faqs": faqs,
            "schema_json": faq_schema,
            "seo_title": "Frequently Asked Questions | Belvo Ventures Group",
            "meta_description": "Official answers and verified facts about Belvo Ventures Group, its founder, operating divisions, and history.",
            "canonical_url": f"{settings.BASE_URL}/faq"
        }
    )

@router.get("/insights")
def insights_page(request: Request, db: Session = Depends(get_db)):
    company = db.query(Company).first()
    nine_ventures = InsightsService.get_nine_ventures()
    belqora_categories = InsightsService.get_belqora_categories()
    founder = InsightsService.get_founder_data()
    milestones = InsightsService.get_timeline_milestones()
    articles = InsightsService.get_articles()
    featured_article = next((a for a in articles if a.get("featured")), articles[0] if articles else None)

    return templates.TemplateResponse(
        request=request,
        name="public/insights.html",
        context={
            "company": company,
            "nine_ventures": nine_ventures,
            "belqora_categories": belqora_categories,
            "founder": founder,
            "milestones": milestones,
            "articles": articles,
            "featured_article": featured_article,
            "seo_title": "Belvo Insights | Company Story, Ecosystem & Perspectives",
            "meta_description": "Official company story, ten-venture ecosystem architecture, and founder insights from Belvo Ventures Group, Mumbai.",
            "canonical_url": f"{settings.BASE_URL}/insights"
        }
    )

@router.get("/insights/{slug}")
def insight_article_detail(slug: str, request: Request, db: Session = Depends(get_db)):
    company = db.query(Company).first()
    article = InsightsService.get_article_by_slug(slug)
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")

    articles = InsightsService.get_articles()
    related_articles = sorted(
        (a for a in articles if a["slug"] != slug),
        key=lambda a: a["category"] != article["category"],
    )[:3]

    return templates.TemplateResponse(
        request=request,
        name="public/article_detail.html",
        context={
            "company": company,
            "article": article,
            "schema_json": article_schema(article),
            "og_type": "article",
            "related_articles": related_articles,
            "seo_title": f"{article['title']} | Belvo Insights",
            "meta_description": article["summary"],
            "canonical_url": f"{settings.BASE_URL}/insights/{article['slug']}"
        }
    )


@router.get("/blogs")
def blogs_page(request: Request, db: Session = Depends(get_db), q: str = "", category: str = ""):
    """Dedicated blog index with search and category filtering."""
    all_articles = InsightsService.get_articles()
    q, category = q.strip()[:100], category.strip()[:60]
    articles = filter_articles(all_articles, q, category)
    featured_article = None
    if not (q or category):
        featured_article = next((a for a in articles if a.get("featured")), None)
    return templates.TemplateResponse(
        request=request,
        name="public/blogs.html",
        context={
            "articles": [a for a in articles if a is not featured_article],
            "featured_article": featured_article,
            "categories": sorted({(a["category_slug"], a["category"]) for a in all_articles}),
            "q": q,
            "category": category,
            "noindex": bool(q or category),
            "seo_title": "Blogs & Perspectives | Belvo Ventures Group",
            "meta_description": "Perspectives and articles from Belvo Ventures Group.",
            "canonical_url": f"{settings.BASE_URL}/blogs"
        }
    )


@router.get("/search")
def search_page(request: Request, db: Session = Depends(get_db), q: str = ""):
    """Search published articles, ventures and FAQs."""
    q = q.strip()[:100]
    results = []
    if q:
        for a in filter_articles(InsightsService.get_articles(), q):
            results.append({"type": "Article", "title": a["title"], "text": a["summary"], "url": f"/insights/{a['slug']}"})
        for v in db.query(Venture).filter(Venture.is_published == True).order_by(Venture.display_order).all():
            if matches(q, v.name, v.sector, v.one_line, v.description):
                results.append({"type": "Venture", "title": v.name, "text": v.one_line, "url": f"/ventures/{v.slug}"})
        for f in db.query(FAQ).filter(FAQ.is_published == True).order_by(FAQ.display_order).all():
            if matches(q, f.question, f.answer):
                results.append({"type": "FAQ", "title": f.question, "text": f.answer, "url": "/faq"})
    return templates.TemplateResponse(
        request=request,
        name="public/search.html",
        context={
            "q": q,
            "results": results,
            "noindex": True,
            "seo_title": "Search | Belvo Ventures Group",
            "meta_description": "Search articles, ventures and FAQs from Belvo Ventures Group.",
            "canonical_url": f"{settings.BASE_URL}/search"
        }
    )


@router.get("/blogs/{slug}")
def blog_detail(slug: str, request: Request, db: Session = Depends(get_db)):
    """Blog-friendly URL for the existing, authored Insights articles."""
    article = InsightsService.get_article_by_slug(slug)
    if not article:
        raise HTTPException(status_code=404, detail="Blog article not found")
    articles = InsightsService.get_articles()
    related_articles = sorted(
        (a for a in articles if a["slug"] != slug),
        key=lambda a: a["category"] != article["category"],
    )[:3]
    company = db.query(Company).first()
    return templates.TemplateResponse(
        request=request,
        name="public/article_detail.html",
        context={
            "company": company,
            "article": article,
            "schema_json": article_schema(article),
            "og_type": "article",
            "related_articles": related_articles,
            "seo_title": f"{article['title']} | Belvo Blog",
            "meta_description": article["summary"],
            "canonical_url": f"{settings.BASE_URL}/insights/{article['slug']}"
        }
    )


@router.get("/team")
def team_page(request: Request, db: Session = Depends(get_db)):
    """Team directory: publish only people whose profile consent is recorded."""
    people = db.query(Person).filter(Person.consent_to_publish == True).all()
    return templates.TemplateResponse(
        request=request,
        name="public/team.html",
        context={
            "people": people,
            "team_members": TEAM_MEMBERS,
            "seo_title": "Our Team | Belvo Ventures Group",
            "meta_description": "Verified leadership and team profiles at Belvo Ventures Group.",
            "canonical_url": f"{settings.BASE_URL}/team"
        }
    )


def group_events(events):
    """Group by the ISO date (YYYY-MM-DD); anything else is listed as date pending."""
    groups = {"Ongoing": [], "Upcoming": [], "Past": [], "Date pending": []}
    today = date.today()
    for event in events:
        try:
            day = date.fromisoformat(event.date)
        except ValueError:
            groups["Date pending"].append(event)
            continue
        groups["Ongoing" if day == today else "Upcoming" if day > today else "Past"].append(event)
    return groups


@router.get("/events")
def events_page(request: Request, db: Session = Depends(get_db)):
    """Show only event records already entered in the verified achievements register."""
    events = db.query(Achievement).filter(Achievement.type == "event").order_by(Achievement.date.desc()).all()
    return templates.TemplateResponse(
        request=request,
        name="public/events.html",
        context={
            "events": events,
            "event_groups": group_events(events),
            "seo_title": "Events | Belvo Ventures Group",
            "meta_description": "Official event announcements and updates from Belvo Ventures Group.",
            "canonical_url": f"{settings.BASE_URL}/events"
        }
    )

# Current openings — edit this list to update the careers page.
OPENINGS = [
    {"title": "Website Developer",     "team": "Technology",          "count": 10},
    {"title": "Software Developer",    "team": "Technology",          "count": 5},
    {"title": "Social Media Manager",  "team": "Marketing",           "count": 5},
    {"title": "Business Analyst",      "team": "Business",            "count": 5},
    {"title": "Graphic Designer",      "team": "Design",              "count": 3},
    {"title": "Administrative Staff",  "team": "People & Operations", "count": 3},
    {"title": "HR Executive",          "team": "People & Operations", "count": 2},
]

@router.get("/careers")
def careers_page(request: Request, db: Session = Depends(get_db)):
    ventures = db.query(Venture).filter(Venture.is_published == True).order_by(Venture.display_order).all()

    return templates.TemplateResponse(
        request=request,
        name="public/careers.html",
        context={
            "ventures": ventures,
            "openings": OPENINGS,
            "total_openings": sum(o["count"] for o in OPENINGS),
            "seo_title": "Careers & Internships | Belvo Ventures Group",
            "meta_description": "Open positions, careers and structured internship batches at Belvo Ventures Group, Mumbai. Over 1,000 interns trained across technical, design, marketing and business cohorts.",
            "canonical_url": f"{settings.BASE_URL}/careers"
        }
    )

@router.get("/contact")
def contact_page(request: Request, db: Session = Depends(get_db)):
    profiles = db.query(ExternalProfile).all()

    return templates.TemplateResponse(
        request=request,
        name="public/contact.html",
        context={
            "profiles": profiles,
            "seo_title": "Contact & Official Channels | Belvo Ventures Group",
            "meta_description": "Official communication channels and verified profiles for Belvo Ventures Group in Mumbai, India.",
            "canonical_url": f"{settings.BASE_URL}/contact"
        }
    )


@router.get("/privacy")
def privacy_page(request: Request):
    return templates.TemplateResponse(request=request, name="public/privacy.html", context={
        "seo_title": "Privacy & Cookie Policy | Belvo Ventures Group",
        "meta_description": "Learn how this website handles essential storage and optional, consent-based anonymous page-view analytics.",
        "canonical_url": f"{settings.BASE_URL}/privacy"
    })
