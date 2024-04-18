from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.shortcuts import redirect
from django.urls import include, path
from drf_yasg import openapi
from drf_yasg.views import get_schema_view
from rest_framework import permissions

schema_view = get_schema_view(
    openapi.Info(
        title="Qbetpro API",
        default_version="v1",
        description="REST API For Qbetpro",
        terms_of_service="https://www.google.com/policies/terms/",
        contact=openapi.Contact(email="jordanoswork2021@gmail.com"),
        license=openapi.License(name="BSD License"),
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)

if settings.SUB_DOMAIN_ROUTING:
    API_PATH = "api/v1"
else:
    API_PATH = "api/v1/<str:schema_name>"


urlpatterns = [
    path("", include("django_prometheus.urls")),
    path("admin/", admin.site.urls),
    path(
        f"{API_PATH}/",
        schema_view.with_ui("swagger", cache_timeout=0),
        name="schema-swagger-ui",
    ),
    path(
        f"{API_PATH}/redoc/",
        schema_view.with_ui("redoc", cache_timeout=0),
        name="schema-redoc",
    ),
    path(f"{API_PATH}/auth/", include("auths.urls"), name="auth"),
    path(f"{API_PATH}/users/", include("users.urls"), name="users"),
    path(f"{API_PATH}/tenants/", include("tenants.urls"), name="tenants"),
]

docs = [
    path("", lambda request: redirect(f"{API_PATH}/")),
    path(
        f"{API_PATH}/",
        schema_view.with_ui("swagger", cache_timeout=0),
        name="schema-swagger-ui",
    ),
    path(
        f"{API_PATH}/redoc/",
        schema_view.with_ui("redoc", cache_timeout=0),
        name="schema-redoc",
    ),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += docs
    urlpatterns += [path("silk/", include("silk.urls", namespace="silk"))]
