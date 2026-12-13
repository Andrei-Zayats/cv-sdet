# CV website

Personal CV website built with MkDocs Material and published with GitHub Pages.

## Website

https://andrei-zayats.github.io/cv-sdet/

## Publish

In the repository settings, open **Pages** and set **Build and deployment → Source** to **GitHub Actions**. Push or merge changes to `master` to build and deploy the site. You can also start the workflow manually from the **Actions** tab.

## Preview locally

Install [Material for MkDocs](https://squidfunk.github.io/mkdocs-material/getting-started/):

```bash
python -m pip install -r requirements.txt
mkdocs serve
```

Or preview with Docker:

```bash
docker compose up
```

Open http://127.0.0.1:8000/.

## Regenerate CV PDF

After updating the Markdown files in `docs/`, regenerate `docs/SDET_Andrei_Zayats.pdf` (requires LibreOffice and Python dependencies from `requirements.txt`):

```bash
python scripts/generate_cv_pdf.py
```

## Repository traffic

GitHub provides repository traffic under **Insights → Traffic**. It shows repository visitors, views, referrers, popular repository content, and full clones for the last 14 days. Traffic data is available to people with push access to the repository; it does not measure visits to the GitHub Pages website itself.
