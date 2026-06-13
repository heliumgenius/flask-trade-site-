# flask-trade-site

Bilingual (zh/en) B2B foreign trade showcase website — CNC machinery product catalog with inquiry system.

**https://github.com/heliumgenius/flask-trade-site**

---

## Quick Start

```bash
pip install -r requirements.txt
python app.py
# → http://localhost:5000 (auto-redirects to /en/)
```

## Stack

| Layer | Tech |
|-------|------|
| Backend | Flask 3.1 + Jinja2 |
| Security | Flask-WTF (CSRF) |
| Email | Flask-Mail |
| Data | YAML (products/company), SQLite (inquiries), JSON (i18n) |
| Frontend | Bootstrap 5.3 + Bootstrap Icons + custom CSS/JS |
| Tests | pytest — 27 tests, 100% pass |
| i18n | 中文 / English (URL-prefix switching) |

## Project Structure

```
├── app.py                  # Routes, i18n middleware, CSRF, email
├── config.py               # Env-based configuration
├── data/
│   ├── company.yaml        # Company profile (zh/en)
│   └── products.yaml       # 3 categories, 12 products (zh/en)
├── translations/
│   ├── en.json             # English UI strings
│   └── zh.json             # Chinese UI strings
├── templates/
│   ├── base.html           # Navbar + footer + lang switcher
│   ├── index.html          # Hero + features + products + CTA
│   ├── about.html          # Company story
│   ├── products.html       # Product catalog by category
│   ├── product_detail.html # Breadcrumb + specs table + inquiry CTA
│   ├── contact.html        # Inquiry form (CSRF) + company sidebar
│   ├── thanks.html         # Post-submit confirmation
│   └── 404.html            # Custom error page
├── static/
│   ├── css/style.css       # Design tokens, animations, responsive
│   └── js/main.js          # Image fallback, nav highlight, smooth scroll
└── tests/
    ├── test_data.py        # 10 data integrity tests
    └── test_routes.py      # 17 route response tests
```

## Routes

| URL | Page |
|-----|------|
| `/` | Redirect → `/en/` |
| `/<lang>/` | Home (hero + features + featured products) |
| `/<lang>/about` | About us |
| `/<lang>/products` | Product catalog grouped by category |
| `/<lang>/product/<id>` | Product detail (specs, description, inquiry CTA) |
| `/<lang>/contact` | Inquiry form (GET/POST) |
| `/<lang>/contact/thanks` | Post-submission thanks page |

## Testing

```bash
pytest tests/ -v          # 27 tests
pytest tests/ --cov=app   # with coverage
```

## Environment

Copy `.env.template` to `.env` and fill in:

| Variable | Purpose |
|----------|---------|
| `SECRET_KEY` | Flask secret (required for CSRF) |
| `MAIL_SERVER` | SMTP server |
| `MAIL_USERNAME` / `MAIL_PASSWORD` | Email credentials |
| `INQUIRY_RECIPIENT` | Where inquiries are emailed |

Email is optional — unconfigured Mail silently falls through. Inquiries always persist to SQLite.

## Adding Products

Edit `data/products.yaml` — add an entry under the desired category, then drop the product image into `static/images/products/`. Images use a JS fallback so missing files won't break the layout.

## Known Limitations

- No admin panel (by design — asset showcase, not CMS)
- No user auth, cart, or payments
- Product images are placeholders (`.jpg` names point to empty dir)
- Best with ≤100 products (YAML scales comfortably)
