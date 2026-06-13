"""Test Flask route responses."""
import pytest
from app import create_app


@pytest.fixture
def app():
    app = create_app()
    app.config["TESTING"] = True
    app.config["WTF_CSRF_ENABLED"] = False
    return app


@pytest.fixture
def client(app):
    return app.test_client()


class TestRedirection:
    def test_root_redirects_to_en(self, client):
        rv = client.get("/")
        assert rv.status_code == 302
        assert rv.headers["Location"].startswith("/en/")

    def test_invalid_lang_redirects(self, client):
        rv = client.get("/jp/")
        assert rv.status_code == 302


class TestEnglishRoutes:
    def test_home(self, client):
        rv = client.get("/en/")
        assert rv.status_code == 200

    def test_about(self, client):
        rv = client.get("/en/about")
        assert rv.status_code == 200

    def test_products(self, client):
        rv = client.get("/en/products")
        assert rv.status_code == 200

    def test_product_detail_valid(self, client):
        rv = client.get("/en/product/vmc-850")
        assert rv.status_code == 200

    def test_product_detail_not_found(self, client):
        rv = client.get("/en/product/nonexistent")
        assert rv.status_code == 404

    def test_contact_get(self, client):
        rv = client.get("/en/contact")
        assert rv.status_code == 200

    def test_contact_post_valid(self, client):
        rv = client.post("/en/contact", data={
            "name": "John Doe",
            "company": "TestCorp",
            "email": "john@test.com",
            "phone": "1234567890",
            "product": "vmc-850",
            "message": "I am interested in this product.",
        })
        assert rv.status_code == 302
        assert "/en/contact/thanks" in rv.headers["Location"]

    def test_contact_post_missing_fields(self, client):
        rv = client.post("/en/contact", data={
            "name": "",
            "email": "",
            "message": "",
        })
        assert rv.status_code == 200
        body = rv.data.lower()
        assert b"required" in body or b"please fill" in body

    def test_contact_thanks(self, client):
        rv = client.get("/en/contact/thanks")
        assert rv.status_code == 200


class TestChineseRoutes:
    def test_home_zh(self, client):
        rv = client.get("/zh/")
        assert rv.status_code == 200

    def test_about_zh(self, client):
        rv = client.get("/zh/about")
        assert rv.status_code == 200

    def test_products_zh(self, client):
        rv = client.get("/zh/products")
        assert rv.status_code == 200

    def test_product_detail_zh(self, client):
        rv = client.get("/zh/product/vmc-850")
        assert rv.status_code == 200

    def test_contact_zh(self, client):
        rv = client.get("/zh/contact")
        assert rv.status_code == 200

    def test_404_zh(self, client):
        rv = client.get("/zh/nonexistent-page")
        assert rv.status_code == 404
