import json

import markdown as md_lib
from openai import OpenAI

from scraper import fetch_website_links, fetch_website_contents

LINK_MODEL = "gpt-5-nano"        # cheap model, only picks which links matter
BROCHURE_MODEL = "gpt-4.1-mini"  # better prose for the brochure itself

# More generous than the old 5k cap so the model has real context to work with
MAX_INPUT_CHARS = 20_000

link_system_prompt = """You are provided with a list of links found on a webpage.
You are able to decide which of the links would be most relevant to include in a brochure about the company,
such as links to an About page, or a Company page, or Careers/Jobs pages.
You should respond in JSON as in this example:

{
    "links": [
        {"type": "about page", "url": "https://full.url/goes/here/about"},
        {"type": "careers page", "url": "https://another.full.url/careers"}
    ]
}
"""

brochure_system_prompt = """You are an assistant that analyzes the contents of several relevant pages from a
company website and creates a short, polished brochure for prospective customers, investors and recruits.

Write in markdown, without code blocks, and do NOT repeat the company name as a top-level title
(the layout already shows it). Structure the brochure with these sections, using ## headings, and skip any
section you genuinely have no information for:

- A single bold one-line tagline at the very top (no heading).
- ## Overview — what the company is, in 2-3 sentences.
- ## What we do — products or services, as a short bulleted list where it helps.
- ## Who we serve — customers, markets, or notable clients.
- ## Culture — values and what working there is like.
- ## Careers — the kinds of roles they hire for.

Keep it concise and skimmable. Prefer concrete detail over marketing filler."""


def get_links_user_prompt(url):
    links = fetch_website_links(url)
    user_prompt = (
        f"Here is the list of links on the website {url} - "
        "Please decide which of these are relevant web links for a brochure about the company, "
        "respond with the full https URL in JSON format. "
        "Do not include Terms of Service, Privacy, or email links.\n\n"
        "Links (some might be relative links):\n\n"
    )
    user_prompt += "\n".join(links)
    return user_prompt


def select_relevant_links(client, url):
    response = client.chat.completions.create(
        model=LINK_MODEL,
        messages=[
            {"role": "system", "content": link_system_prompt},
            {"role": "user", "content": get_links_user_prompt(url)},
        ],
        response_format={"type": "json_object"},
    )
    return json.loads(response.choices[0].message.content)


def fetch_page_and_all_relevant_links(client, url):
    contents = fetch_website_contents(url)
    relevant_links = select_relevant_links(client, url)
    result = f"## Landing Page:\n\n{contents}\n## Relevant Links:\n"
    for link in relevant_links["links"]:
        result += f"\n\n### Link: {link['type']}\n"
        result += fetch_website_contents(link["url"])
    return result


def get_brochure_user_prompt(client, company_name, url):
    user_prompt = (
        f"You are looking at a company called: {company_name}\n"
        "Here are the contents of its landing page and other relevant pages; "
        "use this information to build a short brochure of the company in markdown without code blocks.\n\n"
    )
    user_prompt += fetch_page_and_all_relevant_links(client, url)
    return user_prompt[:MAX_INPUT_CHARS]  # truncate to keep the request bounded


def create_brochure(client, company_name, url):
    response = client.chat.completions.create(
        model=BROCHURE_MODEL,
        messages=[
            {"role": "system", "content": brochure_system_prompt},
            {"role": "user", "content": get_brochure_user_prompt(client, company_name, url)},
        ],
    )
    return response.choices[0].message.content


# ---------- Output rendering ----------

# @import gives nice faces in a browser; PDF falls back to the generic serif/sans,
# which still reads cleanly because the hierarchy and spacing carry the design.
_BROCHURE_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,600&family=Inter:wght@400;500;600&display=swap');
@page { size: A4; margin: 20mm 18mm; }
:root {
  --ink:#14181f; --slate:#5b6472; --accent:#0d6e6e; --rule:#e4e7ec; --paper:#ffffff;
}
* { box-sizing: border-box; }
body {
  margin:0; background:var(--paper); color:var(--ink);
  font-family:"Inter",-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;
  font-size:16px; line-height:1.65;
}
.page {
  max-width:820px; margin:0 auto; padding:44px 52px 56px;
  border-left:6px solid var(--accent);   /* signature: full-height accent spine */
}
.eyebrow {
  font-size:12px; letter-spacing:.2em; text-transform:uppercase;
  color:var(--accent); font-weight:600; margin:0 0 10px;
}
.masthead {
  border-bottom:1px solid var(--rule); padding-bottom:26px; margin-bottom:6px;
}
.masthead h1 {
  font-family:"Fraunces",Georgia,"Times New Roman",serif;
  font-size:46px; line-height:1.06; font-weight:600; margin:0; letter-spacing:-.01em;
}
.content h2 {
  font-family:"Fraunces",Georgia,serif;
  font-weight:600; color:var(--ink); font-size:24px;
  margin:34px 0 12px; letter-spacing:-.005em;
}
.content h3 { font-size:18px; margin:22px 0 8px; font-weight:600; }
.content p { margin:0 0 14px; }
.content p:first-of-type strong { /* the tagline the model leads with */
  color:var(--accent); font-size:20px; font-weight:600;
}
.content ul, .content ol { margin:0 0 16px; padding-left:20px; }
.content li { margin:0 0 6px; }
.content a {
  color:var(--accent); text-decoration:none;
  border-bottom:1px solid rgba(13,110,110,.35);
}
.footer {
  margin-top:44px; padding-top:14px; border-top:1px solid var(--rule);
  font-size:12px; color:var(--slate);
}
"""


def render_html(company_name, markdown_text, source_url=""):
    body = md_lib.markdown(markdown_text, extensions=["extra", "sane_lists", "smarty"])
    footer = f"Brochure for {company_name}"
    if source_url:
        footer += f" · {source_url}"
    return f"""
    <!DOCTYPE html>
    <html lang="en">
        <head>
            <meta charset="utf-8">
            <meta name="viewport" content="width=device-width, initial-scale=1">
            <title>{company_name} — Brochure</title>
            <style>{_BROCHURE_CSS}</style>
        </head>
        <body>
        <div class="page">
            <div class="masthead">
            <p class="eyebrow">Brochure</p>
            <h1>{company_name}</h1>
            </div>
            <div class="content">
                {body}
            </div>
            <div class="footer">{footer}</div>
        </div>
        </body>
    </html>
"""


def render_pdf(html):
    """Render the styled HTML to PDF bytes. Requires weasyprint (+ system libs on Linux)."""
    from weasyprint import HTML

    return HTML(string=html).write_pdf()