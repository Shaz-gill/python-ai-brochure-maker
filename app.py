import streamlit as st
from openai import OpenAI

from brochure import create_brochure, render_html, render_pdf

st.set_page_config(page_title="Glossy - AI Brochure Maker", page_icon="📄")
st.title("📄 Glossy - AI Brochure Maker")
st.caption("Generate a short marketing brochure from any company website.")

# Key comes from Streamlit secrets (set OPENAI_API_KEY in the app's Secrets settings)
api_key = st.secrets.get("OPENAI_API_KEY", "")

# The form batches both inputs and submits only on the button click
with st.form("brochure_form"):
    company_name = st.text_input("Website name", placeholder="HuggingFace")
    url = st.text_input("Website URL", placeholder="https://huggingface.co")
    submitted = st.form_submit_button("Create brochure", type="primary")

if submitted:
    if not api_key:
        st.error("No OpenAI API key found. Add OPENAI_API_KEY in the app's Secrets settings.")
    elif not company_name or not url:
        st.warning("Enter both a website name and a URL.")
    else:
        client = OpenAI(api_key=api_key)
        try:
            with st.spinner("Scraping the site and writing the brochure…"):
                markdown_text = create_brochure(client, company_name, url)
            # Keep the result across reruns so download clicks don't regenerate it
            st.session_state["brochure_md"] = markdown_text
            st.session_state["brochure_html"] = render_html(company_name, markdown_text, url)
            st.session_state["company_name"] = company_name
        except Exception as e:
            st.error(f"Something went wrong: {e}")

# Downloads live outside the form (a form allows only its submit button)
if "brochure_md" in st.session_state:
    name = st.session_state["company_name"]
    md_text = st.session_state["brochure_md"]
    html_text = st.session_state["brochure_html"]

    # Downloads sit right under the button, above the preview
    col1, col2, col3 = st.columns(3)
    col1.download_button("⬇ Markdown", md_text, file_name=f"{name}_brochure.md")
    col2.download_button("⬇ HTML", html_text, file_name=f"{name}_brochure.html",
                         mime="text/html")
    try:
        pdf_bytes = render_pdf(html_text)
        col3.download_button("⬇ PDF", pdf_bytes, file_name=f"{name}_brochure.pdf",
                             mime="application/pdf")
    except Exception:
        # weasyprint (or its system libraries) not available — HTML still works,
        # and any browser can print it to PDF.
        col3.caption("PDF unavailable — use HTML")

    st.divider()
    st.markdown(md_text)