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

- [ ] **Assess what nmap only lists**
      Twelve hosts answer on :80, five on :443, two on :445, four on :53 - and none
      of them is assessed. The scanner knows versions, not configurations.
      Order by what this network actually has:
      1. **Web and TLS** (12 + 5 hosts): negotiated protocol, certificate (expiry,
         self-signed, SAN), security headers, whether an admin surface answers
         without login. Bigger surface than everything else combined.
      2. **SMB** (2 hosts): signing required, SMB1 accepted, guest access. Since
         Windows 11 24H2 signing is mandatory, "not required" is a finding, not a
         grey area - and NTLM relay is the realistic attack in a home network.
      3. **DNS** (4 resolvers): open recursion, DNSSEC validation, rebinding.
         Whoever owns DNS owns the network without a single CVE.
      4. **Discovery beyond nmap**: mDNS/SSDP (Matter 5540, Home Assistant, MQTT,
         Ollama 11434, Docker 2375) - services nmap never sees without a port list.
      5. **SSH hardening** (5 hosts): KEX/MAC algorithms and strict-kex, separate
         from the version. Terrapin and regreSSHion showed both matter.
      Every check stays non-invasive: handshake, header, negotiation. No login, no
      exploit, no write.

- [ ] **A found Ollama as a finding on the findings page**
      Discovery works and reports in its own JSON, but an open Ollama is not yet
      listed next to the other findings - it belongs there, it is a finding like
      any other.

- [ ] **The AI layer against a real model**
      Built and tested against a local stand-in; the request shape, both dialects
      and the refusal to decide are covered. Missing: one run against a real
      endpoint (Ollama or a hosted API) to judge whether the sentence is any good.
      Next step: point `ai_basis` at an Ollama in the network and read ten
      explanations.

## Later

- [ ] **Update check in the operations repo**
      The device should report whether it is behind `upstream/main`, and the
      interface should show it. Applying an update stays an explicit step.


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
- **A lockout still sleeps all threads of that target.** Other hosts keep
  working now, but the target itself is idle until the pause expires.
- **The scanner only looks at ports it saw.** A service that opens later is
  missed until the next full scan.

## Open ends, named

- **Most actions have no tests.** Covered so far: the steal filter, the pacing,
  the host pool and the orchestrator's wiring. The connectors themselves and the
  display math are still checked by hand against a live device.
- **The installer has run once.** It needed four corrections during that run.
- **`logrotate` covers `service.log` only.** The module logs rotate themselves
  (`RotatingFileHandler`, 5 MB × 2).
