# Design — Bjorn on the Pi Zero 2 W

What this project is, why it is built this way and where its limits are.
Evidence and measurements belong in commit messages, not here.

## 1. Relationship to upstream

A fork of [infinition/Bjorn](https://github.com/infinition/Bjorn), base
`42f1dc3`, version 1.0.0 alpha 2. Deliberately thin.

**Purpose:** run Bjorn on a Pi Zero 2 W with a three-colour panel and close the
remote-access holes, without losing the connection to upstream.

**Not the goal:** rewriting Bjorn. What upstream solves stays upstream.

The **installer** (`install/install-bjorn.sh`) belongs here: it sets Bjorn up
and is useless without Bjorn. What does not set Bjorn up — update check,
Tailscale, operational monitoring — lives in a separate operations repository.

### Branch model

| Branch | Role |
|---|---|
| `main` | mirror of `upstream/main`, fast-forward only, never edited |
| `zero2w-hw` | the upstreamable patch series: few, separate, individually justified commits |
| `entwicklung` | our development line; carries `zero2w-hw` plus the blueprint and everything not (yet) upstreamable |

Keeping up with upstream:

```sh
git fetch upstream
git rebase upstream/main zero2w-hw
```

If a patch no longer applies because upstream solved it, drop the patch rather
than resolving it — that is the point of keeping them separate.

Rule: a patch that could go upstream is built in `zero2w-hw` first and merged
into `entwicklung` afterwards — never the other way round. A rebase onto
`upstream/main` has to run without manual work; if it does not, the patch was
too large.

## 2. Hardware

The Pi Zero 2 W needs **no** change: same armhf userland, same GPIO header,
same 512 MB as the Zero W. Anyone looking for a difference here is looking in
the wrong place.

The **panel** needed the change: the three-colour version of the 2.13 inch
display (`epd2in13b_V4`) is missing upstream, and its driver expects two
buffers.

### Display: capability instead of name

The driver announces its type through a module constant:

```python
DUAL_PLANE = True
```

`epd_helper` reads that constant and, when present, passes a second plane to
`display(black, red)`. Drivers without the flag keep the existing single-plane
path unchanged. Behaviour therefore hangs on a property of the driver, not on a
list of file names that somebody has to maintain.

The second plane is used for three values only (vulnerabilities, credentials,
zombies) and only when they are not `0`. Everything else stays black — red
areas on e-ink cost contrast elsewhere.

## 3. Security concept

Bjorn is an offensive tool with a web server. Both together mean: whoever
reaches the server can drive the device (`/reboot`, `/shutdown`,
`/clear_files`, `/restore`, `/execute_manual_attack`).

1. **Access only with a login.** HTTP Basic auth on every GET and POST,
   compared with `hmac.compare_digest` so response timing does not leak the
   password.
2. **When in doubt, deny.** With authentication enabled and no password set,
   every request is refused and the reason logged. An unconfigured device is
   unusable over the network, not open.
3. **Static files from `web/` only.** Everything else in the working directory
   (`data/` with loot and credentials, `config/`, `backup/`, `.git`, the Python
   sources) is unreachable over HTTP.
4. **Remote access comes after authentication.** A Tailscale connection to an
   unprotected interface attaches the device to a whole network, not to one
   machine. The order is part of the concept, not a preference.
5. **No secrets in the repository.** Passwords, keys and home-network addresses
   belong to the install on the device, not to a file that gets pushed.

## 4. Self-protection

A device scanning the network it sits in has to exclude itself. Two locks
apply: the MAC blacklist (existing, own wireless address) and the IP blacklist
(new, all own IPv4 addresses, resolved at startup).

The second one is necessary because a host scanned before the device had an
ARP entry for itself ends up in the NetKB **without a MAC** — the MAC lock
cannot catch it. That is exactly how the device brute-forced its own SSH and
copied its own loot.

**Loot recursion:** when searching for files, paths already inside a loot
folder are skipped. Without that, every scan copies the previous scan's loot
and the folders get deeper on every run.

## 5. Logging

Bjorn writes its module logs to **`data/logs/`**, inside the project's data
directory, not to `/var/log`. That stays, deliberately: on systems with a
volatile system log (DietPi's `ramlog` puts all of `/var/log` into RAM) the
evidence is gone after the next reboot. The logs this project's findings came
from live exactly there.

The **service output** follows the same rule: the systemd unit writes with
`StandardOutput=append:…/data/logs/service.log` instead of only to the journal.
Traceability then hangs on our unit, not on the host's log policy;
`journalctl -u bjorn` stays available on top.

**Cap:** `logrotate` 5 MB × 2 for `service.log`, the same bound as the module
logs (`RotatingFileHandler`, 5 MB × 2). Without a cap the file grows without
limit on a card that is supposed to last years.

**Rule:** whoever looks for logs looks in `data/logs/`. Whoever wants them
elsewhere changes the unit — not the operating system. An adaptation that
rebuilds the host's `/var/log` is not a Bjorn adaptation.

## 6. Zombies

A zombie is a host whose SSH credentials work. `actions/zombify_ssh.py` records
it: it appends one timestamped line to `~/.bjorn_zombie` on the host and writes
`data/output/zombies/<ip>.json` locally, one file per host. The counter on the
display counts those files, so it reports something true now.

**Deliberately not a backdoor:** no persistence, no tunnel, no remote control.
The marker proves the access still works and disappears with the user's home
directory. Recording is idempotent — an existing record is left alone, so a host
does not inflate the counter on every run.

## 7. Deliberately not solved here

- **The clock.** The Zero 2 W has no RTC; time has to come from the network.
  That is an install concern.
- **Update check and Tailscale.** Separate operations repository, so they do
  not block the upstream merge.

## 8. Working rules

- **Design first.** Changing something described here means changing this
  document first.
- **Blueprint:** `design.md` (what and why), `roadmap.md` (what is next),
  `changelog.md` (what happened). None of them is a work log.
- **Changelog** per keepachangelog.com, **without an `Unreleased` block** —
  open work lives in the roadmap, not twice.
- **Language follows the original repository: English leads.** `blaupause/*.md`
  is English, the German counterpart sits next to it as `*-de.md`. Same rule as
  the other projects (README.md / README-de.md).
- **A version bump never breaks a running installation.** A release changes
  existing installs through the installer, never through a note.
- **Release cuts are tagged, intermediate states are not.** Internal series
  `v0.1.0-alpha.1`, `-alpha.2`, …; a given commit is only tagged once it has
  run on real hardware. Devices pick the highest `vX.Y.Z` tag with `sort -V`
  (otherwise `v1.9.0` beats `v1.10.0`). Tags are immutable: a mistake gets a
  new patch release, never a moved tag.
