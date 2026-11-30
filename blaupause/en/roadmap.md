# Roadmap

Work items only — what comes next, by priority, short, with a goal.
Open items live here and **not** in the changelog.

## P1 — before the device counts as done

- **Apply the patch series to the device and measure it.** Goal: the service
  starts with the unchanged `shared.py` logic, the panel shows a complete
  image, no `imagegen` error in the logs.
- **Set a password and check the login in daily use.** Goal: no answer without
  a login, every page as before with one.
- **Clear the device's own leftovers from the NetKB.** Goal: entries under its
  former addresses disappear from `netkb.csv`, so the display stops counting
  ghost targets.

## P2 — next

- **Update check in the operations repo.** Goal: the device reports whether it
  is behind `upstream/main` and shows it in the interface; applying stays an
  explicit step.
- **Self-protection for all steal actions.** Goal: the recursion guard also
  covers SMB, FTP, RDP and Telnet, not just SSH.
- **Change the login from the web UI.** Goal: user and password can be set
  without editing a file on the device.

## P3 — later

- **Remote access over Tailscale.** Goal: access from outside, once the login
  exists and has been verified.
- **Modern vulnerability detection.** Goal: the vulnerability counter rests on
  real checks (NSE, version and CVE matching) instead of open ports; today it
  is permanently `0`.
- **Propose a zombie mechanism upstream.** Goal: either a real action that
  writes to `zombies/`, or the field disappears from the display. A counter
  that can never rise is a lie on the screen.

## Ideas, not decided

- Show the network time on the panel (makes it obvious when the clock is off).
- Separate switch for the three red values.
