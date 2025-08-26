import os
import json
from datetime import datetime, timedelta
from azure.identity import ClientSecretCredential
from azure.storage.blob import BlobServiceClient,generate_blob_sas, BlobSasPermissions
from dotenv import load_dotenv

load_dotenv()

client_id = os.getenv("AZURE_CLIENT_ID")
tenant_id = os.getenv("AZURE_TENANT_ID")
client_secret = os.getenv("AZURE_CLIENT_SECRET")
blob_endpoint = os.getenv("AZURE_BLOB_ENDPOINT")
container_name = os.getenv("AZURE_CONTAINER_NAME")
account_key = os.getenv("AZURE_ACCOUNT_KEY")

# Create Azure credential
credential = ClientSecretCredential(tenant_id=tenant_id, client_id=client_id, client_secret=client_secret)

# Create BlobServiceClient
blob_service_client = BlobServiceClient(account_url=blob_endpoint, credential=credential)

def upload_json_to_azure(data, batch_id, suffix="refined",expiry_hours=2):
    blob_name = f"{batch_id}_{suffix}.blob"
    blob_client = blob_service_client.get_blob_client(container=container_name, blob=blob_name)

    json_bytes = json.dumps(data, indent=2).encode('utf-8')
    blob_client.upload_blob(json_bytes, overwrite=True)

    sas_token = generate_blob_sas(
        account_name=blob_service_client.account_name,
        container_name=container_name,
        blob_name=blob_name,
        account_key=account_key,
        permission=BlobSasPermissions(read=True),
        expiry=datetime.utcnow() + timedelta(hours=expiry_hours)
    )

    blob_url = f"{blob_client.url}?{sas_token}"
    return blob_url,blob_name

