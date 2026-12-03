# CHP feed check

A temporary test tool for investigating stale CHP incident data. Not an official traffic information source.

- `site/index.html` is the map.
- `site/feed-log.csv` records every check: time, result, when CHP last updated its file, record count.
- A GitHub Actions job checks CHP's public file about every 5 minutes. Runs can be late or skipped.
- Dispatcher notes and unit activity are removed before anything is saved here.

## Setup
In the repository: Settings, then Pages, then set Source to "GitHub Actions".
Then: Actions, then "Check CHP feed", then "Run workflow".

## Stop
Actions, then "Check CHP feed", then the "..." menu, then "Disable workflow".
