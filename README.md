# usearch

A small OSINT tool that checks whether a given **username** exists across
multiple websites. It is a learning-oriented reimplementation of the core
idea behind tools like Sherlock and Maigret: take one identifier, query many
sites, and infer which accounts exist from each site's response.

> **Educational project.** Built to understand how username-enumeration tools
> work under the hood — HTTP requests, response interpretation, and the
> anti-bot defenses real sites use.

## How it works

For each site, `usearch` builds the profile URL, sends an HTTP GET request,
and decides whether the account exists based on the response. Different sites
need different detection strategies:

- **Status-code detection** — the site returns `200` when the profile exists
  and `404` when it does not (e.g. GitHub, Codeberg).
- **Content detection** — the site returns `200` even for missing profiles (a
  "soft 404"), so the tool searches the HTML body for a marker string that
  only appears on the "not found" page (e.g. Hacker News, whose page contains
  `No such user.`).

Before deciding, the tool guards against being blocked: a `403` (forbidden) or
`429` (rate limited) response is reported as *undetermined* rather than
guessed, so a block is never mistaken for a result.

## Output legend

| Symbol | Meaning                                  |
|--------|------------------------------------------|
| `[+]`  | account found                            |
| `[-]`  | account not found                        |
| `[?]`  | unexpected HTTP status code              |
| `[!]`  | undetermined (blocked or network error)  |

## Requirements

- Python 3.6+
- [`requests`](https://pypi.org/project/requests/)

On Arch-based systems:

```bash
sudo pacman -S python-requests
```

## Usage

```bash
python usearch.py <username>
```

Example:

```bash
python usearch.py torvalds
```

## Adding a new site

Each site is a tuple in the `sitios` list:

```python
(name, url_template, error_text)
```

- `url_template` — the profile URL, with `{}` where the username goes.
- `error_text` — set to `None` to detect by HTTP status code, or to a marker
  string (one that appears **only** on the "not found" page) to detect by
  content.

## Limitations

- **JavaScript-rendered sites.** `requests` does not run JavaScript, so it only
  sees the raw HTML. Sites that render the "not found" message client-side
  (e.g. Reddit) cannot be detected by content this way.
- **Anti-bot protection.** Sites behind services like Cloudflare fingerprint
  the TLS handshake, not just headers, so a spoofed User-Agent is not enough.
  These targets typically return `[!]`.
- **Rate limiting.** Running the tool repeatedly from the same IP in a short
  time can trigger temporary blocks. Query sparingly.
- **Username false positives.** The same username on two sites is not proof of
  the same person. Every hit is a lead to verify manually, not a conclusion.

## Roadmap

- Asynchronous requests to query all sites in parallel.
- Rotating User-Agents.
- A larger, maintained site list.

## Disclaimer

This tool is intended for legitimate use only: auditing your own digital
footprint, authorized security assessments, and research on publicly relevant
accounts. Using it to locate, profile, or track private individuals without
their consent may constitute harassment or doxxing and is illegal in many
jurisdictions. You are responsible for how you use it.
