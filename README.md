# Web Security Writeups

Public security research notes by **adreanbrera-cmyk**.

I study web application security hands-on, mainly through PortSwigger Web
Security Academy labs, and I publish what I learn here: the vulnerability
class, how I confirmed it, what evidence I collected, and how the issue
should be fixed. Everything in this repository was produced in authorized
lab environments or against systems I control.

## Writeups

| # | Title | Topic | Status |
|---|-------|-------|--------|
| 1 | [Web cache deception via path mapping](writeups/01-web-cache-deception-path-mapping.md) | Web cache deception | Lab solved |
| 2 | [Reading cache behaviour before exploiting it](writeups/02-cache-behaviour-investigation-notes.md) | Web cache deception, investigation notes | In progress |
| 3 | [Reproducing cache deception locally, and proving the fix](writeups/03-reproducing-cache-deception-locally.md) | Local simulator, remediation verification | Complete, tested |

## Certifications

- **Certified Network Security Fundamentals (CNSF)** — Red Team Leaders,
  issued December 26, 2026.
  [Certificate PDF](certifications/certified_certificate.pdf) ·
  [Verify](https://courses.redteamleaders.com/exam-completion/f994b2e512453c0d)

## Tools

- [`tools/cache_headers.py`](tools/cache_headers.py) — a small, dependency-free
  Python utility that reports the caching headers of a URL you own or are
  authorized to test, so you can see whether a response is being stored by a
  shared cache before you draw conclusions about cache behaviour.
  Tests: [`tests/test_cache_headers.py`](tests/test_cache_headers.py).
- [`lab/cache_deception_lab.py`](lab/cache_deception_lab.py) — a local
  simulator of the origin/cache mismatch behind web cache deception, showing
  the leak and verifying the `private, no-store` fix. 14 automated tests in
  [`tests/`](tests/) cover both tools.

## Methodology

- [Authorized testing checklist](methodology/authorized-testing-checklist.md) —
  the scope, evidence, and reporting rules I follow before and during any test.

## Rules I work by

1. **Authorization first.** I only test systems I own, lab environments built
   for testing, or targets covered by a written scope (for example a bug
   bounty program's rules).
2. **Evidence over claims.** A finding is only written up once I can show the
   request, the response, and the difference that proves it.
3. **Honest status.** Solved labs are marked solved; unfinished investigations
   are marked in progress, with what is still unknown stated plainly.
4. **No real user data.** Lab accounts and synthetic data only.

## Contact

Through this GitHub account: [@adreanbrera-cmyk](https://github.com/adreanbrera-cmyk)
