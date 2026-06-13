"""B2B Foreign Trade Showcase — Flask Application.

Routes, i18n middleware, data loading, inquiry handling.
"""
import json
import sqlite3
import datetime
from pathlib import Path

import yaml
from flask import (
    Flask, render_template, request,
    redirect, url_for, g, abort,
)
from flask_mail import Mail, Message
from flask_wtf.csrf import CSRFProtect
from config import Config


# ---------------------------------------------------------------------------
# Global data containers (populated at startup)
# ---------------------------------------------------------------------------
_translations: dict = {}
_company: dict = {}
_products: dict = {}


def _load_data():
    """Load YAML data files into globals."""
    global _company, _products
    base = Path(__file__).parent

    with open(base / "data/company.yaml", encoding="utf-8") as f:
        _company = yaml.safe_load(f)
    with open(base / "data/products.yaml", encoding="utf-8") as f:
        _products = yaml.safe_load(f)


def _load_translations():
    """Load all translation JSON files."""
    global _translations
    _translations = {}
    base = Path(__file__).parent / "translations"
    for fp in sorted(base.glob("*.json")):
        lang = fp.stem
        with open(fp, encoding="utf-8") as f:
            _translations[lang] = json.load(f)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _find_product(product_id: str):
    """Return (product_dict, category_dict) or (None, None)."""
    for cat in _products.get("categories", []):
        for p in cat.get("products", []):
            if p["id"] == product_id:
                return p, cat
    return None, None


def _save_inquiry(data: dict):
    """Persist an inquiry to SQLite."""
    db_path = str(Path(__file__).parent / "inquiries.db")
    db = sqlite3.connect(db_path)
    db.execute(
        """CREATE TABLE IF NOT EXISTS inquiries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            company TEXT DEFAULT '',
            email TEXT NOT NULL,
            phone TEXT DEFAULT '',
            product TEXT DEFAULT '',
            message TEXT NOT NULL,
            created_at TEXT NOT NULL
        )"""
    )
    db.execute(
        "INSERT INTO inquiries (name, company, email, phone, product, message, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        (
            data["name"],
            data["company"],
            data["email"],
            data["phone"],
            data["product"],
            data["message"],
            datetime.datetime.now().isoformat(),
        ),
    )
    db.commit()
    db.close()


# ---------------------------------------------------------------------------
# Application factory
# ---------------------------------------------------------------------------
def create_app() -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)

    # Security
    csrf = CSRFProtect(app)

    # Email (initialized once, not per-request)
    mail = Mail(app)

    _load_data()
    _load_translations()

    # ------------------------------------------------------------------
    # Context processor
    # ------------------------------------------------------------------
    @app.context_processor
    def inject_globals():
        lang = getattr(g, "lang", "en")
        t = _translations.get(lang, _translations.get("en", {}))
        return {
            "t": t,
            "lang": lang,
            "company": _company,
            "product_categories": _products.get("categories", []),
            "supported_langs": Config.SUPPORTED_LANGS,
            "is_en": lang == "en",
            "is_zh": lang == "zh",
        }

    # ------------------------------------------------------------------
    # i18n URL middleware
    # ------------------------------------------------------------------
    @app.url_defaults
    def _add_lang(endpoint, values):
        if endpoint == "static":
            return
        values.setdefault("lang", getattr(g, "lang", "en"))

    @app.url_value_preprocessor
    def _pull_lang(endpoint, values):
        if endpoint == "static":
            g.lang = "en"
            return
        if values:
            g.lang = values.get("lang", "en")
        else:
            g.lang = "en"

    # ------------------------------------------------------------------
    # Routes
    # ------------------------------------------------------------------
    @app.route("/")
    def root():
        return redirect(url_for("home", lang="en"))

    @app.route("/<lang>/")
    def home(lang):
        if lang not in Config.SUPPORTED_LANGS:
            return redirect(url_for("home", lang="en"))
        featured = []
        for cat in _products.get("categories", []):
            featured.extend(cat["products"][:2])
        return render_template("index.html", featured=featured)

    @app.route("/<lang>/about")
    def about(lang):
        if lang not in Config.SUPPORTED_LANGS:
            return redirect(url_for("home", lang="en"))
        return render_template("about.html")

    @app.route("/<lang>/products")
    def products(lang):
        if lang not in Config.SUPPORTED_LANGS:
            return redirect(url_for("home", lang="en"))
        return render_template(
            "products.html",
            categories=_products["categories"],
        )

    @app.route("/<lang>/product/<product_id>")
    def product_detail(lang, product_id):
        if lang not in Config.SUPPORTED_LANGS:
            return redirect(url_for("home", lang="en"))
        product, category = _find_product(product_id)
        if product is None:
            abort(404)
        return render_template(
            "product_detail.html",
            product=product,
            category=category,
        )

    @app.route("/<lang>/contact", methods=["GET", "POST"])
    def contact(lang):
        if lang not in Config.SUPPORTED_LANGS:
            return redirect(url_for("home", lang="en"))

        if request.method == "POST":
            inquiry = {
                "name": request.form.get("name", "").strip(),
                "company": request.form.get("company", "").strip(),
                "email": request.form.get("email", "").strip(),
                "phone": request.form.get("phone", "").strip(),
                "product": request.form.get("product", "").strip(),
                "message": request.form.get("message", "").strip(),
            }
            if not inquiry["name"] or not inquiry["email"] or not inquiry["message"]:
                return render_template(
                    "contact.html",
                    selected_product=inquiry["product"],
                    error="Please fill in all required fields.",
                )

            _save_inquiry(inquiry)

            # Try sending email (silently fail if unconfigured)
            try:
                msg = Message(
                    subject=(
                        f"Inquiry from {inquiry['name']}"
                        f" ({inquiry['company'] or 'No company'})"
                    ),
                    recipients=[app.config["INQUIRY_RECIPIENT"]],
                    body=(
                        f"Name: {inquiry['name']}\n"
                        f"Company: {inquiry['company']}\n"
                        f"Email: {inquiry['email']}\n"
                        f"Phone: {inquiry['phone']}\n"
                        f"Product: {inquiry['product']}\n"
                        f"Message:\n{inquiry['message']}"
                    ),
                )
                mail.send(msg)
            except Exception:
                pass

            # PRG: redirect to prevent duplicate submissions on refresh
            return redirect(url_for("contact_thanks", lang=lang))

        selected_product = request.args.get("product", "")
        return render_template("contact.html", selected_product=selected_product)

    @app.route("/<lang>/contact/thanks")
    def contact_thanks(lang):
        if lang not in Config.SUPPORTED_LANGS:
            return redirect(url_for("home", lang="en"))
        return render_template("thanks.html")

    # ------------------------------------------------------------------
    # Error handlers
    # ------------------------------------------------------------------
    @app.errorhandler(404)
    def not_found(e):
        lang = getattr(g, "lang", "en")
        t = _translations.get(lang, _translations.get("en", {}))
        return render_template("404.html", t=t, lang=lang), 404

    return app


# ---------------------------------------------------------------------------
# Entry point (only when run directly, not imported by tests)
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, host="0.0.0.0", port=5000)
