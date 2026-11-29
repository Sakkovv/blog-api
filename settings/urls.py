from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auths/v1/", include("apps.auths.urls")),
    path("api/blog/v1/", include("apps.blog.urls")),
]
# URLs start with
# /api/auths/v1/ or
# /api/blog/v1/ and have no / at the end.