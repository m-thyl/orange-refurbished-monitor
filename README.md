# Orange Refurbished Monitor

Unofficial Home Assistant integration for Orange Belgium's refurbished console catalog. No browser, external service, access token or separate app required. Read-only stock checks; no automatic purchasing.

## Features

- Individual monitoring of PS5 Slim 1TB, PS5 Slim Digital 1TB/825GB, PS5 825GB and Xbox Series X 1TB black (disc drive only).
- A separate mobile app notification with a direct product link for each newly available model; no repeat while continuously available.
- Optional scene, independent notification and scene switches, configurable targets and 10–600-second interval.
- Start/pause, check now, reset, test notification and live stock test from Home Assistant.
- Automatic recovery with backoff, persisted stock history and pending notifications.
- Live test uses actual Switch Lite or iPhone 13 catalog stock; it does not change production history.

## Installation: Home Assistant 2026.11+

1. Open Settings → Marketplace → Add from link.
2. Enter this public GitHub repository's URL; connect GitHub when prompted.
3. Choose Integration if asked, then install Orange Refurbished Monitor.
4. Open Settings → Devices & services → Add integration → Orange Refurbished Monitor if setup does not open automatically. Restart HA if requested.
5. Choose the Companion app notification service, optional scene, products and interval. The monitor starts paused: turn it on explicitly.
6. For the optional dashboard, open `dashboard-kaart.yaml` on GitHub and paste its contents into a manual dashboard card. Marketplace installs only the integration, not the dashboard card. Adjust entity IDs if HA assigns different ones.

## Testing and updates

Run the ordinary notification test, then **Test volledige voorraadmonitor**. The latter uses actual Orange stock and can really activate your selected scene. With no available test product the test is inconclusive; a successful service call is not a guarantee of push delivery. Check on your phone. Tests work while regular monitoring is paused. See [Dutch documentation](LEESMIJ.md).

Future releases can be installed from Marketplace; restart HA after updates when requested.

## Development / repository setup

Before publishing the first commit, optionally replace manifest documentation, issue tracker and code owner with your repository using `python3 prepare-repository.py OWNER/orange-refurbished-monitor`. Publish the contents of this folder at the root of a **public** GitHub repository; create a release tagged `v3.0.0` from the default branch. For later versions, update `manifest.json` and create a corresponding release. No release ZIP attachment is required.

`python3 test-parser.py` and `python3 test-live-offline.py` run offline regression tests; optionally provide a directory with the four saved catalog HTML files to the second script. Tests run with mocked HA actions, not a live Home Assistant instance.

## Disclaimer

Independent community project, not affiliated with Orange. Availability is inferred from catalog markup and does not guarantee checkout. Use a reasonable interval and respect the retailer's terms. Orange is a trademark of its owner; the included icon is a generic controller placeholder. See `Installeer Orange-logo.sh` for an optional logo replacement before publication, subject to the image's terms. Code: MIT.
