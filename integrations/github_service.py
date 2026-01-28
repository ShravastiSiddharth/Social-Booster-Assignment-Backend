"""
GitHub API Integration Service
Fetches user commits, repositories, and contribution data
"""
import requests
from datetime import datetime, timedelta
from django.conf import settings
import logging

logger = logging.getLogger(__name__)


class GitHubService:
    """Service to interact with GitHub API"""
    
    BASE_URL = "https://api.github.com"
    
    def __init__(self, github_token=None):
        """
        Initialize GitHub service
        Args:
            github_token: Optional personal access token for higher rate limits
        """
        self.token = github_token or getattr(settings, 'GITHUB_API_TOKEN', None)
        self.headers = {
            'Accept': 'application/vnd.github.v3+json',
        }
        if self.token:
            self.headers['Authorization'] = f'token {self.token}'
    
    def get_user_info(self, username):
        """
        Get GitHub user information
        Args:
            username: GitHub username
        Returns:
            dict: User information
        """
        try:
            url = f"{self.BASE_URL}/users/{username}"
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            return {
                'success': True,
                'data': response.json()
            }
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching GitHub user info: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_user_repos(self, username, sort='updated', per_page=30):
        """
        Get user's repositories
        Args:
            username: GitHub username
            sort: Sort by 'created', 'updated', 'pushed', 'full_name'
            per_page: Number of repos per page
        Returns:
            dict: List of repositories
        """
        try:
            url = f"{self.BASE_URL}/users/{username}/repos"
            params = {
                'sort': sort,
                'per_page': per_page,
                'type': 'all'
            }
            response = requests.get(url, headers=self.headers, params=params, timeout=10)
            response.raise_for_status()
            return {
                'success': True,
                'data': response.json()
            }
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching GitHub repos: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_user_events(self, username, per_page=100):
        """
        Get user's recent events (commits, PRs, issues, etc.)
        Args:
            username: GitHub username
            per_page: Number of events per page (max 100)
        Returns:
            dict: List of events
        """
        try:
            url = f"{self.BASE_URL}/users/{username}/events"
            params = {'per_page': min(per_page, 100)}
            response = requests.get(url, headers=self.headers, params=params, timeout=10)
            response.raise_for_status()
            return {
                'success': True,
                'data': response.json()
            }
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching GitHub events: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_commit_activity(self, username, days=365):
        """
        Get commit activity for the user over a specified period
        Args:
            username: GitHub username
            days: Number of days to look back (default: 365 for one year)
        Returns:
            dict: Commit activity statistics
        """
        try:
            events_result = self.get_user_events(username, per_page=100)
            
            if not events_result['success']:
                return events_result
            
            events = events_result['data']
            
            since_date = datetime.now() - timedelta(days=days)
            commits_by_date = {}
            total_commits = 0
            repos_contributed = set()
            
            for event in events:
                if event['type'] == 'PushEvent':
                    event_date = datetime.strptime(event['created_at'], '%Y-%m-%dT%H:%M:%SZ')
                    
                    if event_date >= since_date:
                        date_key = event_date.strftime('%Y-%m-%d')
                        commits_count = len(event['payload'].get('commits', []))
                        
                        if date_key in commits_by_date:
                            commits_by_date[date_key] += commits_count
                        else:
                            commits_by_date[date_key] = commits_count
                        
                        total_commits += commits_count
                        repos_contributed.add(event['repo']['name'])
            
            user_info = self.get_user_info(username)
            
            return {
                'success': True,
                'data': {
                    'username': username,
                    'total_commits': total_commits,
                    'repos_contributed': len(repos_contributed),
                    'commits_by_date': commits_by_date,
                    'period_days': days,
                    'public_repos': user_info['data'].get('public_repos', 0) if user_info['success'] else 0,
                    'followers': user_info['data'].get('followers', 0) if user_info['success'] else 0,
                    'following': user_info['data'].get('following', 0) if user_info['success'] else 0,
                }
            }
        except Exception as e:
            logger.error(f"Error calculating commit activity: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_yearly_contribution_stats(self, username):
        """
        Get comprehensive yearly contribution statistics
        Args:
            username: GitHub username
        Returns:
            dict: Yearly statistics including commits, PRs, issues, etc.
        """
        try:
            events_result = self.get_user_events(username, per_page=100)
            
            if not events_result['success']:
                return events_result
            
            events = events_result['data']
            
            stats = {
                'commits': 0,
                'pull_requests': 0,
                'issues': 0,
                'reviews': 0,
                'repos_contributed': set(),
                'languages': set(),
            }
            
            for event in events:
                event_type = event['type']
                
                if event_type == 'PushEvent':
                    stats['commits'] += len(event['payload'].get('commits', []))
                    stats['repos_contributed'].add(event['repo']['name'])
                elif event_type == 'PullRequestEvent':
                    stats['pull_requests'] += 1
                elif event_type == 'IssuesEvent':
                    stats['issues'] += 1
                elif event_type == 'PullRequestReviewEvent':
                    stats['reviews'] += 1
            
            # Get repos to find languages
            repos_result = self.get_user_repos(username, per_page=30)
            if repos_result['success']:
                for repo in repos_result['data']:
                    if repo.get('language'):
                        stats['languages'].add(repo['language'])
            
            return {
                'success': True,
                'data': {
                    'username': username,
                    'total_commits': stats['commits'],
                    'total_pull_requests': stats['pull_requests'],
                    'total_issues': stats['issues'],
                    'total_reviews': stats['reviews'],
                    'repos_contributed': len(stats['repos_contributed']),
                    'languages_used': list(stats['languages']),
                }
            }
        except Exception as e:
            logger.error(f"Error getting yearly stats: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }

    def get_repo_commit_count(self, owner, repo_name, username):
        """
        Get commit count for a specific repo and user using the author filter
        Args:
            owner: Repository owner
            repo_name: Repository name
            username: GitHub username (author)
        Returns:
            dict: Commit count
        """
        try:
            url = f"{self.BASE_URL}/repos/{owner}/{repo_name}/commits"
            params = {
                'author': username,
                'per_page': 1  # We only need headers for count
            }
            
            response = requests.get(url, headers=self.headers, params=params, timeout=10)
            
            if response.status_code == 200:
                if 'Link' in response.headers:
                    links = response.headers['Link'].split(',')
                    for link in links:
                        if 'rel="last"' in link:
                            last_url = link.split(';')[0].strip('<>')
                            import urllib.parse
                            parsed = urllib.parse.urlparse(last_url)
                            query_params = urllib.parse.parse_qs(parsed.query)
                            if 'page' in query_params:
                                return {'success': True, 'count': int(query_params['page'][0])}
                
                data = response.json()
                return {'success': True, 'count': len(data)}
                
            elif response.status_code == 404:
                return {'success': True, 'count': 0}
            elif response.status_code == 409:
                return {'success': True, 'count': 0}
                
            response.raise_for_status()
            
        except Exception as e:
            logger.error(f"Error fetching repo commit count: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'count': 0
            }
