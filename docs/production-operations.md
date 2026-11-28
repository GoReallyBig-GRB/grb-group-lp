# Group production operations and release handoff

## Verified production release (2026-11-28)

- Application release: 17129422cf6fdc0f27bd295e2e87def38b9e5b69; Pages deployment 79a3a6d0-37ec-4197-b005-23d5bacc48b8.
- Root DNS and certificate validation: active. WWW redirect: 301, exact hostname, path/query preservation, rule e84a3a2350284b9d87376e716f5ee5f9, ruleset 8d43f5c2f1344a02a155f19c54fb3a4a.
- Five viewport and cinematic QA: run 46187354853. Final public smoke: run 46188011521 attempt 3; root, WWW, SEO, assets, staging noindex and Websites read-only API checks passed.
- Staging preserved at 1e88de17df7248e1d63f214c9e3cdb7d32420012. Dedicated Websites Worker binding remains f098697a24700e32d4e1381b676b7ebfc5f75d93. All unrelated DNS and ten mail-related records preserved through cutover.
- Production product showcases are non-clickable Coming soon until verified public product launch. Do not expose test services.

## Monitoring

`.github/workflows/availability.yml` performs a read-only endpoint check every six hours (23 minutes past each six-hour UTC boundary), and on changes to its own files or manual dispatch. It validates root content, robots/sitemap, exact WWW 301 preserving path and query, staging noindex, Websites endpoint and GET lead validation. One retry limits transient false alarms. No browser installation, lead creation, account secrets, or paid Cloudflare upgrade. GitHub Actions notification delivery depends on account notification preferences and available Actions quota; scheduled jobs can be delayed and do not replace minute-level independent uptime monitoring. Initial workflow run must pass before marking enabled monitoring verified. For urgent incident alerts, configure the existing external uptime-monitoring account separately if available.

## Analytics and performance

Existing automatic zone-level Web Analytics property retained, with staging separate. Public smoke confirmed injected production beacon. Cloudflare GraphQL, filtered to apex and post-cutover time, returned 2 page-load events. Initial mobile Web Vitals group has 1 measurement each of LCP/CLS/INP (raw API P75 LCP 1720000, CLS 0, INP 8000); sample too small for representative field assessment, no desktop sample yet. Review once real traffic accumulates; no speed redesign based on a single sample.

## Account-dependent follow-up

- Corporate email: footer mailto validated and mail DNS preserved. Actual inbound/reply using info@goreallybig.com requires mailbox access or owner confirmation.
- Google Search Console: sitemap publicly serves https://goreallybig.com/sitemap.xml. No Google verification TXT found in DNS; this does not prove no existing property (other verification methods possible). Owner should open Search Console, select the existing property if verified or add a Domain property and use Google's generated TXT, then submit sitemap. Do not invent a verification token.
- Legacy URLs: original root was a single-page Websites site. The root must now serve Group. Group provides three links to the dedicated Websites site; old fragment bookmarks cannot be server-side redirected because fragments are not transmitted. No known verified legacy path inventory or traffic evidence supports broad redirects. Review Search Console 404s after launch, add only evidence-backed redirects; never redirect the entire apex to Websites.
- Record sufficient field Web Vitals and availability alert delivery as operational follow-up rather than blocking already accepted static release.

## Rollback

If apex fails: remove only new WWW redirect rule/ruleset as applicable; detach Group apex domain, remove only its Pages CNAME, restore original Websites Worker apex/WWW bindings (PUT Worker domains with host, service goreallybig-website, zone ec2686ef5e4ecc803738e2fa8265384d, enabled true, previews false). Remove only redirect dummy A at WWW before restoration. Verify original routing, dedicated Websites binding, all mail records and staging. During cutover rollback was successfully executed twice. Do not modify the Websites repository or other product repositories under Group scope.

## Ownership and next release

Main is production; staging stays independently configured. No new branches without approval. Do not blindly merge staging-specific noindex/preview settings onto main. Product activation is a separate authorized release after that product's own readiness acceptance.
