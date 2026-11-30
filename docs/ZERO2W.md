# Bjorn on the Pi Zero 2 W — what this fork changes

Upstream: [infinition/Bjorn](https://github.com/infinition/Bjorn) · base commit `42f1dc3` · version 1.0.0 alpha 2

This fork is deliberately thin. `main` tracks upstream one to one, all work
lives on `zero2w-hw` as a short, separate patch series, so that an upstream
merge is a rebase and not a rewrite.

## Why a fork at all

The Pi Zero 2 W needs no code change: same armhf userland, same GPIO header,
same 512 MB. What did need a change is the panel and the security posture.

| Patch | Reason |
|---|---|
| `epd: support the 2.13" V4 three-colour panel` | Upstream ships `epd2in13`, `_V2`, `_V3`, `_V4` and `epd2in7`. The three-colour V4 panel (`epd2in13b_V4`) is missing, and its driver needs two buffers. Without this the only way to get a picture was to replace `display.py` wholesale, which is how features got lost. |
| `web: require a login and stop serving the working directory` | The web UI had no authentication and `SimpleHTTPRequestHandler` served the whole working directory: cracked credentials, loot and logs were readable over HTTP, and `/reboot`, `/shutdown`, `/clear_files`, `/restore`, `/execute_manual_attack` were one unauthenticated POST away. |
| `scanner: stop attacking yourself and stop nesting the loot` | Hosts scanned before the device had an ARP entry for itself have no MAC in `netkb.csv`, so the MAC blacklist missed them. The device brute-forced its own SSH and copied its own loot recursively. |

## Deliberately not fixed here

- **`zombies/` is always empty.** There is no action that writes into it, only
  comment strings mentioning zombies. The counter on the display is dead
  upstream, not damaged on this device.
- **No update check, no Tailscale.** Those live in the separate operations
  repo, because they are not Bjorn code and should not fight the upstream
  merge.
- **The clock.** A Pi Zero 2 W has no RTC; time has to come from NTP. That is
  an install/ops concern, not a code change.

## Installing a new panel type

`epd2in13b_V4` is selected in `config/shared_config.json`:

```json
"epd_type": "epd2in13b_V4"
```

`epd_helper` reads the module level `DUAL_PLANE` flag of the driver module
and, when present, calls `display(buffer_black, buffer_red)`. Drivers without
the flag keep the single-plane path unchanged, so no existing panel changes
behaviour.

## Web access

Authentication is on by default and **fails closed**: with
`web_auth_password` empty the interface refuses every request and logs why.

```json
"web_auth_enabled": true,
"web_auth_user": "bjorn",
"web_auth_password": "<set by the installer>"
```

Static files are only served from `web/`. Everything else answers 404.

## Merging upstream

```sh
git fetch upstream
git rebase upstream/main zero2w-hw
```

If a patch no longer applies because upstream implemented it, drop the patch
rather than resolving it — that is the point of keeping them separate.
