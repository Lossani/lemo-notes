"""MinIO/S3 implementation of file storage.

This module implements the FileStorage port using MinIO (S3-compatible)
for file storage operations.
"""

import uuid
from datetime import datetime
from typing import Any

from app.notes.domain import FileStorage, FileStorageError, TenantId

try:
    from minio import Minio
    from minio.error import S3Error
    MINIO_AVAILABLE = True
except ImportError:
    MINIO_AVAILABLE = False
    Minio = None
    S3Error = Exception


class MinIOFileStorage:
    """MinIO implementation of FileStorage."""
    
    def __init__(
        self,
        endpoint: str,
        access_key: str,
        secret_key: str,
        bucket_name: str = "lemonotes",
        secure: bool = False
    ) -> None:
        if not MINIO_AVAILABLE:
            raise ImportError("minio package is required for MinIOFileStorage")
        
        self._client = Minio(
            endpoint=endpoint,
            access_key=access_key,
            secret_key=secret_key,
            secure=secure
        )
        self._bucket_name = bucket_name
        self._ensure_bucket_exists()
    
    def _ensure_bucket_exists(self) -> None:
        """Ensure the bucket exists, create if it doesn't."""
        try:
            if not self._client.bucket_exists(self._bucket_name):
                self._client.make_bucket(self._bucket_name)
        except S3Error as e:
            raise FileStorageError(f"Failed to ensure bucket exists: {str(e)}", original_error=e) from e
    
    def _generate_storage_key(self, tenant_id: TenantId, file_name: str) -> str:
        """Generate a unique storage key for a file."""
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        unique_id = str(uuid.uuid4())[:8]
        return f"{tenant_id.value}/{timestamp}_{unique_id}_{file_name}"
    
    async def store_file(self, tenant_id: TenantId, file_name: str, content: bytes) -> str:
        """Store a file and return its storage key/path."""
        try:
            storage_key = self._generate_storage_key(tenant_id, file_name)
            
            # Create a BytesIO object from content
            from io import BytesIO
            content_stream = BytesIO(content)
            
            # Upload the file
            self._client.put_object(
                bucket_name=self._bucket_name,
                object_name=storage_key,
                data=content_stream,
                length=len(content),
                content_type=self._guess_content_type(file_name)
            )
            
            return storage_key
            
        except S3Error as e:
            raise FileStorageError(
                f"Failed to store file '{file_name}': {str(e)}",
                file_key=storage_key,
                original_error=e
            ) from e
        except Exception as e:
            raise FileStorageError(
                f"Unexpected error storing file '{file_name}': {str(e)}",
                original_error=e
            ) from e
    
    async def retrieve_file(self, storage_key: str) -> bytes:
        """Retrieve file content by storage key."""
        try:
            response = self._client.get_object(self._bucket_name, storage_key)
            return response.read()
            
        except S3Error as e:
            raise FileStorageError(
                f"Failed to retrieve file with key '{storage_key}': {str(e)}",
                file_key=storage_key,
                original_error=e
            ) from e
        except Exception as e:
            raise FileStorageError(
                f"Unexpected error retrieving file '{storage_key}': {str(e)}",
                file_key=storage_key,
                original_error=e
            ) from e
    
    async def delete_file(self, storage_key: str) -> bool:
        """Delete a file. Returns True if deleted, False if not found."""
        try:
            # Check if file exists first
            if not await self.file_exists(storage_key):
                return False
            
            self._client.remove_object(self._bucket_name, storage_key)
            return True
            
        except S3Error as e:
            raise FileStorageError(
                f"Failed to delete file with key '{storage_key}': {str(e)}",
                file_key=storage_key,
                original_error=e
            ) from e
        except Exception as e:
            raise FileStorageError(
                f"Unexpected error deleting file '{storage_key}': {str(e)}",
                file_key=storage_key,
                original_error=e
            ) from e
    
    async def file_exists(self, storage_key: str) -> bool:
        """Check if a file exists."""
        try:
            self._client.stat_object(self._bucket_name, storage_key)
            return True
        except S3Error:
            return False
        except Exception as e:
            raise FileStorageError(
                f"Unexpected error checking file existence '{storage_key}': {str(e)}",
                file_key=storage_key,
                original_error=e
            ) from e
    
    def _guess_content_type(self, file_name: str) -> str:
        """Guess the content type based on file extension."""
        extension = file_name.lower().split('.')[-1] if '.' in file_name else ''
        
        content_types = {
            'json': 'application/json',
            'md': 'text/markdown',
            'csv': 'text/csv',
            'txt': 'text/plain',
            'pdf': 'application/pdf',
            'jpg': 'image/jpeg',
            'jpeg': 'image/jpeg',
            'png': 'image/png',
            'gif': 'image/gif',
        }
        
        return content_types.get(extension, 'application/octet-stream')


