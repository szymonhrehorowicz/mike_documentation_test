"""Client for interacting with the Confluence Cloud REST API v2."""

from typing import Any

import requests
from requests.auth import HTTPBasicAuth


class ConfluenceClientError(Exception):
    """Raised when a Confluence API operation fails."""


class ConfluenceClient:
    """Client for managing Confluence Cloud pages."""

    API_VERSION = "v2"

    def __init__(
        self,
        base_url: str,
        email: str,
        api_token: str,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_url = f"{self.base_url}/wiki/api/{self.API_VERSION}"

        self.session = requests.Session()
        self.session.auth = HTTPBasicAuth(email, api_token)
        self.session.headers.update(
            {
                "Accept": "application/json",
                "Content-Type": "application/json",
            }
        )

    def _request(
        self,
        method: str,
        endpoint: str,
        **kwargs: Any,
    ) -> dict[str, Any]:
        """Execute an authenticated API request."""

        url = f"{self.api_url}/{endpoint.lstrip('/')}"

        try:
            response = self.session.request(
                method,
                url,
                timeout=30,
                **kwargs,
            )
            response.raise_for_status()

        except requests.RequestException as exc:
            response_text = ""

            if exc.response is not None:
                response_text = exc.response.text[:1000]

            raise ConfluenceClientError(
                f"Confluence API request failed: {exc}. " f"Response: {response_text}"
            ) from exc

        if not response.content:
            return {}

        try:
            return response.json()
        except requests.exceptions.JSONDecodeError as exc:
            raise ConfluenceClientError(
                "Confluence returned an invalid JSON response."
            ) from exc

    def get_space(self, space_id: str) -> dict[str, Any]:
        """Retrieve a Confluence space."""

        return self._request(
            "GET",
            f"spaces/{space_id}",
        )

    def get_page(self, page_id: str) -> dict[str, Any]:
        """Retrieve a Confluence page with its storage content."""

        return self._request(
            "GET",
            f"pages/{page_id}",
            params={"body-format": "storage"},
        )

    def create_page(
        self,
        space_id: str,
        title: str,
        content: str,
        parent_id: str | None = None,
    ) -> dict[str, Any]:
        """Create a Confluence page."""

        payload: dict[str, Any] = {
            "spaceId": space_id,
            "status": "current",
            "title": title,
            "body": {
                "representation": "storage",
                "value": content,
            },
        }

        if parent_id:
            payload["parentId"] = parent_id

        return self._request(
            "POST",
            "pages",
            json=payload,
        )

    def update_page(
        self,
        page_id: str,
        title: str,
        content: str,
        version: int,
    ) -> dict[str, Any]:
        """Update an existing Confluence page."""

        payload = {
            "id": page_id,
            "status": "current",
            "title": title,
            "body": {
                "representation": "storage",
                "value": content,
            },
            "version": {
                "number": version + 1,
                "message": "Updated from repository documentation",
            },
        }

        return self._request(
            "PUT",
            f"pages/{page_id}",
            json=payload,
        )
