from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from interviews.analytics import DashboardView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/", include("accounts.urls")),
    path("api/profiles/", include("profiles.urls")),
    path("api/resumes/", include("resumes.urls")),
    path("api/interviews/", include("interviews.urls")),
    path("api/interviews/", include("answers.urls")),
    path("api/reports/dashboard/", DashboardView.as_view(), name="reports-dashboard"),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
]
