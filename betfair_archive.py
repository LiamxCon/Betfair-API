import bz2
import json
from pathlib import Path

import requests

from betfair_login import login


def load_six_nations_files() -> dict[str, list[dict]]:
    """Fetch the 2026 Ireland match-odds archives and return messages by filename."""
    manifest = Path(__file__).with_name("six_nations_files.txt")

    archives = {}
    with requests.Session() as session:
        client = login(session=session)
        for remote_path in manifest.read_text().splitlines():
            filename = Path(remote_path).name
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
