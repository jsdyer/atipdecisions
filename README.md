# ATIP Decision Lens

What happened when someone challenged a late reply or a refusal to release federal records? Search selected decisions by Canada’s Information Commissioner.

Open https://coolcode.ca/atipdecisions/

<!-- coolcode:guide -->
Try Late responses, then select a title to read the summary. Open the official document when available. For listings without a direct link, search the Commissioner’s index and match the title and listing date. A listing date can differ from the decision date.
<!-- /coolcode:guide -->

Each issue shortcut starts a new search. Its count covers the whole selected version, and one report may carry several issue tags. **Read first match** opens a reader that steps across results pages. **Back to matching reports** returns to the same title in the table.

## Sources and interpretation

The page displays the last change to the saved records and the latest successful check separately, even before JavaScript loads. Checks are scheduled for Tuesdays at 07:43 UTC. The version picker opens older copies of the same index. Its dates describe CoolCode’s collection history.

Changing filters, pages or captures closes the selected decision. If a saved capture fails to load, the selector returns to the capture still on screen and its filtered CSV remains available.

This index follows the Information Commissioner’s published decisions and final reports. These are selected publications. They cannot establish complaint rates or rank institutions. A report naming several institutions appears under each one. Unnamed institutions are excluded from the named count.

Listing dates and verified decision dates are retained separately. Where the source does not provide a verified decision date, it remains unknown. Issues and findings reflect source labels or clearly identified text extraction.

Search covers the saved title, institution, Act sections and summary. The Commissioner’s index sometimes links only to a summary on the listing page. Follow the official search link for those entries. Multiple results may share part of a file number. The linked quarterly statistics describe a broader set of complaints.

## Collection and archive

Schedule: **Weekly** (`43 7 * * 2`, UTC). GitHub schedules are best effort. Scheduled and manual runs collect, validate, commit dated snapshots and deploy. A first code push also collects if no saved dataset exists. Other code pushes rebuild the saved dataset offline.

`data/current.json` contains the latest normalized source records and metadata. `archive/YYYY-MM/*.json.gz` retains distinct captured versions; `data/history.json` lists them. Identical data checks update the check time without manufacturing a change. An initial capture is labelled baseline. Archive data is tracked in Git and does not expire with Actions artifacts. The site has snapshot selection, filtering, source detail, CSV export and an RSS change feed.

The filtered CSV puts direct links in **Original report** and searches in **Official listing search**. One of these two fields is blank on each row. Search links use the public file number or, if absent, the published title. The detail panel, change examples and export apply this rule to every saved version.

The source uses `href="#"` for some titles. The raw JSON preserves `https://www.oic-ci.gc.ca` as the origin for those listings. It cannot identify a document. Deriving search links at display time keeps stored record checksums and history stable. Use the source node ID to count distinct listings. A listing can appear on multiple result pages, so a difference from the source total alone cannot establish that a decision is missing.

### Checking crowded publication dates

Several decisions can share a date. The Commissioner’s site sometimes repeats a listing across page boundaries in both sort orders. On July 11, 2024, that hid [2024 OIC 39](https://www.oic-ci.gc.ca/en/decisions/final-reports/crown-indigenous-relations-and-northern-affairs-canada-re-2024-oic-39) from the ordinary browse results. It is listed in the [final reports index](https://www.oic-ci.gc.ca/en/decisions/final-reports) and the [filtered decision results](https://www.oic-ci.gc.ca/en/decisions?year=2024&search_api_fulltext=39). The listing ID and the linked report page ID can differ.

The collector counts positions per publication date and checks distinct listing IDs. It reads the affected pages in the opposite order. For unresolved dates it tries up to eight official searches for missing final reports using the report year and number. It accepts only a matching report URL on an affected date with an unambiguous public listing ID. The final report date is kept separate from the listing date.

A remaining gap, conflicting copies of a listing or the disappearance of an earlier listing ID blocks publication even when the total is unchanged. Inspect the official listing and the previous capture before accepting any removal. Older snapshots keep their original coverage notes.

The default build needs no network. Failed source validation does not replace the published dataset. Optional `HEALTHCHECKS_PING_URL` sends start/success/failure pings for collection runs; no accuracy email is implied.

```sh
python3 -m pip install -r requirements.txt
python3 scripts/collect.py
node --test tests/*.test.mjs
python3 -m unittest discover -s tests -v
python3 scripts/build.py
```

## Privacy

Search and filters are local to the browser; no upstream request is made by filtering. Public data collection runs in GitHub Actions. The shared CoolCode counter records aggregate page opens, without searches or filter values. The explorer and collector run without Cloudflare changes. To enable shared visit counts and private issue reports, add `atipdecisions` to the existing `coolcode-visitor-api` Worker’s `toolList` and deploy it, if not already registered. See the [batch setup notes](https://github.com/jsdyer/jsdyer.github.io/blob/main/docs/tier1-tools.md).

## Software and attribution

Application code is MIT licensed; upstream data retains its original licence and attribution. Follow the source links for original records and terms.

<!-- schedule-reliability -->
## Schedule reliability

GitHub Actions schedules refreshes through [pages.yml](.github/workflows/pages.yml). GitHub can disable public schedules after 60 days of inactivity. The weekly [schedule guard](.github/workflows/schedule-guard.yml) asks GitHub to keep the listed workflows and the guard itself enabled. It can restore workflows disabled for inactivity, respects manual disables and never collects data.

The [CoolCode VPS watchdog](https://github.com/jsdyer/jsdyer.github.io/tree/main/services/refresh-watchdog) checks the central registry every five minutes. With GitHub App access, it can request an overdue run through GitHub Actions after a grace period. A dispatch alone does not confirm publication. Compare the [run history](https://github.com/jsdyer/atipdecisions/actions) with the [published freshness data](https://coolcode.ca/atipdecisions/data/current.json).
<!-- /schedule-reliability -->
