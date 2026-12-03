"""Connect to Betfair and load historical market data into memory."""

import atexit
import bz2
import json
from datetime import date
from pathlib import Path

import betfairlightweight
import requests

_session = requests.Session()
atexit.register(_session.close)
_client: betfairlightweight.APIClient | None = None


def login() -> betfairlightweight.APIClient:
    """Return the authenticated client shared by this Python process."""
    global _client
    if _client is None or _client.session_expired:
        credentials = json.loads(Path(__file__).with_name("credentials.json").read_text())
        client = betfairlightweight.APIClient(
            credentials["username"],
            credentials["password"],
            app_key=credentials["app_key"],
            session=_session,
        )
        client.login_interactive()
        _client = client
    return _client


def _historical_get(operation: str, **params: str) -> requests.Response:
    client = login()
    response = client.session.get(
        f"https://historicdata.betfair.com/api/{operation}",
        params=params,
        headers={"ssoid": client.session_token},
        timeout=(10, 60),
        allow_redirects=False,
    )
    response.raise_for_status()
    return response


def available_packages() -> list[dict]:
    """List the sports, plans and months available to this account."""
    packages = _historical_get("GetMyData").json()
    if not isinstance(packages, list):
        raise ValueError("Betfair returned an unexpected package list.")
    return packages


def find_market_files(
    sport: str,
    start: date,
    end: date,
    *,
    plan: str = "Basic Plan",
    market_type: str = "MATCH_ODDS",
    event_name: str | None = None,
    event_id: str | None = None,
) -> list[str]:
    """Find remote archive paths for an inclusive date range."""
    if start > end:
        raise ValueError("The start date must be on or before the end date.")
    paths = login().historic.get_file_list(
        sport=sport, plan=plan,
        from_day=start.day, from_month=start.month, from_year=start.year,
        to_day=end.day, to_month=end.month, to_year=end.year,
        event_name=event_name, event_id=event_id,
        market_types_collection=[market_type], countries_collection=[],
        file_type_collection=["M"],
    )
    if not isinstance(paths, list) or not all(isinstance(p, str) for p in paths):
        raise ValueError("Betfair returned an unexpected file list.")
    return sorted(set(paths))


def load_market_files(paths: list[str]) -> dict[str, list[dict]]:
    """Download the selected archives once and return messages keyed by filename."""
    archives = {}
    for remote_path in dict.fromkeys(paths):
        filename = Path(remote_path).name
        if filename in archives:
            raise ValueError(f"Multiple archive paths use the filename {filename}")
        response = _historical_get("DownloadFile", filePath=remote_path)
        try:
            lines = bz2.decompress(response.content).splitlines()
            messages = [json.loads(line) for line in lines]
        except (OSError, EOFError, ValueError) as exc:
            raise ValueError(f"Betfair returned an invalid archive for {filename}") from exc
        if not messages:
            raise ValueError(f"Betfair returned an empty archive for {filename}")
        archives[filename] = messages
    return archives


def load_six_nations_files() -> dict[str, list[dict]]:
    """Load the February and March 2026 Ireland match-odds search results."""
    paths = []
    for start, end in (
        (date(2026, 2, 1), date(2026, 2, 28)),
        (date(2026, 3, 1), date(2026, 3, 31)),
    ):
        paths.extend(find_market_files("Other Sports", start, end, event_name="Ireland"))
    if not paths:
        raise ValueError("Betfair returned no Ireland MATCH_ODDS archives for February or March 2026.")
    return load_market_files(paths)


if __name__ == "__main__":
    login()
    print("Connected to Betfair.")
