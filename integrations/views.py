"""
GitHub Integration API Views
"""
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, AllowAny
from .github_service import GitHubService
from .serializers import GitHubUsernameSerializer
import logging

logger = logging.getLogger(__name__)


class GitHubUserInfoView(APIView):
    """Get GitHub user information"""
    permission_classes = [AllowAny]
    
    def get(self, request):
        """
        Get GitHub user info
        Query params:
            - username: GitHub username (required)
        """
        username = request.query_params.get('username')
        
        if not username:
            return Response(
                {'error': 'Username parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        github_service = GitHubService()
        result = github_service.get_user_info(username)
        
        if result['success']:
            return Response(result['data'], status=status.HTTP_200_OK)
        else:
            return Response(
                {'error': result.get('error', 'Failed to fetch user info')},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class GitHubReposView(APIView):
    """Get GitHub user repositories"""
    permission_classes = [AllowAny]
    
    def get(self, request):
        """
        Get user's repositories
        Query params:
            - username: GitHub username (required)
            - sort: Sort by (created, updated, pushed, full_name) - default: updated
            - per_page: Number of repos (default: 30, max: 100)
        """
        username = request.query_params.get('username')
        sort = request.query_params.get('sort', 'updated')
        per_page = int(request.query_params.get('per_page', 30))
        
        if not username:
            return Response(
                {'error': 'Username parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        github_service = GitHubService()
        result = github_service.get_user_repos(username, sort=sort, per_page=min(per_page, 100))
        
        if result['success']:
            return Response(result['data'], status=status.HTTP_200_OK)
        else:
            return Response(
                {'error': result.get('error', 'Failed to fetch repositories')},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class GitHubCommitActivityView(APIView):
    """Get GitHub commit activity over a period"""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """
        Get commit activity
        Query params:
            - username: GitHub username (required)
            - days: Number of days to look back (default: 365)
        """
        username = request.query_params.get('username')
        days = int(request.query_params.get('days', 365))
        
        if not username:
            return Response(
                {'error': 'Username parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        github_service = GitHubService()
        result = github_service.get_commit_activity(username, days=days)
        
        if result['success']:
            return Response(result['data'], status=status.HTTP_200_OK)
        else:
            return Response(
                {'error': result.get('error', 'Failed to fetch commit activity')},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class GitHubYearlyStatsView(APIView):
    """Get comprehensive yearly GitHub statistics"""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """
        Get yearly contribution statistics
        Query params:
            - username: GitHub username (required)
        """
        username = request.query_params.get('username')
        
        if not username:
            return Response(
                {'error': 'Username parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        github_service = GitHubService()
        result = github_service.get_yearly_contribution_stats(username)
        
        if result['success']:
            return Response(result['data'], status=status.HTTP_200_OK)
        else:
            return Response(
                {'error': result.get('error', 'Failed to fetch yearly statistics')},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
            return Response(
                {'error': result.get('error', 'Failed to fetch yearly statistics')},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class GitHubRepoCommitCountView(APIView):
    """Get commit count for a specific repository"""
    permission_classes = [AllowAny]
    
    def get(self, request):
        """
        Get commit count for a repo
        Query params:
            - username: GitHub username (author)
            - owner: Repository owner
            - repo: Repository name
        """
        username = request.query_params.get('username')
        owner = request.query_params.get('owner')
        repo = request.query_params.get('repo')
        
        if not all([username, owner, repo]):
            return Response(
                {'error': 'username, owner, and repo parameters are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        github_service = GitHubService()
        result = github_service.get_repo_commit_count(owner, repo, username)
        
        if result['success']:
            return Response(result, status=status.HTTP_200_OK)
        else:
            return Response({'success': False, 'count': 0}, status=status.HTTP_200_OK)
