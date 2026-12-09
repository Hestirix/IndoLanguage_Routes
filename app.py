"""Language Routes: GUI presentation of the existing terminal application."""

from math import ceil
from pathlib import Path
import base64

import streamlit as st

from gui_adapter import IntegrationError, SearchReport, run_search


HERE = Path(__file__).resolve().parent
st.set_page_config(page_title="Language Routes", page_icon="🌐", layout="wide")
@st.cache_data(show_spinner=False)
def map_data_uri():
    """Embed the small, bundled map; no runtime network or asset server needed."""
    return "data:image/png;base64," + base64.b64encode(
        (HERE / "assets/world-map-outline.png").read_bytes()
    ).decode("ascii")


style = (HERE / "assets/style.css").read_text(encoding="utf-8")
st.markdown(f"<style>{style.replace('__WORLD_MAP_URI__', map_data_uri())}</style>", unsafe_allow_html=True)


def reset_search():
    st.session_state.update(query="", mode="Word", report=None, search_error=None,
                            pending=False, match_page=1, group_page=1)


def example(query, mode):
    st.session_state.update(query=query, mode=mode, pending=True)


if "report" not in st.session_state:
    reset_search()

st.markdown('''
<div class="brand"><div class="brand-mark">LR</div><div>
<div class="brand-name">Language Routes</div>
<div class="brand-sub">Words · Roots · Connections</div></div></div>
<div class="hero">
<svg class="route-art" viewBox="0 0 320 230" aria-hidden="true" focusable="false">
<g fill="none" stroke="#55d6c2" stroke-width="1.5">
<path class="route-branch" pathLength="1" d="M30 115 C105 115 105 30 190 30 H300"/>
<path class="route-branch branch-middle" pathLength="1" d="M30 115 H300"/>
<path class="route-branch branch-lower" pathLength="1" d="M30 115 C105 115 105 200 190 200 H300"/>
<path d="M150 115 Q205 115 225 70 H300 M190 200 Q225 200 245 160 H300" opacity=".5"/>
</g><g class="route-highlights" fill="none" stroke="#f3d69a" stroke-width="2.4" stroke-linecap="round">
<path class="route-signal" pathLength="1" d="M30 115 C105 115 105 30 190 30 H300"/>
<path class="route-signal signal-middle" pathLength="1" d="M30 115 H300"/>
<path class="route-signal signal-lower" pathLength="1" d="M30 115 C105 115 105 200 190 200 H300"/>
</g><g fill="#091322" stroke="#d7b777" stroke-width="2">
<circle class="route-point" cx="30" cy="115" r="7"/><circle class="route-point point-upper" cx="190" cy="30" r="5"/>
<circle cx="150" cy="115" r="5"/><circle class="route-point point-lower" cx="190" cy="200" r="5"/>
<circle cx="280" cy="70" r="5"/><circle cx="280" cy="160" r="5"/>
</g></svg>
<div class="eyebrow">An exploration of Indo-European languages</div>
<h1>Every word has<br>a <span class="accent">history to explore.</span></h1>
<p>Trace connections between words, discover recorded roots, and explore
the historical relationships preserved in the IE-CoR dataset.</p>
</div>
''', unsafe_allow_html=True)


def show_results(report: SearchReport):
    st.divider()
    st.subheader(f'Results for “{report.query}”')
    st.caption(f"Search by {report.mode} · Exact, case-insensitive matching · Original program results")
    if report.total == 0:
        st.info("No matching records were found. Check the spelling and accents, or try a meaning such as blood. Searches match the complete word or meaning.")
    else:
        count, languages, groups = st.columns(3)
        count.metric("Matching word forms", report.total)
        languages.metric("Languages in matches", len({m.language for m in report.matches}))
        groups.metric("Cognate groups reported", len(report.groups))
        st.markdown("### Matching word forms")
        st.caption("Each row is a matching record. Set IDs appear where the terminal program first reports a group; later memberships are not printed again.")
        pages = ceil(report.total / 25)
        page = 1
        if pages > 1:
            page = st.number_input("Match page", min_value=1, max_value=pages, step=1, key="match_page")
        start = (page - 1) * 25
        visible = report.matches[start:start + 25]
        st.dataframe([
            {"Word": m.word, "Language": m.language, "Meaning": m.meaning,
             "Newly reported set IDs": ", ".join(m.reported_sets) if m.reported_sets else
             ("Not available" if m.no_cognates else "Previously reported; IDs omitted")}
            for m in visible
        ], hide_index=True, width="stretch", height="content")
        st.caption(f"Showing matches {start + 1}–{start + len(visible)} of {report.total}. All matching records are accessible using the page control.")
        st.markdown("### Cognate groups & recorded roots")
        st.caption("Each group is shown once. Root spellings and language labels are reproduced exactly as recorded, including any brackets or asterisks.")
        if not report.groups:
            st.info("The terminal program reported no cognate groups for these matches.")
        group_pages = ceil(len(report.groups) / 6)
        group_page = 1
        if group_pages > 1:
            group_page = st.number_input("Cognate group page", min_value=1, max_value=group_pages, step=1, key="group_page")
        for group in report.groups[(group_page - 1) * 6:group_page * 6]:
            with st.expander(f"Cognate set {group.identifier} · {group.total_related} related words", expanded=len(report.groups) == 1):
                with st.container(key=f"root_card_{group.identifier}"):
                    left, right = st.columns(2)
                    with left:
                        with st.container(key=f"recorded_root_{group.identifier}"):
                            st.caption("RECORDED ROOT")
                            st.text(group.root or "Not recorded")
                    with right:
                        st.caption("ROOT LANGUAGE")
                        st.text(group.root_language or "Not recorded")
                first = report.matches[group.first_match - 1]
                st.text(f"First reported with: {first.word} · {first.language} (match {group.first_match})")
                if group.related:
                    st.dataframe(group.related, hide_index=True, width="stretch", height="auto")
                else:
                    st.info("No other related words found.")
                st.caption(f"Showing {len(group.related)} of {group.total_related} related records, excluding the first matching form. Ordered and deduplicated by the original program.")
                if group.total_related > len(group.related):
                    st.info("The terminal program returns only the first 20 related words. The remaining records are not exposed to this interface.")
        if group_pages > 1:
            st.caption(f"Cognate group page {group_page} of {group_pages} · {len(report.groups)} groups in this search.")
    with st.expander("Original terminal output"):
        st.caption("The complete printed report for this search, including the terminal program’s own display limits.")
        st.download_button("Download terminal report", report.transcript, file_name="language-routes-report.txt", mime="text/plain")
        st.code(report.transcript, language=None)


