import os
from dataclasses import dataclass
from dotenv import load_dotenv


@dataclass(frozen=True)
class ConfluenceConfig:
    base_url: str
    email: str
    api_token: str
    space_id: str
    space_key: str


def load_config() -> ConfluenceConfig:
    """Load and validate Confluence configuration"""
    load_dotenv()

    required_variables = {
        "CONFLUENCE_BASE_URL": os.getenv("CONFLUENCE_BASE_URL"),
        "CONFLUENCE_EMAIL": os.getenv("CONFLUENCE_EMAIL"),
        "CONFLUENCE_API_TOKEN": os.getenv("CONFLUENCE_API_TOKEN"),
        "CONFLUENCE_SPACE_ID": os.getenv("CONFLUENCE_SPACE_ID"),
        "CONFLUENCE_SPACE_KEY": os.getenv("CONFLUENCE_SPACE_KEY"),
    }

    missing = [name for name, value in required_variables.items() if not value]

    if missing:
        raise ValueError(f"Missing environment variables: {','.join(missing)}")

    return ConfluenceConfig(
        base_url=required_variables["CONFLUENCE_BASE_URL"],
        email=required_variables["CONFLUENCE_EMAIL"],
        api_token=required_variables["CONFLUENCE_API_TOKEN"],
        space_id=required_variables["CONFLUENCE_SPACE_ID"],
        space_key=required_variables["CONFLUENCE_SPACE_KEY"],
    )
