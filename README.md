# Glossy - AI Brochure Maker

> An AI-powered company brochure generator built with Python and Streamlit.

Brochure Maker turns any company website into a polished, downloadable brochure. Give it a company name and its URL, and it scrapes the site, identifies the most relevant pages (About, Careers, etc.), and uses the OpenAI API to write a short, structured brochure — ready to download as Markdown, styled HTML, or PDF.

**Live Demo:** [glossy.streamlit.app](https://glossy.streamlit.app)

![Game Verse Preview](public/preview.png)

---

## Table of Contents

- [Features](#features)
- [Tech Stack](#tech-stack)
- [Getting Started](#getting-started)
- [Project Structure](#project-structure)
- [Deployment](#deployment)
- [Security Considerations](#security-considerations)
- [License](#license)

---

## Features

- **Smart Link Selection** — A lightweight model scans a site's links and picks the ones worth including (About, Careers, Company pages), skipping Terms/Privacy/email links.
- **Structured Brochure Generation** — Produces a consistent brochure with a tagline, overview, offerings, customers, culture, and careers sections.
- **Three Download Formats** — Export as Markdown, a styled self-contained HTML page, or PDF.
- **Editorial HTML/PDF Template** — Custom-designed layout with a signature accent spine, serif headings, and clean typography.
- **Bold, Modern UI** — Hero header, card-style form, and pill buttons built with custom Streamlit theming and CSS.
- **Secrets-Based API Key** — Reads `OPENAI_API_KEY` from Streamlit secrets; no key handling in the UI.

---

## Tech Stack

| Layer           | Technology               | Notes                                                             |
| --------------- | ------------------------ | ----------------------------------------------------------------- |
| UI Framework    | Streamlit                | App interface and theming                                         |
| Language        | Python                   | 3.10+                                                             |
| LLM Provider    | OpenAI API               | `gpt-5-nano` for link selection, `gpt-4.1-mini` for brochure copy |
| Scraping        | Requests + BeautifulSoup | Fetches page links and text content                               |
| Markdown → HTML | `markdown`               | Renders brochure content for HTML/PDF                             |
| HTML → PDF      | WeasyPrint               | PDF export of the styled brochure                                 |
| Package Manager | uv                       | Dependency management                                             |

---

## Getting Started

### Prerequisites

- Python 3.10 or higher
- [uv](https://docs.astral.sh/uv/)
- WeasyPrint's system libraries (needed for PDF export — see below)

### Installation

Clone the repository and install dependencies:

```sh
git clone https://github.com/Shaz-gill/python-ai-brochure-maker.git
cd python-ai-brochure-maker
uv add streamlit openai requests beautifulsoup4 markdown weasyprint
```

WeasyPrint relies on Pango/HarfBuzz for text rendering. Install them separately:

```sh
# macOS
brew install pango

# Ubuntu/Debian
sudo apt install libpango-1.0-0 libpangoft2-1.0-0 libharfbuzz0b
```

If these aren't available, the app still runs — the PDF download button hides itself, and the HTML download can be printed to PDF from any browser.

### Environment Setup

This project uses the OpenAI API. Create an API key at [platform.openai.com](https://platform.openai.com/api-keys), then add it as a Streamlit secret:

```toml
# .streamlit/secrets.toml
OPENAI_API_KEY = "sk-..."
```

Keep this file out of version control (add `.streamlit/secrets.toml` to `.gitignore`).

### Running the App

```sh
uv run streamlit run app.py
```

The app will start at `http://localhost:8501`.

---

## Project Structure

```
├── app.py                    # Streamlit UI
├── brochure.py                # Scraping orchestration, OpenAI calls, HTML/PDF rendering
├── scraper.py                  # Fetches page links and text content
├── requirements.txt            # Dependencies for Streamlit Cloud
├── packages.txt                 # System libraries for Streamlit Cloud (WeasyPrint deps)
└── .streamlit/
    └── secrets.toml              # API key (not committed)
```

---

## Deployment

The app is designed to deploy directly to [Streamlit Community Cloud](https://share.streamlit.io):

1. Push the repository to GitHub with all files above at the root.
2. Create the app on Streamlit Cloud, pointing at `app.py`.
3. Add `OPENAI_API_KEY` under **Settings → Secrets**.

`packages.txt` tells Streamlit Cloud to install the WeasyPrint system libraries during build, so PDF export works in the deployed app as well.

Keep `requirements.txt` in sync with your local environment:

```sh
uv export --no-hashes --format requirements-txt > requirements.txt
```

---

## Security Considerations

The OpenAI API key is read server-side from Streamlit secrets and is never exposed to the client — this is safe for both local use and Streamlit Cloud deployment. For a public-facing production version, consider:

- Adding rate limiting so a single user can't exhaust the API budget.
- Validating and sanitizing the input URL before scraping.
- Setting request timeouts and size limits on scraped pages.

---

## License

This project is licensed under the [MIT License](LICENSE).
