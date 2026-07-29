from azure.storage.blob import BlobServiceClient
from fastapi import UploadFile

from app.core.config import settings
from app.errors.exceptions import InternalServerError


class BlobStorageService:
    def __init__(self, container_name: str):
        connection_string = settings.AZURE_STORAGE_CONNECTION_STRING
        self.blob_service_client = BlobServiceClient.from_connection_string(
            connection_string
        )
        self.container_client = self.blob_service_client.get_container_client(
            container_name
        )

        try:
            self.container_client.create_container()
        except Exception:
            pass  # Container already exists

    async def upload_file(self, file: UploadFile):
        try:
            data = await file.read()
            blob_client = self.container_client.upload_blob(file.filename, data)
        except Exception as e:
            raise InternalServerError(f"Failed to upload file: {e.message}")
        return blob_client.url

    def get_all_blobs(self):
        return self.container_client.list_blobs()

    def delete_file(self, blob_name: str):
        blob_client = self.container_client.get_blob_client(blob_name)
        blob_client.delete_blob()

    def download_blob(self, blob_name: str):
        blob_client = self.container_client.get_blob_client(blob_name)
        return blob_client.download_blob().readall()

    def download_blob_to_file(self, blob_name: str, file_path: str):
        blob_client = self.container_client.get_blob_client(blob_name)
        with open(file_path, "wb") as f:
            f.write(blob_client.download_blob().readall())
        return file_path
