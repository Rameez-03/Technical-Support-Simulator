"""Loads environment config used by every module in the pipeline."""

import os
from dotenv import load_dotenv

load_dotenv()

FRESHDESK_DOMAIN = os.getenv("FRESHDESK_DOMAIN")
FRESHDESK_API_KEY = os.getenv("FRESHDESK_API_KEY")
GROUP_2ND_LINE = os.getenv("GROUP_2ND_LINE")
GROUP_3RD_LINE = os.getenv("GROUP_3RD_LINE")
AGENT_ID = os.getenv("AGENT_ID")

BASE_URL = f"https://{FRESHDESK_DOMAIN}/api/v2" if FRESHDESK_DOMAIN else None

# Fallback SLA target (hours) used if a scenario doesn't define its own sla_hours.
DEFAULT_SLA_HOURS = 4

# Freshdesk status codes (Admin > Ticket Fields > Status)
STATUS_OPEN = 2
STATUS_PENDING = 3
STATUS_RESOLVED = 4
STATUS_CLOSED = 5

REQUIRED_VARS = ["FRESHDESK_DOMAIN", "FRESHDESK_API_KEY", "GROUP_2ND_LINE", "GROUP_3RD_LINE", "AGENT_ID"]


def validate():
    """Raises a clear error if .env is missing required values, instead of failing deep in an API call."""
    missing = [name for name in REQUIRED_VARS if not os.getenv(name)]
    if missing:
        raise RuntimeError(
            f"Missing required .env values: {', '.join(missing)}. "
            f"Copy .env.example to .env and fill in your Freshdesk credentials."
        )
