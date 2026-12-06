# Stuart Asiimwe portfolio

The live site is [www.stuartasiimwe.com](https://www.stuartasiimwe.com/).
Edit `domain/` on `main` for production site changes. The root HTML
files are an older snapshot and are outside the Worker asset directory.

## Deploy

A push to `main` runs **Publish Workers** in GitHub Actions.
It deploys `portfolio-production` and checks the public homepage, contact
form, and sitemap. The GitHub `domain-publishing` environment supplies the
Cloudflare API token. The Turnstile secret is stored on the production Worker.

## Roll back

For a code regression, revert the relevant commit on `main` and push.
For an immediate rollback, deploy a known good version of `portfolio-production`
in Cloudflare and follow up with the corresponding Git revert.

The former portfolio is published separately at [stuartasiimwe7.github.io](https://stuartasiimwe7.github.io/). Edit `portfolio/` on `deploy/portfolio` and push to run **Publish Portfolio** on GitHub Pages.
