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

- [ ] **Affected ranges per CVE, so "confirmed" becomes possible**
      `advisor.py` hands out "unverified" and "conditional" only, because the
      version range a CVE affects is missing - without it every "confirmed" would
      be a guess. NVD carries the ranges per CPE.
      Next step: fetch once per CVE, cache in the history database, compare
      against the version nmap reported.

- [ ] **A recommendation catalogue (`advice.json`)**
      Product and, where needed, CVE map to a concrete action. Deterministic,
      offline, reviewable in a diff - and it cannot invent a step.
      Next step: start with the products this network actually has (Samba,
      OpenSSH, Dropbear, Pi-hole FTL, printers, FRITZ!Box).

- [ ] **Tip in the display bubble**
      The bubble already renders a wrapped sentence; when findings are open it
      should carry the top recommendation instead of a film quote.
      Next step: hand the advice to `bjornsay` once per frame.

- [ ] **Findings with advice in the web interface**
      Per host: tier, CVE, score and the action, not just a number.
      Next step: extend `/history` by the advice lookup and render it.

- [ ] **Optional AI layer: two endpoints, no third**
      `advice.json` decides; a model may add one explainable sentence. Two code
      paths cover everything: OpenAI-compatible (`/chat/completions`) for OpenAI,
      DeepSeek, OpenRouter, LM Studio and any Ollama in the network, and
      Anthropic-compatible (`/v1/messages`).
      Next step: an `advisor.py` with `recommend()` from the table and
      `explain()` through the model, off by default, key from the environment.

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
- **The first run counts everything as new.** With no predecessor there is
  nothing to compare; the change count of run one is simply every finding.
- **The scanner only looks at ports it saw.** A service that opens later is
  missed until the next full scan.

## Open ends, named

- **No tests for the actions.** The orchestrator, the connectors and the display
  math have no automated check; every verification so far was manual against a
  live device.
- **The installer has run once.** It needed four corrections during that run.
- **`logrotate` covers `service.log` only.** The module logs rotate themselves
  (`RotatingFileHandler`, 5 MB × 2).