class LocalFileStorage:
    """Local filesystem implementation of FileStorage for development."""
    
    def __init__(self, base_path: str = "./storage") -> None:
        import os
        self._base_path = base_path
        os.makedirs(base_path, exist_ok=True)
    
    def _get_file_path(self, tenant_id: TenantId, storage_key: str) -> str:
        """Get the full file path for a storage key."""
        import os
        tenant_dir = os.path.join(self._base_path, str(tenant_id.value))
        os.makedirs(tenant_dir, exist_ok=True)
        return os.path.join(tenant_dir, storage_key.replace('/', '_'))
    
    def _generate_storage_key(self, tenant_id: TenantId, file_name: str) -> str:
        """Generate a unique storage key for a file."""
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        unique_id = str(uuid.uuid4())[:8]
        return f"{timestamp}_{unique_id}_{file_name}"
    
    async def store_file(self, tenant_id: TenantId, file_name: str, content: bytes) -> str:
        """Store a file and return its storage key/path."""
        try:
            storage_key = self._generate_storage_key(tenant_id, file_name)
            file_path = self._get_file_path(tenant_id, storage_key)
            
            with open(file_path, 'wb') as f:
                f.write(content)
            
            return storage_key
            
        except Exception as e:
            raise FileStorageError(
                f"Failed to store file '{file_name}': {str(e)}",
                original_error=e
            ) from e
    
    async def retrieve_file(self, storage_key: str) -> bytes:
        """Retrieve file content by storage key."""
        try:
            # For local storage, we need tenant_id to construct path
            # This is a limitation of this simple implementation
            # In a real implementation, we'd store metadata about files
            import os
            for tenant_dir in os.listdir(self._base_path):
                tenant_path = os.path.join(self._base_path, tenant_dir)
                if os.path.isdir(tenant_path):
                    file_path = os.path.join(tenant_path, storage_key.replace('/', '_'))
                    if os.path.exists(file_path):
                        with open(file_path, 'rb') as f:
                            return f.read()
            
            raise FileStorageError(f"File not found: {storage_key}", file_key=storage_key)
            
        except FileStorageError:
            raise
        except Exception as e:
            raise FileStorageError(
                f"Unexpected error retrieving file '{storage_key}': {str(e)}",
                file_key=storage_key,
                original_error=e
            ) from e
    
    async def delete_file(self, storage_key: str) -> bool:
        """Delete a file. Returns True if deleted, False if not found."""
        try:
            import os
            for tenant_dir in os.listdir(self._base_path):
                tenant_path = os.path.join(self._base_path, tenant_dir)
                if os.path.isdir(tenant_path):
                    file_path = os.path.join(tenant_path, storage_key.replace('/', '_'))
                    if os.path.exists(file_path):
                        os.remove(file_path)
                        return True
            
            return False
            
        except Exception as e:
            raise FileStorageError(
                f"Unexpected error deleting file '{storage_key}': {str(e)}",
                file_key=storage_key,
                original_error=e
            ) from e
    
    async def file_exists(self, storage_key: str) -> bool:
        """Check if a file exists."""
        try:
            import os
            for tenant_dir in os.listdir(self._base_path):
                tenant_path = os.path.join(self._base_path, tenant_dir)
                if os.path.isdir(tenant_path):
                    file_path = os.path.join(tenant_path, storage_key.replace('/', '_'))
                    if os.path.exists(file_path):
                        return True
            
            return False
            
        except Exception as e:
            raise FileStorageError(
                f"Unexpected error checking file existence '{storage_key}': {str(e)}",
                file_key=storage_key,
                original_error=e
            ) from e
