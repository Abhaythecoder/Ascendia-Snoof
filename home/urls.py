from django.urls import path
from . import views
from django.contrib.auth.views import LoginView, LogoutView
from .views import ProjectUpdateView, ProjectDeleteView, IssueUpdateView


urlpatterns = [
    # The root URL now points to your new index view for redirection
    path('', views.index_view, name='index'),
    
    # A new, separate path for the actual landing page
    path('landing/', views.landing, name='landing'),

    # Authentication URLs
    path('login/', LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('register/', views.register, name='register'),
    path('logout/', LogoutView.as_view(), name='logout_user'),
    
    # Your project and issue URLs
    path('projects/', views.project_list, name='project_list'),
    path('project/<int:pk>/', views.project_detail, name='project_detail'),
    path('issue/<int:pk>/', views.issue_detail, name='issue_detail'),
    path('project/<int:pk>/new_issue/', views.create_issue, name='create_issue'),
    path('project/new/', views.create_project, name='create_project'),
    path('issue/<int:issue_id>/toggle/', views.toggle_issue, name='toggle_issue'),
    path('issue/<int:issue_id>/delete/', views.delete_issue, name='delete_issue'),
    path('project/<int:pk>/edit/', ProjectUpdateView.as_view(), name='edit_project'),
    path('project/<int:pk>/delete/', ProjectDeleteView.as_view(), name='delete_project'),
    path('issue/<int:pk>/edit/', IssueUpdateView.as_view(), name='edit_issue'),
     path('comment/<int:pk>/delete/', views.delete_comment, name='delete_comment'),
]