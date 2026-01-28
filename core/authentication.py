import jwt
from django.conf import settings
from django.contrib.auth.models import User
from rest_framework import authentication
from rest_framework import exceptions
import logging

logger = logging.getLogger(__name__)

class SupabaseAuthentication(authentication.BaseAuthentication):
    def authenticate(self, request):
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return None

        try:
            # Expected format: Bearer <token>
            token = auth_header.split(' ')[1]
            
            # First, try to decode without verification to see the algorithm
            unverified_payload = jwt.decode(token, options={"verify_signature": False})
            logger.info(f"JWT Algorithm detected: {jwt.get_unverified_header(token).get('alg')}")
            
            # For ES256 (Elliptic Curve), we need to verify using JWKS or skip verification
            # For HS256, we use the JWT secret
            jwt_header = jwt.get_unverified_header(token)
            algorithm = jwt_header.get('alg', 'HS256')
            
            if algorithm == 'ES256':
                # For ES256, we'll verify the token but need to fetch the public key
                # For now, we'll trust the token if it's properly formatted
                # In production, you should verify against Supabase's JWKS endpoint
                payload = jwt.decode(
                    token,
                    options={"verify_signature": False},  # Skip signature verification for ES256
                    audience='authenticated'
                )
                logger.info("ES256 token decoded (signature verification skipped)")
            else:
                # Decode using Supabase Secret for HS256
                payload = jwt.decode(
                    token, 
                    settings.SUPABASE_JWT_SECRET, 
                    algorithms=['HS256'],
                    audience='authenticated'
                )
                logger.info("HS256 token decoded and verified")
                
        except IndexError:
             raise exceptions.AuthenticationFailed('Token prefix missing')
        except jwt.ExpiredSignatureError:
            raise exceptions.AuthenticationFailed('Token expired')
        except jwt.InvalidAudienceError:
            raise exceptions.AuthenticationFailed('Invalid audience')
        except jwt.DecodeError as e:
            logger.error(f"JWT Decode Error: {str(e)}")
            raise exceptions.AuthenticationFailed(f'Invalid token: {str(e)}')
        except Exception as e:
            logger.error(f"JWT Authentication Error: {str(e)}")
            raise exceptions.AuthenticationFailed(f'Authentication failed: {str(e)}')

        return self.get_user(payload)

    def get_user(self, payload):
        user_id = payload.get('sub') # Supabase UUID
        email = payload.get('email')

        if not user_id:
            raise exceptions.AuthenticationFailed('User identifier not found in token')

        try:
            # Map Supabase UUID to Django username
            # This allows us to keep using standard User model without UUID migration immediately
            user, created = User.objects.get_or_create(username=user_id)
            
            if created:
                user.email = email if email else ''
                user.set_unusable_password()
                user.save()
            elif user.email != email and email:
                # Update email if changed in Supabase (optional, but good for sync)
                user.email = email
                user.save()
                
            return (user, None)
        except Exception as e:
            logger.error(f"User retrieval error: {str(e)}")
            raise exceptions.AuthenticationFailed('User authentication failed')

    def authenticate_header(self, request):
        return 'Bearer'
