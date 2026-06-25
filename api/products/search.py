from dataclasses import dataclass
from difflib import SequenceMatcher

from django.db.models import Q

from api.products.models import Product


CATEGORY_ALIASES = {
    "phone": "smartphones",
    "phones": "smartphones",
    "smartphone": "smartphones",
    "smartphones": "smartphones",
    "charger": "chargers",
    "chargers": "chargers",
    "cover": "back covers",
    "covers": "back covers",
    "backcover": "back covers",
    "backcovers": "back covers",
    "back cover": "back covers",
    "back covers": "back covers",
}


@dataclass(frozen=True)
class RankedProduct:
    product: Product
    tier: int
    score: float
    reason: str
    tag_matches: int = 0
    exact_tag_matches: int = 0


def normalize(value):
    return " ".join(str(value or "").strip().lower().replace("-", " ").split())


def compact(value):
    return normalize(value).replace(" ", "")


def resolve_category_query(query):
    normalized = normalize(query)
    compacted = compact(query)
    if normalized in CATEGORY_ALIASES:
        return CATEGORY_ALIASES[normalized]
    if compacted in CATEGORY_ALIASES:
        return CATEGORY_ALIASES[compacted]
    return normalized


def tag_quality(query, tags):
    normalized_query = normalize(query)
    compact_query = compact(query)
    exact = 0
    partial = 0
    fuzzy = 0

    for tag in tags or []:
        normalized_tag = normalize(tag)
        compact_tag = compact(tag)
        if normalized_tag == normalized_query or compact_tag == compact_query:
            exact += 1
        elif normalized_query in normalized_tag or compact_query in compact_tag:
            partial += 1
        elif SequenceMatcher(None, compact_query, compact_tag).ratio() >= 0.86:
            fuzzy += 1

    return exact, partial, fuzzy


def rank_product(product, query):
    normalized_query = normalize(query)
    compact_query = compact(query)
    category_query = resolve_category_query(query)
    category = normalize(product.category)
    category_compact = compact(product.category)
    exact_tags, partial_tags, fuzzy_tags = tag_quality(query, product.tags)
    tag_matches = exact_tags + partial_tags + fuzzy_tags

    if category == category_query or category_query in category or compact_query in category_compact:
        score = min(1.0, 0.9 + (tag_matches * 0.01))
        return RankedProduct(product, 1, round(score, 2), "Category match", tag_matches, exact_tags)

    if tag_matches:
        quality_bonus = (exact_tags * 0.05) + (partial_tags * 0.03) + (fuzzy_tags * 0.02)
        score = min(0.75, 0.55 + quality_bonus)
        matched_tags = [
            tag
            for tag in product.tags
            if compact_query in compact(tag)
            or compact(tag) in compact_query
            or SequenceMatcher(None, compact_query, compact(tag)).ratio() >= 0.86
        ]
        tag_label = matched_tags[0] if matched_tags else query
        return RankedProduct(product, 2, round(score, 2), f"Tag match ({tag_label})", tag_matches, exact_tags)

    haystack = f"{product.product_name} {product.product_description}"
    normalized_haystack = normalize(haystack)
    compact_haystack = compact(haystack)
    if normalized_query in normalized_haystack or compact_query in compact_haystack:
        return RankedProduct(product, 3, 0.35, "Name or description match")

    return None


def search_products(query, category_filter=None):
    queryset = Product.objects.all()
    if category_filter:
        queryset = queryset.filter(category__iexact=category_filter.strip())

    # Database prefilter keeps the endpoint efficient while ranking still handles aliases,
    # fuzzy tag matches, and final tier ordering in Python.
    category_query = resolve_category_query(query)
    queryset = queryset.filter(
        Q(category__icontains=query)
        | Q(category__icontains=category_query)
        | Q(product_name__icontains=query)
        | Q(product_description__icontains=query)
        | Q(tags__icontains=query)
    )

    ranked = []
    for product in queryset:
        result = rank_product(product, query)
        if result:
            ranked.append(result)

    ranked.sort(
        key=lambda item: (
            item.tier,
            -item.score,
            -item.exact_tag_matches,
            -item.tag_matches,
            item.product.id,
        )
    )
    return ranked
