from rest_framework import serializers

from api.products.models import Product


class ProductSerializer(serializers.ModelSerializer):
    description = serializers.CharField(source="product_description", required=False)

    class Meta:
        model = Product
        fields = ["id", "product_name", "description", "category", "tags"]

    def create(self, validated_data):
        return Product.objects.create(**validated_data)


class ProductSearchResultSerializer(serializers.ModelSerializer):
    description = serializers.CharField(source="product_description")
    relevance_score = serializers.FloatField()
    rank_reason = serializers.CharField()

    class Meta:
        model = Product
        fields = [
            "id",
            "product_name",
            "description",
            "category",
            "tags",
            "relevance_score",
            "rank_reason",
        ]
