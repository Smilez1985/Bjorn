# Roadmap

Work items only, in thematic sections by priority. No priority tiers: a section
says *why* something stands where it stands, a `P1` does not.

Nothing here is ticked off. Finished work goes to `changelog.md` — a roadmap
full of `[x]` claims "nothing open" after a year and is wrong.

## Blocking — nothing counts as done before this

- [ ] **Confirm the panel with your own eyes**
      The frame is rendered and served (verified: 122×250, complete layout, all
      counters at 0, wireless icon visible), but only the person in front of the
      device can tell whether the panel really shows it and how the red plane
      looks.

- [ ] **Second install without hand work**
      The first run needed four manual steps (GPIO packages, PATH, wireless
      tools, the Python 3.13 modules). All of them are in the installer now, but
      nobody has proven that a fresh card runs through without touching it.

## Core — open

- [ ] **Update check in the operations repo**
      The device should report whether it is behind `upstream/main`, and the
      interface should show it. Applying an update stays an explicit step.

- [ ] **Self-protection for every steal action**
      The recursion guard exists for SSH only. SMB, FTP, RDP and Telnet still
      match any file whose name appears in `steal_file_names`.

- [ ] **Change the login from the web interface**
      Today the password is set on the device. It should be settable where it is
      used, without gaining a second source of truth for the config.

## Later

- [ ] **Remote access over Tailscale**
      Only after the login is verified. An unauthenticated `/reboot` behind a
      tailnet is worse than one on the local network.

- [ ] **Modern vulnerability detection**
      The vulnerability counter rests on open ports and has been `0` in every
      run. Wanted: real checks (NSE, version and CVE matching).

- [ ] **Zombie mechanism upstream**
      Either an action that writes to `data/output/zombies/`, or the field
      disappears from the display.

## Known limitations

- **The zombies counter can never rise.** No action writes to that directory;
  this is upstream behaviour, not damage on this device.
- **The clock comes from the network.** The Zero 2 W has no RTC. Without NTP the
  device runs on whatever date it last saw.
- **One panel type is verified.** `epd2in13b_V4`. Other drivers keep the old
  single-plane path, which has not been tested here.
- **Every frame is a full refresh.** A three-colour panel has no partial update,
  so the display visibly redraws.

## Open ends, named

- **Nothing pushed yet.** The patch series exists only in local commits; the
  installer clones from GitHub and therefore cannot run until it is pushed.
- **The installer has never run.** Syntax checked only. First run is on the
  freshly flashed card and will probably need one fix.
- **`logrotate` covers `service.log` only.** The module logs rotate themselves
  (`RotatingFileHandler`, 5 MB × 2).
