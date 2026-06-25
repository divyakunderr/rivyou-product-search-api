from django.shortcuts import get_object_or_404
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from api.products.models import Product
from api.products.search import search_products
from api.products.serializers import ProductSearchResultSerializer, ProductSerializer


class ProductSearchView(APIView):
    def get(self, request):
        query = request.query_params.get("q", "").strip()
        if not query:
            return Response({"detail": "Query parameter 'q' is required."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            limit = int(request.query_params.get("limit", 20))
            offset = int(request.query_params.get("offset", 0))
        except ValueError:
            return Response({"detail": "limit and offset must be integers."}, status=status.HTTP_400_BAD_REQUEST)

        limit = min(max(limit, 1), 100)
        offset = max(offset, 0)
        ranked = search_products(query=query, category_filter=request.query_params.get("category_filter"))
        page = ranked[offset : offset + limit]

        serialized_results = []
        for result in page:
            product = result.product
            product.relevance_score = result.score
            product.rank_reason = result.reason
            serialized_results.append(ProductSearchResultSerializer(product).data)

        return Response(
            {
                "query": query,
                "total_results": len(ranked),
                "limit": limit,
                "offset": offset,
                "results": serialized_results,
            }
        )


class ProductDetailView(APIView):
    def get(self, request, pk):
        product = get_object_or_404(Product, pk=pk)
        return Response(ProductSerializer(product).data)


class ProductCategoryView(APIView):
    def get(self, request, category):
        products = Product.objects.filter(category__iexact=category).order_by("id")
        return Response(ProductSerializer(products, many=True).data)


class ProductCreateView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def post(self, request):
        serializer = ProductSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        product = serializer.save()
        return Response(ProductSerializer(product).data, status=status.HTTP_201_CREATED)
