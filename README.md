# grenke Issued Bonds dashboard

An interactive dashboard of the bonds publicly issued by the grenke group: maturity wall, funding mix, coupon vs. maturity, bond inspector, timeline, issuance by vintage, coupon cost and a full sortable table. Filters for status, issuer, currency and ESG label apply to every chart.

## How it stays up to date

`.github/workflows/deploy.yml` publishes the site on every change and refreshes the data **once a month, on the first working day after month-end** (06:30 UTC). On that run it calls `scripts/update_data.py`, which:

1. reads grenke's [Issued Bonds page](https://www.grenke.com/en/investor-relations/debt-capital/issued-bonds/) and rewrites `data/bonds.json` if a bond was added or removed;
2. takes the [ECB reference rates](https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist-90d.xml) of the last fixing of the previous month (month-end) into `data/fx.json` (used for EUR equivalents);
3. stamps `data/meta.json` with the time of the check.

If the page can't be read or suddenly lists far fewer bonds, the script stops without touching the data and GitHub emails you that the run failed.

It then rebuilds `share/grenke-issued-bonds.html` (`scripts/build_share.py`), a single file you can email. Each time someone opens it, it loads the latest `data/*.json` from this repo, so old copies stay current; offline it shows the data it was built with and says "Offline copy".

To refresh and republish by hand: **Actions → Update data and publish site → Run workflow** (a manual run always runs and still uses the previous month-end FX).

## Install as an app

The site is installable: on a phone, open it and choose **Add to Home Screen** (Safari: Share → Add to Home Screen; Chrome: ⋮ → Add to Home screen / Install app); on a computer, use the install icon in Chrome's or Edge's address bar. It then opens in its own window and works offline with the last data it loaded (`manifest.webmanifest`, `sw.js`, `icons/`).

## Files

| Path | What it is |
|---|---|
| `index.html` | The whole dashboard (HTML, CSS, JS; d3 loaded from cdnjs) |
| `data/bonds.json` | One row per bond, as listed on grenke.com |
| `data/fx.json` | ECB euro reference rates for the currencies in use |
| `data/meta.json` | Last check / last change timestamps |
| `scripts/update_data.py` | The refresh script |
| `scripts/build_share.py` | Builds the shareable single-file version |
| `share/grenke-issued-bonds.html` | The shareable file (download it from here to send) |

Amounts are nominal, not market value. Indicative analysis, not an official grenke publication.

## Checks

`tests/check_dashboard.py` opens the page in headless Chromium and compares the KPI cards, table totals, simulator results and concentration figures with values computed independently in Python from `data/*.json` (17 checks). Run it with a local copy of `d3.min.js`:

```
pip install playwright && playwright install chromium
python tests/check_dashboard.py path/to/d3.min.js
```

A backup of the version before the analysis upgrade is on the `backup-v1` branch.
