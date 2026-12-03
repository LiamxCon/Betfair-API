# Betfair API

This repository reads historical Betfair Exchange prices for pre-match analysis. The example follows one **France v Ireland** Match Odds market from Betfair’s JSON feed to CSV rows you can use in a backtest.

[Raw CSV sample](#raw-csv-sample) · [Backtesting layout](#recommended-tidy-data-for-backtesting) · [Field reference](#field-reference) · [Load data for a backtest](#load-data-for-a-backtest)

## How one JSON message becomes two CSV rows

On 2 December 2025 at 22:34:09.599 UTC, Betfair reported odds of **1.47 for France** and **3.65 for Ireland** in a single message. The fixture was scheduled for 5 February 2026.

```json
{
  "op": "mcm",
  "clk": "15154447693",
  "pt": 1764714849599,
  "mc": [{
    "id": "1.251244067",
    "rc": [
      {"id": 13098, "ltp": 1.47},
      {"id": 351,   "ltp": 3.65}
    ]
  }]
}
```

The outer `id` identifies the **market**. Inside `rc` (runner changes), each `id` identifies a **selection** and `ltp` gives its last traded odds. Make one row per runner update and copy the shared market ID, clock and publication time onto each row. Here are the three columns that pair each selection with its price.

| Market (`mc.id`) | Selection (`mc.rc.id`) | Odds (`mc.rc.ltp`) |
| --- | ---: | ---: |
| 1.251244067 | 13098 | 1.47 |
| 1.251244067 | 351 | 3.65 |

The names *France* and *Ireland* come from an earlier market definition. In the CSV, `mc.rc.ltp` means the `ltp` inside a runner change inside a market change.

## Raw CSV sample

The first eight archive messages produce **12 rows**. The first three messages update the market definition. The next five contain nine runner price updates. Blank cells mean Betfair omitted that field in the message. Expand a status in the last column to see the full JSON for that row. [Open the sample CSV](examples/betfair_raw_sample.csv)

| `op` | `clk` | `pt` | `mc.id` | `mc.rc.id` | `mc.rc.ltp` | `mc.marketDefinition` |
| --- | --- | --- | --- | --- | --- | --- |
| mcm | 15154447454 | 1764608059901 | 1.251244067 |  |  | <details><summary>SUSPENDED</summary><code>{"bspMarket": false, "turnInPlayEnabled": true, "persistenceEnabled": true, "marketBaseRate": 5.0, "eventId": "35018780", "eventTypeId": "5", "numberOfWinners": 1, "bettingType": "ODDS", "marketType": "MATCH_ODDS", "marketTime": "2026-02-05T20:10:00.000Z", "suspendTime": "2026-02-05T20:10:00.000Z", "bspReconciled": false, "complete": true, "inPlay": false, "crossMatching": false, "runnersVoidable": false, "numberOfActiveRunners": 3, "betDelay": 0, "status": "SUSPENDED", "runners": [{"status": "ACTIVE", "sortPriority": 1, "id": 13098, "name": "France"}, {"status": "ACTIVE", "sortPriority": 2, "id": 351, "name": "Ireland"}, {"status": "ACTIVE", "sortPriority": 3, "id": 246289, "name": "Draw"}], "regulators": ["MR_INT"], "countryCode": "GB", "discountAllowed": true, "timezone": "GMT", "openDate": "2026-02-05T20:10:00.000Z", "version": 7025356116, "name": "Match Odds", "eventName": "France v Ireland"}</code></details> |
| mcm | 15154447461 | 1764608159154 | 1.251244067 |  |  | <details><summary>OPEN</summary><code>{"bspMarket": false, "turnInPlayEnabled": true, "persistenceEnabled": true, "marketBaseRate": 5.0, "eventId": "35018780", "eventTypeId": "5", "numberOfWinners": 1, "bettingType": "ODDS", "marketType": "MATCH_ODDS", "marketTime": "2026-02-05T20:10:00.000Z", "suspendTime": "2026-02-05T20:10:00.000Z", "bspReconciled": false, "complete": true, "inPlay": false, "crossMatching": false, "runnersVoidable": false, "numberOfActiveRunners": 3, "betDelay": 0, "status": "OPEN", "runners": [{"status": "ACTIVE", "sortPriority": 1, "id": 13098, "name": "France"}, {"status": "ACTIVE", "sortPriority": 2, "id": 351, "name": "Ireland"}, {"status": "ACTIVE", "sortPriority": 3, "id": 246289, "name": "Draw"}], "regulators": ["MR_INT"], "countryCode": "GB", "discountAllowed": true, "timezone": "GMT", "openDate": "2026-02-05T20:10:00.000Z", "version": 7025359003, "name": "Match Odds", "eventName": "France v Ireland"}</code></details> |
| mcm | 15154447466 | 1764608372715 | 1.251244067 |  |  | <details><summary>OPEN</summary><code>{"bspMarket": false, "turnInPlayEnabled": true, "persistenceEnabled": true, "marketBaseRate": 5.0, "eventId": "35018780", "eventTypeId": "5", "numberOfWinners": 1, "bettingType": "ODDS", "marketType": "MATCH_ODDS", "marketTime": "2026-02-05T20:10:00.000Z", "suspendTime": "2026-02-05T20:10:00.000Z", "bspReconciled": false, "complete": true, "inPlay": false, "crossMatching": true, "runnersVoidable": false, "numberOfActiveRunners": 3, "betDelay": 0, "status": "OPEN", "runners": [{"status": "ACTIVE", "sortPriority": 1, "id": 13098, "name": "France"}, {"status": "ACTIVE", "sortPriority": 2, "id": 351, "name": "Ireland"}, {"status": "ACTIVE", "sortPriority": 3, "id": 246289, "name": "Draw"}], "regulators": ["MR_INT"], "countryCode": "GB", "discountAllowed": true, "timezone": "GMT", "openDate": "2026-02-05T20:10:00.000Z", "version": 7025359003, "name": "Match Odds", "eventName": "France v Ireland"}</code></details> |
| mcm | 15154447693 | 1764714849599 | 1.251244067 | 13098 | 1.47 |  |
| mcm | 15154447693 | 1764714849599 | 1.251244067 | 351 | 3.65 |  |
| mcm | 15154448766 | 1765261938983 | 1.251244067 | 13098 | 1.42 |  |
| mcm | 15154450243 | 1766064855116 | 1.251244067 | 351 | 3.75 |  |
| mcm | 15154450775 | 1766353593775 | 1.251244067 | 13098 | 1.41 |  |
| mcm | 15154450775 | 1766353593775 | 1.251244067 | 246289 | 40.0 |  |
| mcm | 15154450845 | 1766397830619 | 1.251244067 | 13098 | 1.42 |  |
| mcm | 15154450845 | 1766397830619 | 1.251244067 | 351 | 3.85 |  |
| mcm | 15154450845 | 1766397830619 | 1.251244067 | 246289 | 28.0 |  |

## Recommended tidy data for backtesting

**Keep one row per published price update for one selection.** These are the two example prices with their market context attached. Use `market_id` and `selection_id` together to follow the same outcome over time.

| `published_at_utc` | `market_id` | `match` | `selection_id` | `selection` | `scheduled_kickoff_utc` | `market_status` | `in_play` | `last_traded_odds` |
| --- | --- | --- | ---: | --- | --- | --- | --- | ---: |
| 2025-12-02 22:34:09.599Z | 1.251244067 | France v Ireland | 13098 | France | 2026-02-05 20:10:00Z | OPEN | false | 1.47 |
| 2025-12-02 22:34:09.599Z | 1.251244067 | France v Ireland | 351 | Ireland | 2026-02-05 20:10:00Z | OPEN | false | 3.65 |

### Build the price history

1. **Process messages in archive order.** For each `market_id`, keep a timestamped history of definitions. Each update takes effect at its publication time.
2. **Write a row whenever a runner has an `ltp`.** Convert `pt` to UTC for `published_at_utc`. Copy the market ID, runner ID and odds from the update.
3. **Attach the definition in effect at that time.** Match the runner ID to its name in `runners`. Take the fixture from `eventName`, scheduled kick-off from `marketTime`, market status from `status` and the in-play flag from `inPlay`.

### Test a decision time

At each strategy checkpoint, record `snapshot_time_utc` and make two lookups using only updates published at or before that time.

| Look up | What to check |
| --- | --- |
| Latest price for the market and selection | Record the odds and `price_age_minutes`, the time since the price update. Set the maximum acceptable age before the test. |
| Latest definition for the market | A suspension can occur between price updates. A pre-match entry requires `market_status = OPEN` and `in_play = false`. Record why an entry was skipped if its price or status is missing. |

**France v Ireland.** At 19:10 UTC on 5 February 2026, one hour before kick-off, Ireland’s latest odds were **6.00**. The update was published at 18:56:16.415 UTC, so it was **13.73 minutes old**. A strategy requiring a price update within five minutes would skip the entry.

These BASIC files support price-movement tests. Each published `ltp` is a last traded price. To estimate whether a back or lay order could have matched, you would also need the available odds and sizes on each side at entry and exit, plus assumptions about fills and commission. [Analysis notebook](test3.ipynb)

## Field reference

### Raw CSV columns

| Column | Meaning | Values in the sample |
| --- | --- | --- |
| `op` | Message type | `mcm` (market change) |
| `clk` | Betfair’s stream clock token. Read it as text. | Eight distinct tokens, from `15154447454` to `15154450845` in archive order |
| `pt` | Publication time in milliseconds since 1 January 1970 UTC | Eight times, from `1764608059901` to `1766397830619` |
| `mc.id` | Market ID. Preserve it as text. | `1.251244067` |
| `mc.rc.id` | Selection ID | `13098` (France), `351` (Ireland), `246289` (Draw), or blank |
| `mc.rc.ltp` | Last traded decimal odds | `1.41`, `1.42`, `1.47`, `3.65`, `3.75`, `3.85`, `28.0`, `40.0`, or blank |
| `mc.marketDefinition` | JSON object describing the market | Three populated rows and nine blanks |

### Market definitions

The three definition updates have the same fixture and runners. In the second update the market opens. In the third, Betfair enables cross-matching.

| `clk` | `status` | `crossMatching` | `version` |
| --- | --- | --- | --- |
| 15154447454 | SUSPENDED | false | 7025356116 |
| 15154447461 | OPEN | false | 7025359003 |
| 15154447466 | OPEN | true | 7025359003 |

**Runners in all three updates**

| `runners[].id` | `runners[].name` | `runners[].status` | `runners[].sortPriority` |
| ---: | --- | --- | ---: |
| 13098 | France | ACTIVE | 1 |
| 351 | Ireland | ACTIVE | 2 |
| 246289 | Draw | ACTIVE | 3 |

<details>
<summary>All other market-definition fields and their values</summary>

These values apply to all three sample definitions. Other markets can carry additional fields.

**Fixture and market**

| `eventId` | `eventTypeId` | `eventName` | `name` | `marketType` | `bettingType` |
| --- | --- | --- | --- | --- | --- |
| 35018780 | 5 | France v Ireland | Match Odds | MATCH_ODDS | ODDS |

`eventTypeId` is the sport identifier (`5` is rugby union). `name` labels the market.

**Times and jurisdiction**

| `marketTime` | `suspendTime` | `openDate` |
| --- | --- | --- |
| 2026-02-05T20:10:00.000Z | 2026-02-05T20:10:00.000Z | 2026-02-05T20:10:00.000Z |

| `timezone` | `countryCode` | `regulators` |
| --- | --- | --- |
| GMT | GB | `["MR_INT"]` |

**Market settings**

| `numberOfWinners` | `numberOfActiveRunners` | `betDelay` (seconds) | `marketBaseRate` (%) |
| ---: | ---: | ---: | ---: |
| 1 | 3 | 0 | 5.0 |

| `inPlay` | `turnInPlayEnabled` | `complete` | `discountAllowed` |
| --- | --- | --- | --- |
| false | true | true | true |

| `bspMarket` | `bspReconciled` | `persistenceEnabled` | `runnersVoidable` |
| --- | --- | --- | --- |
| false | false | true | false |

</details>

<details>
<summary>Possible values for market status, runner status and betting type</summary>

| Field | Values defined by Betfair |
| --- | --- |
| Market `status` | `INACTIVE`, `OPEN`, `SUSPENDED`, `CLOSED` |
| `runners[].status` | `ACTIVE`, `WINNER`, `LOSER`, `REMOVED`, `REMOVED_VACANT`, `HIDDEN`, `PLACED` |
| `bettingType` | `ODDS`, `LINE`, `RANGE`, `ASIAN_HANDICAP_DOUBLE_LINE`, `ASIAN_HANDICAP_SINGLE_LINE` |

Market status applies to the whole market. Each runner can have its own status. [Betfair Exchange Stream API schema](https://github.com/betfair/stream-api-sample-code/blob/master/ESASwaggerSchema.json)

</details>

## Load data for a backtest

From the project root, run `.\.venv\Scripts\python.exe` if the project environment is installed. On a new machine, create it with `python -m venv .venv` and install the API dependencies with `.\.venv\Scripts\python.exe -m pip install betfairlightweight requests`. The notebooks use the additional dependencies in `requirements.txt`. Keep the Betfair username, password and app key in a local `credentials.json` next to `connector.py`, using the keys `username`, `password` and `app_key`. The connector logs in on first use and reuses the authenticated session throughout the notebook kernel.

```python
from datetime import date
from betfair.connector import available_packages, find_market_files, load_market_files

# Inspect the available sport, plan and month before choosing a date range.
packages = available_packages()
print([(p["sport"], p["plan"], p["forDate"]) for p in packages])

# Example search for one fixture within an available package.
paths = find_market_files(
    sport="Other Sports",
    start=date(2026, 2, 5),
    end=date(2026, 2, 5),
    event_id="35018780",
)
markets = load_market_files(paths)
```

Reuse `markets` for every strategy in an experiment. Check the market definitions to confirm the fixtures and competition. Record the market IDs and strategy rules with the results. Compare candidate rules on earlier fixtures, then evaluate the chosen rule on later fixtures. Use only prices published by the decision time. Last traded prices give an approximate entry price and do not guarantee a matched bet.

The two strategy notebooks discover the February and March 2026 Ireland Match Odds archives directly from Betfair and process the messages in memory. This example loads the same data from the project root. [Betfair connector](betfair/connector.py)

```python
from betfair.connector import load_six_nations_files

messages = load_six_nations_files()["1.251244067.bz2"]
print(messages[0]["mc"][0]["marketDefinition"]["runners"])
print(messages[3]["mc"][0]["rc"])
```
