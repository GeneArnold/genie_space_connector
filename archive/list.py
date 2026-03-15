from pyatlan.client.atlan import AtlanClient
from dotenv import load_dotenv

client = AtlanClient()
existing = client.custom_metadata_cache.get_custom_metadata_def(name="RACI") #