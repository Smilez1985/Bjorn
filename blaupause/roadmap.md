# Roadmap

Work items only, in thematic sections by priority. No priority tiers: a section
says *why* something stands where it stands, a `P1` does not.

Nothing here is ticked off. Finished work goes to `changelog.md` — a roadmap
full of `[x]` claims "nothing open" after a year and is wrong.

## Blocking — nothing counts as done before this

- [ ] **Second install without hand work**
      The first run needed four manual steps (GPIO packages, PATH, wireless
      tools, the Python 3.13 modules). All of them are in the installer now, but
      nobody has proven that a fresh card runs through without touching it.
      Next step: flash a second card, run the installer, compare.

## Core — open

- [ ] **History store: know what changed, not just what is**
      Today every scan overwrites `netkb.csv`; "new" means "not in the file yet".
      Design section 8 fixes the shape: SQLite in `data/state/bjorn.db`, WAL
      mode, plus a Markdown snapshot for humans and backups.
      Next step: schema and writer, then fill it from the orchestrator run.

- [ ] **Change detection on top of the store**
      With the store in place, a run has to be compared to the previous one:
      host new or gone, port opened or closed, CVE new, credential new.
      Next step: one diff function per entity, called at the end of a run.

- [ ] **Web page "history"**
      Per host: first and last sighting, open ports now against the previous run,
      CVEs and credentials with their dates, and a one-line summary of the last
      two runs.
      Next step: JSON endpoint first, page second — the data has to be right
      before it is pretty.

## Later

- [ ] **Update check in the operations repo**
      The device should report whether it is behind `upstream/main`, and the
      interface should show it. Applying an update stays an explicit step.

- [ ] **Self-protection for every steal action**
      The recursion guard exists for SSH only. SMB, FTP, RDP and Telnet still
      match any file whose name appears in `steal_file_names`.

- [ ] **Pacing and rate limits**
      Bjorn hammers: 40 threads, no delay, no backoff. Against real hardware that
      means lockouts. A configurable pause per host and service would make it
      usable on networks that are not a lab.

- [ ] **Change the login from the web interface**
      Today the password is set on the device. It should be settable where it is
      used, without gaining a second source of truth for the config.

- [ ] **Remote access over Tailscale**
      Only after the login is verified. An unauthenticated `/reboot` behind a
      tailnet is worse than one on the local network.

## Known limitations

- **The clock comes from the network.** The Zero 2 W has no RTC. Without NTP the
  device runs on whatever date it last saw.
- **One panel type is verified:** `epd2in13b_V4`. Other drivers keep the old
  single-plane path, which has not been tested here.
- **Every frame is a full refresh.** A three-colour panel has no partial update,
  so the display visibly redraws; the interval is a setting.
- **Telnet and FTP are museum pieces.** Both work, both are almost never exposed
  in a home network, so the actions mostly report failure.
- **The scanner only looks at ports it saw.** A service that opens later is
  missed until the next full scan.

## Open ends, named

- **No tests for the actions.** The orchestrator, the connectors and the display
  math have no automated check; every verification so far was manual against a
  live device.
- **The installer has run once.** It needed four corrections during that run.
- **`logrotate` covers `service.log` only.** The module logs rotate themselves
  (`RotatingFileHandler`, 5 MB × 2).
