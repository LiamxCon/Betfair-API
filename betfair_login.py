import json
from pathlib import Path

import betfairlightweight
import requests


def login(session: requests.Session | None = None) -> betfairlightweight.APIClient:
    """Read the project's credentials.json and return an authenticated Betfair client."""
    credentials = json.loads(Path(__file__).with_name("credentials.json").read_text())
    client = betfairlightweight.APIClient(
        credentials["username"],
        credentials["password"],
        app_key=credentials["app_key"],
        session=session,
    )
    client.login_interactive()
    return client


if __name__ == "__main__":
    login()
    print("Connected to Betfair.")
