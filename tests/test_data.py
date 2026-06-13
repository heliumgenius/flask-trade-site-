"""Test data loading integrity."""
import pytest
from app import create_app


@pytest.fixture(scope="module")
def app_data():
    """Single app instance for data tests."""
    app = create_app()
    app.config["TESTING"] = True
    return app


@pytest.fixture(scope="module")
def ctx(app_data):
    """Push app context so globals are populated."""
    with app_data.app_context():
        from app import _company, _products, _translations
        yield {"company": _company, "products": _products, "translations": _translations}


class TestCompanyData:
    def test_company_has_required_keys(self, ctx):
        company = ctx["company"]
        assert "name_zh" in company
        assert "name_en" in company
        assert "about_zh" in company
        assert "about_en" in company
        assert "contact" in company

    def test_company_features_count(self, ctx):
        company = ctx["company"]
        assert len(company.get("features", [])) >= 3

    def test_company_contact_has_fields(self, ctx):
        c = ctx["company"]["contact"]
        assert "email" in c
        assert "phone" in c
        assert "address_zh" in c
        assert "address_en" in c


class TestProductsData:
    def test_has_categories(self, ctx):
        products = ctx["products"]
        assert "categories" in products
        assert len(products["categories"]) >= 2

    def test_every_category_has_products(self, ctx):
        products = ctx["products"]
        for cat in products["categories"]:
            assert len(cat.get("products", [])) >= 1

    def test_total_products_at_least_10(self, ctx):
        products = ctx["products"]
        total = sum(
            len(cat.get("products", []))
            for cat in products["categories"]
        )
        assert total >= 10

    def test_every_product_has_required_fields(self, ctx):
        products = ctx["products"]
        for cat in products["categories"]:
            for p in cat["products"]:
                assert "id" in p
                assert "name_zh" in p
                assert "name_en" in p
                assert "image" in p
                assert "specs_zh" in p
                assert "specs_en" in p
                assert "desc_zh" in p
                assert "desc_en" in p

    def test_product_ids_are_unique(self, ctx):
        products = ctx["products"]
        ids = []
        for cat in products["categories"]:
            for p in cat["products"]:
                ids.append(p["id"])
        assert len(ids) == len(set(ids))


class TestTranslations:
    def test_all_languages_have_key_set(self, ctx):
        trans = ctx["translations"]
        en_keys = set(trans.get("en", {}).keys())
        zh_keys = set(trans.get("zh", {}).keys())
        assert en_keys == zh_keys, (
            f"Missing in zh: {en_keys - zh_keys}, "
            f"Missing in en: {zh_keys - en_keys}"
        )

    def test_supported_languages_exist(self, ctx):
        trans = ctx["translations"]
        assert "en" in trans
        assert "zh" in trans
