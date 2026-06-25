from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import AccessToken

from api.products.models import Product
from api.products.search import search_products


class ProductSearchRankingTests(TestCase):
    def setUp(self):
        Product.objects.create(
            product_name="USB-C Fast Charger",
            product_description="Fast charging for smartphone devices",
            category="Chargers",
            tags=["fast-charging", "portable", "smartphone"],
        )
        Product.objects.create(
            product_name="iPhone 15 Pro",
            product_description="High-performance flagship device",
            category="Smartphones",
            tags=["5g", "camera", "performance"],
        )
        Product.objects.create(
            product_name="Clear Back Cover",
            product_description="Protective phone case",
            category="Back Covers",
            tags=["durable", "smartphone"],
        )

    def test_smartphone_category_results_rank_before_marketing_tags(self):
        results = search_products("smartphone")

        self.assertEqual(results[0].product.category, "Smartphones")
        self.assertEqual(results[0].tier, 1)
        self.assertTrue(all(item.tier == 1 for item in results[:1]))
        self.assertTrue(any(item.product.category == "Chargers" and item.tier == 2 for item in results))

    def test_partial_query_matches_smartphone_category(self):
        results = search_products("phone")

        self.assertEqual(results[0].product.category, "Smartphones")
        self.assertEqual(results[0].reason, "Category match")


class ProductAPITests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="searcher",
            email="searcher@example.com",
            password="StrongPass123",
        )
        self.client = APIClient()
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {AccessToken.for_user(self.user)}")
        Product.objects.create(
            product_name="Samsung Galaxy S24",
            product_description="Powerful smartphone for productivity",
            category="Smartphones",
            tags=["5g", "camera"],
        )

    def test_search_requires_query(self):
        response = self.client.get("/api/products/search")

        self.assertEqual(response.status_code, 400)

    def test_search_returns_rank_metadata(self):
        response = self.client.get("/api/products/search?q=smartphone")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["total_results"], 1)
        self.assertEqual(response.data["results"][0]["rank_reason"], "Category match")
