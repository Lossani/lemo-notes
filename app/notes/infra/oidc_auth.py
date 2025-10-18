"""OIDC authentication adapter.

This module provides OIDC authentication integration using Authlib
for Keycloak and other OIDC providers.
"""

import uuid
from typing import Any

from app.notes.domain import TenantId

try:
    from authlib.integrations.starlette_client import OAuth
    from authlib.jose import jwt
    AUTHLIB_AVAILABLE = True
except ImportError:
    AUTHLIB_AVAILABLE = False
    OAuth = None
    jwt = None


class OIDCConfig:
    """OIDC configuration container."""
    
    def __init__(
        self,
        server_url: str,
        client_id: str,
        client_secret: str,
        realm: str = "master",
        algorithm: str = "RS256"
    ) -> None:
        self.server_url = server_url
        self.client_id = client_id
        self.client_secret = client_secret
        self.realm = realm
        self.algorithm = algorithm
        
        # Construct URLs
        self.issuer = f"{server_url}/realms/{realm}"
        self.authorization_url = f"{self.issuer}/protocol/openid-connect/auth"
        self.token_url = f"{self.issuer}/protocol/openid-connect/token"
        self.userinfo_url = f"{self.issuer}/protocol/openid-connect/userinfo"
        self.jwks_url = f"{self.issuer}/protocol/openid-connect/certs"


class TokenInfo:
    """Container for decoded token information."""
    
    def __init__(self, payload: dict[str, Any]) -> None:
        self.payload = payload
    
    @property
    def subject(self) -> str:
        """Get the subject (user ID) from the token."""
        return self.payload.get("sub", "")
    
    @property
    def username(self) -> str:
        """Get the username from the token."""
        return self.payload.get("preferred_username", "")
    
    @property
    def email(self) -> str:
        """Get the email from the token."""
        return self.payload.get("email", "")
    
    @property
    def tenant_id(self) -> TenantId:
        """Get the tenant ID from the token (using subject as tenant ID for simplicity)."""
        return TenantId.from_string(self.subject)
    
    @property
    def roles(self) -> list[str]:
        """Get user roles from the token."""
        realm_access = self.payload.get("realm_access", {})
        return realm_access.get("roles", [])
    
    def has_role(self, role: str) -> bool:
        """Check if user has a specific role."""
        return role in self.roles


class OIDCAuthService:
    """OIDC authentication service using Authlib."""
    
    def __init__(self, config: OIDCConfig) -> None:
        if not AUTHLIB_AVAILABLE:
            raise ImportError("authlib package is required for OIDCAuthService")
        
        self._config = config
        self._oauth = OAuth()
        
        # Register the OIDC client
        self._oauth.register(
            name="keycloak",
            client_id=config.client_id,
            client_secret=config.client_secret,
            server_metadata_url=f"{config.issuer}/.well-known/openid_configuration",
            client_kwargs={
                "scope": "openid email profile"
            }
        )
    
    async def verify_token(self, token: str) -> TokenInfo:
        """Verify and decode an OIDC token.
        
        Args:
            token: JWT token to verify
            
        Returns:
            TokenInfo containing decoded token data
            
        Raises:
            Exception: If token verification fails
        """
        try:
            # Get JWKS for token verification
            jwks = await self._get_jwks()
            
            # Verify and decode the token
            payload = jwt.decode(
                token,
                jwks,
                claims_options={
                    "iss": {"essential": True, "value": self._config.issuer},
                    "aud": {"essential": True, "value": self._config.client_id},
                }
            )
            
            return TokenInfo(payload)
            
        except Exception as e:
            raise Exception(f"Token verification failed: {str(e)}") from e
    
    async def _get_jwks(self) -> dict[str, Any]:
        """Get JSON Web Key Set from the OIDC provider."""
        import httpx
        
        async with httpx.AsyncClient() as client:
            response = await client.get(self._config.jwks_url)
            response.raise_for_status()
            return response.json()


class DevAuthService:
    """Development authentication service that bypasses OIDC.
    
    This service should ONLY be used in development environments.
    It accepts any token and creates a mock user.
    """
    
    def __init__(self, default_tenant_id: str | None = None) -> None:
        self._default_tenant_id = default_tenant_id or str(uuid.uuid4())
    
    async def verify_token(self, token: str) -> TokenInfo:
        """Mock token verification for development.
        
        Args:
            token: Any token string (ignored in dev mode)
            
        Returns:
            TokenInfo with mock user data
        """
        # Create mock payload
        mock_payload = {
            "sub": self._default_tenant_id,
            "preferred_username": "dev_user",
            "email": "dev@example.com",
            "realm_access": {
                "roles": ["user", "admin"]
            },
            "iss": "dev-issuer",
            "aud": "dev-client"
        }
        
        return TokenInfo(mock_payload)


class AuthenticationError(Exception):
    """Raised when authentication fails."""
    
    def __init__(self, message: str, status_code: int = 401) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class AuthorizationError(Exception):
    """Raised when authorization fails."""
    
    def __init__(self, message: str, status_code: int = 403) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
