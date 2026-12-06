# Stuart Asiimwe portfolio

The live site is [www.stuartasiimwe.com](https://www.stuartasiimwe.com/).
Edit `domain/` on `deploy/domain` for production site changes. The HTML
files on `main` are an older snapshot.

## Deploy

A push to `deploy/domain` runs **Publish Workers** in GitHub Actions.
It deploys `portfolio-production` and checks the public homepage, contact
form, and sitemap. The GitHub `domain-publishing` environment supplies the
Cloudflare API token. The Turnstile secret is stored on the production Worker.

The separate [preview](https://portfolio-preview.stuartasiimwe7.workers.dev/)
uses the `preview/cloudflare-workers` branch. Deploy it manually with Wrangler
from that branch using `wrangler deploy --keep-vars`. Its Turnstile secret is
stored on the preview Worker, and its static assets send a `noindex` header.
Before releasing preview changes, apply the relevant edits to `deploy/domain`
using the production hostname and Turnstile site key.

## Roll back

For a code regression, revert the relevant commit on `deploy/domain` and push.
For an immediate rollback, deploy a known good version of `portfolio-production`
in Cloudflare and follow up with the corresponding Git revert.

The custom domain still has a proxied GitHub Pages DNS origin. In an outage,
disabling the `www.stuartasiimwe.com/*` Worker route exposes the retained
`stuartasiimwe7/stuartasiimwe.com` GitHub Pages build. Treat this as a static
fallback. Its contact form can depend on the Worker. Verify the homepage
and contact options before relying on it.

**Publish Portfolio** on `deploy/portfolio` is a separate GitHub Pages workflow.
