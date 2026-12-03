"""Find Betfair historical markets and read their stream messages in memory."""

import bz2
import json
from datetime import date
from pathlib import Path

import requests

from .betfair_login import login


def available_packages() -> list[dict]:
    """List the sports, plans and months available to this account."""
    with requests.Session() as session:
        client = login(session=session)
        response = session.get(
            "https://historicdata.betfair.com/api/GetMyData",
            headers={"ssoid": client.session_token},
            timeout=(10, 60),
            allow_redirects=False,
        )
        response.raise_for_status()
        packages = response.json()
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
    with requests.Session() as session:
        client = login(session=session)
        paths = client.historic.get_file_list(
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
    if not paths:
        return archives
    with requests.Session() as session:
        client = login(session=session)
        for remote_path in dict.fromkeys(paths):
            filename = Path(remote_path).name
            if filename in archives:
                raise ValueError(f"Multiple archive paths use the filename {filename}")
            response = session.get(
                "https://historicdata.betfair.com/api/DownloadFile",
                params={"filePath": remote_path},
                headers={"ssoid": client.session_token},
                timeout=(10, 60),
                allow_redirects=False,
            )
            response.raise_for_status()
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
    """Search the February and March 2026 Ireland match-odds archives and load them into memory."""
    paths = []
    for start, end in (
        (date(2026, 2, 1), date(2026, 2, 28)),
        (date(2026, 3, 1), date(2026, 3, 31)),
    ):
        paths.extend(find_market_files("Other Sports", start, end, event_name="Ireland"))
    if not paths:
        raise ValueError("Betfair returned no Ireland MATCH_ODDS archives for February or March 2026.")
    return load_market_files(paths)
