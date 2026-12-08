import os
import re
from urllib.parse import urlsplit

import streamlit as st
from dotenv import load_dotenv
from src.pipeline.content import message_content_to_text

load_dotenv()

st.set_page_config(
    page_title="Research Desk",
    page_icon="🔎",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .block-container { max-width: 1160px; padding-top: 2.5rem; padding-bottom: 4rem; }
    [data-testid="stSidebar"] { border-right: 1px solid rgba(128, 128, 128, 0.18); }
    .eyebrow { color: #777; font-size: 0.78rem; font-weight: 700; letter-spacing: 0.12em; text-transform: uppercase; }
    .hero-copy { max-width: 720px; color: #777; font-size: 1.08rem; line-height: 1.65; }
    </style>
    """,
    unsafe_allow_html=True,
)


def _extract_sources(search_results: str) -> list[tuple[str, str]]:
    sources: list[tuple[str, str]] = []
    seen_urls: set[str] = set()

    blocks = re.split(r"(?m)(?=^Title:\s)|\n----\n", search_results)
    for block in blocks:
        title_match = re.search(r"^Title:\s*(.+)$", block, re.MULTILINE)
        url_match = re.search(r"^URL:\s*(https?://\S+)", block, re.MULTILINE)
        if not url_match:
            continue

        url = url_match.group(1).rstrip(".,;:")
        if urlsplit(url).scheme not in {"http", "https"} or url in seen_urls:
            continue

        seen_urls.add(url)
        sources.append((title_match.group(1).strip() if title_match else url, url))

    return sources


with st.sidebar:
    st.markdown("## 🔎 Research Desk")
    st.caption("A multi-agent research workspace")
    st.divider()
    st.markdown("### Pipeline")
    st.markdown(
        "1. **Search** — find recent web sources\n"
        "2. **Read** — extract relevant page content\n"
        "3. **Write** — synthesize a structured report\n"
        "4. **Review** — evaluate the report"
    )
    st.divider()
    missing_keys = [
        key
        for key in ("GOOGLE_API_KEY", "TAVILY_API_KEY")
        if not os.getenv(key)
    ]
    st.markdown("### Configuration")
    if missing_keys:
        st.warning(
            "Add `GOOGLE_API_KEY` and `TAVILY_API_KEY` to your environment "
            "or local `.env` file to run research."
        )
    else:
        st.success("Model and search credentials are configured.")
    st.caption("Credentials are read from the environment and are never shown here.")

st.markdown('<p class="eyebrow">Multi-agent research</p>', unsafe_allow_html=True)
st.title("Research, without the tab overload.")
st.markdown(
    '<p class="hero-copy">Ask a question and let a search agent, reader, writer, '
    "and critic turn reliable web sources into a clear, reviewable report.</p>",
    unsafe_allow_html=True,
)

with st.form("research_form"):
    topic = st.text_area(
        "What would you like to research?",
        placeholder="For example: What are reviewers saying about the latest electric vehicle designs?",
        height=120,
    )
    submitted = st.form_submit_button(
        "Run research",
        type="primary",
        use_container_width=True,
    )

if submitted:
    if not topic.strip():
        st.warning("Enter a research question to continue.")
    elif missing_keys:
        st.error("Configure the required API credentials before starting research.")
    else:
        from src.pipeline.pipeline import run_reasearch_pipeline

        with st.status("Research in progress", expanded=True) as status:
            status.write("Searching for recent sources and extracting relevant content.")
            status.write("Writing a structured report and reviewing its quality.")
            results = run_reasearch_pipeline(topic.strip())
            st.session_state["research_results"] = results
            st.session_state["research_topic"] = topic.strip()
            status.update(
                label="Research complete",
                state="complete",
                expanded=False,
            )

results = st.session_state.get("research_results")
if results:
    report = results["report"]
    feedback = results["feedback"]
    search_results = message_content_to_text(results["search_result"])
    scraped_content = message_content_to_text(results["scrapped_content"])
    sources = _extract_sources(search_results)

    st.divider()
    st.subheader(st.session_state["research_topic"])
    summary_columns = st.columns(3)
    summary_columns[0].metric("Sources found", len(sources))
    summary_columns[1].metric("Report length", f"{len(report.split()):,} words")
    summary_columns[2].metric("Pipeline stages", "4 / 4")

    report_tab, review_tab, sources_tab, details_tab = st.tabs(
        ["Research report", "Critic review", "Sources", "Research trail"]
    )

    with report_tab:
        st.markdown(report)
        st.download_button(
            "Download report",
            data=report,
            file_name="research-report.md",
            mime="text/markdown",
        )

    with review_tab:
        st.markdown(feedback)

    with sources_tab:
        if sources:
            for title, url in sources:
                st.markdown(f"**{title}**")
                st.link_button("Open source", url)
        else:
            st.info("The search agent did not return any linkable sources.")

    with details_tab:
        with st.expander("Search results", expanded=False):
            st.text(search_results)
        with st.expander("Extracted page content", expanded=False):
            st.text(scraped_content)
elif not submitted:
    st.info("Your completed research report and source trail will appear here.")
