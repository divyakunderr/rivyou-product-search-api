from django.urls import path

from api.products.views import ProductCategoryView, ProductCreateView, ProductDetailView, ProductSearchView


urlpatterns = [
    path("search", ProductSearchView.as_view(), name="product-search"),
    path("category/<str:category>", ProductCategoryView.as_view(), name="product-category"),
    path("<int:pk>", ProductDetailView.as_view(), name="product-detail"),
    path("", ProductCreateView.as_view(), name="product-create"),
]
