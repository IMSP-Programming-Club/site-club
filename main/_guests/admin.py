from django.contrib import admin
from .models import GuestProfile
from machina.apps.forum.models import Forum


class GuestProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "member_type", "avatar_style", "created_at", "last_seen")
    list_filter = ("member_type",)
    search_fields = ("user__username",)
    readonly_fields = ("user", "created_at", "last_seen")


admin.site.register(GuestProfile, GuestProfileAdmin)


try:
    admin.site.unregister(Forum)
except admin.sites.NotRegistered:
    pass


class ForumAdmin(admin.ModelAdmin):
    list_display = ("name", "parent", "type", "description", "link")
    list_filter = ("type",)
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}


admin.site.register(Forum, ForumAdmin)