explore, about = st.tabs(["Explore languages", "About the project"])
with explore:
    with st.form("search_form"):
        st.markdown('<div class="section-kicker">01 / Start a route</div>', unsafe_allow_html=True)
        st.subheader("Where would you like to begin?")
        st.radio("Search by", ["Word", "Meaning"], horizontal=True, key="mode")
        st.text_input("Word or meaning", placeholder="Try Asche, or search by meaning for blood", key="query", max_chars=200,
                      help="Enter a complete word or meaning. Capitalization does not matter; spelling and accents do.")
        search_col, clear_col = st.columns([3, 1])
        submitted = search_col.form_submit_button("Explore connections", type="primary", width="stretch")
        clear_col.form_submit_button("Clear search", on_click=reset_search, width="stretch")
    st.caption("Try a route from the dataset")
    ex1, ex2, _ = st.columns([1, 1, 2])
    ex1.button("Asche · word", on_click=example, args=("Asche", "Word"), width="stretch")
    ex2.button("blood · meaning", on_click=example, args=("blood", "Meaning"), width="stretch")

    if submitted or st.session_state.pending:
        st.session_state.update(pending=False, report=None, search_error=None, match_page=1, group_page=1)
        try:
            with st.spinner("Following the recorded connections…"):
                st.session_state.report = run_search(st.session_state.query, st.session_state.mode.lower())
        except (ValueError, IntegrationError) as exc:
            st.session_state.search_error = (str(exc), getattr(exc, "transcript", ""))
    if st.session_state.search_error:
        message, transcript = st.session_state.search_error
        st.error(message)
        if transcript:
            with st.expander("Terminal diagnostic output"):
                st.code(transcript, language=None)
    elif st.session_state.report is not None:
        with st.container(key="search_results"):
            show_results(st.session_state.report)
    else:
        st.markdown('''<div class="intro-card"><h3>Shared roots. Different journeys.</h3>
<p>Cognates are words that share a historical origin. A cognate group helps
you explore those connections across languages; similar spelling alone does
not establish a relationship. Start with a word, or use a meaning to explore
how a concept is expressed across the dataset.</p></div>''', unsafe_allow_html=True)

with about:
    st.markdown('''<section class="relationship-guide" aria-label="How recorded relationships connect">
<div class="section-kicker">Reading the connections</div>
<h2>From a word to a shared history.</h2>
<div class="relationship-flow">
<div class="relationship-step"><span class="step-number">01</span><h3>Word forms</h3><p>Recorded words, their languages, and meanings.</p></div>
<span class="flow-connector" aria-hidden="true">→</span>
<div class="relationship-step"><span class="step-number">02</span><h3>Cognate set</h3><p>A group linked by the dataset’s historical analysis.</p></div>
<span class="flow-connector" aria-hidden="true">→</span>
<div class="relationship-step"><span class="step-number">03</span><h3>Recorded root</h3><p>A root form and language, where supplied in the record.</p></div>
</div><p class="guide-note">A guide to reading the records, not a timeline or a migration map. Roots are shown as recorded, never inferred by this app.</p>
</section>''', unsafe_allow_html=True)
    st.markdown((HERE / "ABOUT.md").read_text(encoding="utf-8"))

st.markdown('''<footer class="footer"><div><div>Language Routes · Dennis &amp; Neylan</div>
<div class="footer-sub">Engineering in Python · Explore with evidence</div></div>
<a class="github-link" href="https://github.com/Hestirix/IndoLanguage_Routes" target="_blank" rel="noopener noreferrer" aria-label="View Language Routes on GitHub (opens in a new tab)">
__GITHUB_ICON__
<span>View on GitHub</span><span aria-hidden="true">↗</span></a></footer>'''.replace("__GITHUB_ICON__", (HERE / "assets/github-mark.svg").read_text(encoding="utf-8")), unsafe_allow_html=True)

