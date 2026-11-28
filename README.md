# GoReallyBig Group

**It's not just words. It's a way of life.**

GoReallyBig Group is the parent brand behind a growing portfolio of digital businesses and products. This website introduces the thinking behind GoReallyBig, showcases its business lines, and connects visitors to each product's own website or application.

The idea is straightforward: **make big ideas feel less intimidating and more doable.** Because all big things usually start small.

**Repository:** [GoReallyBig-GRB/grb-group-lp](https://github.com/GoReallyBig-GRB/grb-group-lp)  
**Live corporate domain:** [goreallybig.com](https://goreallybig.com)  
**Hosting:** Cloudflare Pages (`grb-group-production`, main)

## The GoReallyBig portfolio

| Business / product | Focus | Destination |
| --- | --- | --- |
| **GoReallyBig Websites** | Professional websites for businesses seeking credibility, visibility and customer enquiries | [websites.goreallybig.com](https://websites.goreallybig.com) (live; migration verified) |
| **JobPunter** | Job discovery, evidence-based opportunity matching, application preparation and career workflow management | Coming soon; intended hostname `jobpunter.goreallybig.com` |
| **Uuda Studio** | Browser-based professional audio editing and processing, AI voiceovers and collaborative remote audio production | Coming soon; intended hostname `uudastudio.goreallybig.com` |

**GoReallyBig Websites** designs professional, mobile-first websites that help businesses look credible, be discovered online and turn visitors into enquiries.

**JobPunter** helps job seekers find relevant opportunities, assess their fit against real experience, prepare applications, and manage their job-search process. It is a job-hunting product, not the Group website.

**Uuda Studio** is an audio production and editing workspace, **not a music-production DAW**. Its product direction includes professional audio editing and processing, connected sound/FX libraries, AI voiceovers, remote voice-talent recording with client monitoring, and recording sessions with remote co-hosts or guests for podcast and radio use cases.

These products maintain their own identity and destinations. The Group website is the umbrella introduction, not a replacement for their product sites.

## Site experience and content

This repository implements a responsive, single-page corporate landing page with navigation that jumps directly to four sections:

1. **Home** — the GoReallyBig identity and the oversized child-and-adult illustration, expressing imagination, possibility and the confidence to begin.
2. **Our Background** — “Everything big starts somewhere,” supported by a Rubik's cube and die representing puzzles, complexity, curiosity and taking a chance.
3. **Our Work** — prominent portfolio showcases with real product imagery and outbound links to GoReallyBig Websites, JobPunter and Uuda Studio.
4. **Our Mission** — an optimistic closing statement illustrated by the seated child looking back and smiling.

The visual language uses the GoReallyBig logo, deep blue, bright blue, lime green, generous whitespace, large typography and carefully composed artwork. The tone is professional, confident, relaxed and matter-of-fact, without sales-heavy corporate language.

### Interactive hero

On supported desktop screens, the opening hero uses a **native-scroll, sticky image reveal**. As the visitor scrolls, the illustration moves upward while the hero's copy remains stationary. When the artwork reaches the CTA area, the page continues into the next section. Scrolling upward reverses the effect.

The interaction uses ordinary browser scrolling rather than intercepting wheel or touch events. Smaller screens and users who prefer reduced motion receive a non-animated layout.

## Technical overview

- **Stack:** static HTML, CSS and vanilla JavaScript; no framework or package manager is required by the current repository.
- **Entry point:** `index.html` contains semantic page markup; `assets/site.css` contains the consolidated responsive styles, and `assets/site.js` contains the navigation and scroll interactions.
- **Assets:** `assets/`, containing brand logos, hero illustrations, portfolio screenshots and other site images.
- **Navigation:** same-page anchor links; business links open the associated destinations.
- **Responsive behavior:** CSS layouts for desktop and smaller screens, mobile navigation, and horizontal viewing of JobPunter's phone screenshots on narrow devices.
- **Accessibility consideration:** reduced-motion support for visitors who request it.

### Repository structure

- `index.html`, `assets/site.css`, `assets/site.js`: public static frontend.
- `assets/`: optimized artwork and portfolio imagery.
- `_headers`, `robots.txt`, `sitemap.xml`: production security and SEO controls.
- `.github/workflows/`, `tests/`: release validation and scheduled availability checks.
- `docs/`: internal acceptance and operational evidence; excluded from public deploy.

No frontend package manager is required. A read-only CI browser/static regression workflow validates the release candidate.

## Run locally

No installation or build step is needed for the current static site. You can open `index.html` directly in a browser. For a local server, from the repository root run:

```bash
python -m http.server 8000
```

Then open `http://localhost:8000`.

## Live deployment and domain responsibilities

| Host | Service | Branch |
| --- | --- | --- |
| `goreallybig.com` | `grb-group-production` Pages | main |
| `www.goreallybig.com` | Cloudflare permanent redirect to apex, preserving path and query | — |
| `staging.goreallybig.com` | `grb-group-staging` Pages; noindex | staging |
| `websites.goreallybig.com` | Dedicated Websites Worker | separate repository |

Production build command copies only index.html, _headers, robots.txt, assets and sitemap.xml into dist. No frontend dependencies or secrets are needed. Staging is separate and must never receive production indexing or product-link settings.

The root cutover and live browser/SEO regression passed on 2026-11-28 (CI 46188011521 attempt 3). See [operational handoff](docs/production-operations.md) for exact evidence, monitoring and rollback. The Websites migration and lead acceptance were completed separately.

## Maintenance guidance

- Keep product descriptions and links aligned with the actual business lines.
- Preserve the original logos and product screenshots as source assets; do not casually replace them with generic stock imagery.
- Check desktop and mobile composition after modifying the hero artwork, sticky scroll logic, typography or card sizing.
- Ensure image paths match files in `assets/` exactly, including filename case.
- Test navigation and external links before each release.
- Use pull-request review for material UI and production-domain changes; do not create deployment branches without project authorization.


## Staging environment

The Group landing page has a dedicated Cloudflare Pages project for staging:

- **URL:** [staging.goreallybig.com](https://staging.goreallybig.com)
- **Pages project:** `grb-group-staging`
- **Pages fallback:** `grb-group-staging.pages.dev`
- **Source repository:** `GoReallyBig-GRB/grb-group-lp`
- **Deployment branch:** `staging` (changes to this branch automatically publish to staging; `main` serves the independent production project)
- **Build:** static site with no build command; output directory `.`

The root domain `goreallybig.com` is **not** connected to this staging Pages project. Staging is intended for pre-production checks. The independent production Pages project is active at the apex.

## Current project state

The deployed production release is reconciled from staging into main, with the original PNG sources retained in Git history. Main is configured for indexing on the canonical Group domain; staging remains noindex. Staging is unchanged. Production product showcases use non-interactive Coming soon labels until verified public destinations are approved.

---

**GoReallyBig Group**  
*Everything big starts somewhere.*


## Mobile release hardening (November 2026)

- Reserved intrinsic `width` and `height` for every page image to prevent content jumping during lazy loading.
- Converted large showcase, hero, and production screenshots to optimised WebP while retaining visual source files in Git history.
- Horizontal JobPunter gallery supports touch swipes, keyboard focus, and arrow keys.
- Removed unused historic selectors and declarations shadowed by the same selector in the same media context; retained desktop cinematic-scroll geometry.
- Staging preserves `noindex` in both HTML and `_headers`. Production rollout must review `robots.txt`, `_headers`, canonical/OG URLs, and outbound product links separately.
