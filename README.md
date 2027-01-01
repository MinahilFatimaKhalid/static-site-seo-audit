# Static Site SEO Audit

Inspect exported HTML before publishing a website. This free, offline Python CLI reports missing or repeated titles, meta descriptions and canonical tags. It also finds duplicate page titles and flags robots directives that suppress indexing.

Run with Python 3.11 or later:

```sh
python audit.py sample
python -m unittest -v
python audit.py sample --fail-on noindex
```

The last command exits with code 1 because the sample deliberately includes a noindex draft. Omit the flag to report findings without failing a build. Choose your own CI checks because a noindex directive may be intentional and canonical tags are optional for many pages.

The audit reads UTF-8 HTML files and checks their source metadata. It does not execute JavaScript, inspect HTTP headers, measure performance, or claim to predict rankings or indexing. For browser-rendered audits, see [Lighthouse](https://github.com/GoogleChrome/lighthouse). For search guidance, see [Google Search Central](https://developers.google.com/search/docs/fundamentals/seo-starter-guide).

