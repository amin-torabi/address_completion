from databricks.vector_search.client import VectorSearchClient
import os
from dotenv import load_dotenv

load_dotenv()

# Configuration
DATABRICKS_HOST = "https://adb-279715269194294.14.azuredatabricks.net"
INDEX_NAME = "dev_services.idrstage_dev.vs_address_master_1m_idx"
ENDPOINT_NAME = "address_search_endpoint"


def initialize_vector_search():
    """Initialize and return the Vector Search Client and index"""
    try:
        vsc = VectorSearchClient(
            workspace_url=DATABRICKS_HOST,
            personal_access_token=os.environ.get("DATABRICKS_TOKEN"),
        )
        index = vsc.get_index(endpoint_name=ENDPOINT_NAME, index_name=INDEX_NAME)
        return index
    except Exception as e:
        print(f"Error initializing Vector Search Client: {e}")
        return None


def format_search_results(data_array, scores=None):
    """Format search results for display in the DataTable"""
    formatted_results = []
    for idx, row in enumerate(data_array):
        result = {
            "ID": row[0],
            "Address1": row[1],
            "City": row[2],
            "State": row[3],
            "Country": row[4],
            "Postal Code": row[5],
        }
        # Add similarity score if available
        if scores and idx < len(scores):
            result["Similarity"] = f"{scores[idx]:.4f}"
        formatted_results.append(result)
    return formatted_results
