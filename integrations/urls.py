"""
URL Configuration for GitHub Integration
"""
from django.urls import path
from .views import (
    GitHubUserInfoView,
    GitHubReposView,
    GitHubCommitActivityView,
    GitHubYearlyStatsView,
    GitHubRepoCommitCountView,
)

app_name = 'integrations'

urlpatterns = [
    # GitHub Integration Endpoints
    path('github/user/', GitHubUserInfoView.as_view(), name='github-user-info'),
    path('github/repos/', GitHubReposView.as_view(), name='github-repos'),
    path('github/commits/', GitHubCommitActivityView.as_view(), name='github-commits'),
    path('github/stats/', GitHubYearlyStatsView.as_view(), name='github-yearly-stats'),
    path('github/repo-commits/', GitHubRepoCommitCountView.as_view(), name='github-repo-commits'),
]
