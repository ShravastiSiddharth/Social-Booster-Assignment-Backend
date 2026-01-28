"""
Serializers for GitHub Integration
"""
from rest_framework import serializers


class GitHubUsernameSerializer(serializers.Serializer):
    """Serializer for GitHub username validation"""
    username = serializers.CharField(
        max_length=39,  # GitHub username max length
        min_length=1,
        required=True,
        help_text="GitHub username"
    )
    
    def validate_username(self, value):
        """Validate GitHub username format"""
        # GitHub usernames can only contain alphanumeric characters and hyphens
        # Cannot start or end with a hyphen
        if value.startswith('-') or value.endswith('-'):
            raise serializers.ValidationError(
                "GitHub username cannot start or end with a hyphen"
            )
        
        # Check for valid characters
        if not all(c.isalnum() or c == '-' for c in value):
            raise serializers.ValidationError(
                "GitHub username can only contain alphanumeric characters and hyphens"
            )
        
        return value


class GitHubRepoQuerySerializer(serializers.Serializer):
    """Serializer for repository query parameters"""
    username = serializers.CharField(required=True)
    sort = serializers.ChoiceField(
        choices=['created', 'updated', 'pushed', 'full_name'],
        default='updated',
        required=False
    )
    per_page = serializers.IntegerField(
        min_value=1,
        max_value=100,
        default=30,
        required=False
    )


class GitHubCommitActivitySerializer(serializers.Serializer):
    """Serializer for commit activity query parameters"""
    username = serializers.CharField(required=True)
    days = serializers.IntegerField(
        min_value=1,
        max_value=365,
        default=365,
        required=False,
        help_text="Number of days to look back"
    )
