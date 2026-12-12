"""Test connectivity to Confluence Cloud"""

from scripts.documentation.confluence_client import ConfluenceClient
from scripts.documentation.confluence_config import load_config


def main() -> None:
    config = load_config()

    client = ConfluenceClient(
        base_url=config.base_url,
        email=config.email,
        api_token=config.api_token,
    )

    response = client.get_page("688129")

    if not response:
        raise RuntimeError("Confluence returned an empty response.")

    print("Successfully connected to Confluence Cloud.")
    print(f"Space name: {response.get('name', 'Unknown')}")
    print(f"Space ID: {response.get('id', 'Unknown')}")


if __name__ == "__main__":
    main()
