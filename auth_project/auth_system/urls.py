from django.urls import path

from . import views

urlpatterns = [
    path("register/", views.register_view, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("profile/", views.profile_view, name="profile"),
    path("delete-account/", views.delete_account_view, name="delete-account"),

    path("projects/", views.project_list_view, name="project-list"),
    path("projects/secret/", views.secret_project_view, name="secret-project"),
    path("reports/", views.report_list_view, name="report-list"),

    path(
        "admin/roles/",
        views.RoleListView.as_view(),
        name="role-list"
        ),
    path(
        "admin/roles/<int:pk>/",
        views.RoleDetailView.as_view(),
        name="role-detail"
        ),
    path(
        "admin/permissions/",
        views.PermissionListView.as_view(),
        name="permission-list"
        ),
    path(
        "admin/user-roles/",
        views.UserRoleListView.as_view(),
        name="user-role-list"
        ),
]
