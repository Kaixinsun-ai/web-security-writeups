# Authorized testing checklist

The rules I apply before, during, and after any security test. Written for
my own lab and bug-bounty work; published so anyone reviewing my writeups can
see the constraints the work was done under.

## Before testing

- [ ] The target is mine, a purpose-built lab, or covered by a written scope
      (bug bounty program rules, signed engagement, explicit permission).
- [ ] I have read the scope: in-scope assets, out-of-scope assets, allowed
      techniques, and any rate or traffic limits.
- [ ] I use test accounts and synthetic data only — never real user data.
- [ ] I know how to stop: which requests to avoid, and who to contact if
      something breaks.

## During testing

- [ ] Stay inside the defined scope; if a technique would touch an
      out-of-scope asset, stop and re-check authorization.
- [ ] Prefer read-only proof. Demonstrate impact with the minimum access
      needed (for example, my own test account's data, not another user's).
- [ ] Record evidence as I go: exact request, response status and headers,
      timestamps, and what changed between the control request and the test
      request.
- [ ] Distinguish observation from conclusion. A header, an error, or a
      timing difference is an observation until a second request confirms it.
- [ ] No denial-of-service, no brute-forcing real credentials, no social
      engineering, unless the written scope explicitly allows it (it usually
      does not).

## After testing

- [ ] Write up only what the evidence supports; mark unfinished work as
      in progress.
- [ ] Include remediation guidance, not just the attack.
- [ ] Report through the channel the scope defines (program platform,
      security contact, disclosure policy) before publishing details.
- [ ] Remove any test data or accounts I created where the scope asks for it.

## Reporting template I use

1. Summary — one or two sentences: what, where, impact.
2. Affected asset and the authorization/scope it was tested under.
3. Steps to reproduce, with exact requests.
4. Evidence — responses/headers that prove the issue, plus the control case.
5. Impact — what an attacker gains, stated without exaggeration.
6. Remediation — the concrete fix and how to verify it.
