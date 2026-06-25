from django.contrib import admin

from api.users.models import BlacklistedAccessToken


@admin.register(BlacklistedAccessToken)
class BlacklistedAccessTokenAdmin(admin.ModelAdmin):
    list_display = ("jti", "user", "expires_at", "created_at")
    search_fields = ("jti", "user__username")
