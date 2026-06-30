"""Thin wrapper around the Freshdesk REST API v2.

Freshdesk auth: HTTP Basic Auth using the API key as the username and
any string (we use "X") as the password.
Docs: https://developers.freshdesk.com/api/
"""

import requests

import config


class FreshdeskError(Exception):
    pass


class FreshdeskClient:
    def __init__(self):
        config.validate()
        self.base_url = config.BASE_URL
        self.auth = (config.FRESHDESK_API_KEY, "X")
        self.session = requests.Session()

    def _request(self, method, path, **kwargs):
        url = f"{self.base_url}{path}"
        response = self.session.request(method, url, auth=self.auth, timeout=30, **kwargs)
        if response.status_code >= 400:
            raise FreshdeskError(
                f"{method} {path} failed with {response.status_code}: {response.text}"
            )
        return response.json() if response.text else {}

    def create_ticket(self, subject, description, email, priority, tags=None, ticket_type=None, group_id=None):
        payload = {
            "subject": subject,
            "description": description,
            "email": email,
            "priority": priority,
            "status": config.STATUS_OPEN,
            "tags": tags or [],
        }
        if ticket_type:
            payload["type"] = ticket_type
        if group_id:
            payload["group_id"] = int(group_id)
        return self._request("POST", "/tickets", json=payload)

    def add_note(self, ticket_id, body, private=True):
        payload = {"body": body, "private": private}
        return self._request("POST", f"/tickets/{ticket_id}/notes", json=payload)

    def update_ticket(self, ticket_id, **fields):
        return self._request("PUT", f"/tickets/{ticket_id}", json=fields)

    def reassign_ticket(self, ticket_id, group_id):
        """Hands a ticket to another team's queue and clears the individual
        assignee, so it lands as unassigned work in the new group."""
        return self.update_ticket(ticket_id, group_id=int(group_id), responder_id=None)

    def close_ticket(self, ticket_id):
        return self.update_ticket(ticket_id, status=config.STATUS_CLOSED)
