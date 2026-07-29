from langchain_community.document_loaders import AzureBlobStorageContainerLoader

from app.core.config import settings

# embeddings: AzureOpenAIEmbeddings = AzureOpenAIEmbeddings(
#   azure_deployment=settings.AZURE_OPENAI_DEPLOYMENT,
#   azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
#   openai_api_version=settings.AZURE_OPENAI_API_VERSION,
#   api_key=settings.AZURE_OPENAI_API_KEY,
# )

# vector_store: AzureSearch = AzureSearch(
#   azure_search_endpoint=,
#   azure_search_key=,
#   index_name=,
#   embedding_function=embeddings.embed_query,
#   additional_search_client_options={
#     "retry_total": 4
#   }
# )

loader = AzureBlobStorageContainerLoader(
    conn_str=settings.AZURE_STORAGE_CONNECTION_STRING,
    container=settings.AZURE_STORAGE_DOCS_CONTAINER,
    prefix="course-catalog/",
)

docs = loader.load()
for doc in docs:
    print(doc)
