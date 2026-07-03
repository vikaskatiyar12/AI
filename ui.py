import streamlit as st
from datetime import datetime
from pipeline import run_research_pipeline  # reusing the same function, no new functions added

# ----------------------------------------------------------------------------
# Page config
# ----------------------------------------------------------------------------
st.set_page_config(
    page_title="Research Pipeline",
    page_icon="🔎",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ----------------------------------------------------------------------------
# Styling
# ----------------------------------------------------------------------------
st.markdown(
    """
    <style>
        .main { padding-top: 1.5rem; }

        .hero {
            padding: 1.75rem 2rem;
            border-radius: 14px;
            background: linear-gradient(135deg, #1f2937 0%, #111827 100%);
            color: #fff;
            margin-bottom: 1.5rem;
        }
        .hero h1 { margin: 0 0 0.35rem 0; font-size: 1.9rem; }
        .hero p { margin: 0; opacity: 0.85; font-size: 0.95rem; }

        .stage-badge {
            display: inline-block;
            padding: 0.15rem 0.65rem;
            border-radius: 999px;
            font-size: 0.75rem;
            font-weight: 600;
            background: #eef2ff;
            color: #4338ca;
            margin-bottom: 0.5rem;
        }

        div[data-testid="stExpander"] {
            border: 1px solid #e5e7eb;
            border-radius: 10px;
            margin-bottom: 0.75rem;
        }

        .footer-note {
            text-align: center;
            color: #9ca3af;
            font-size: 0.8rem;
            margin-top: 2rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# ----------------------------------------------------------------------------
# Session state
# ----------------------------------------------------------------------------
if "history" not in st.session_state:
    st.session_state.history = []  # list of {topic, timestamp, state}
if "current_state" not in st.session_state:
    st.session_state.current_state = None
if "current_topic" not in st.session_state:
    st.session_state.current_topic = None

# ----------------------------------------------------------------------------
# Sidebar
# ----------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### ⚙️ Pipeline")
    st.caption("Search agent → Reader agent → Writer chain → Critic chain")

    st.markdown("---")
    st.markdown("### 🕘 Past Runs")
    if st.session_state.history:
        for i, run in enumerate(reversed(st.session_state.history)):
            label = f"{run['topic'][:28]}{'…' if len(run['topic']) > 28 else ''}"
            if st.button(f"📌 {label}", key=f"hist_{i}", use_container_width=True):
                st.session_state.current_state = run["state"]
                st.session_state.current_topic = run["topic"]
        if st.button("🗑️ Clear history", use_container_width=True):
            st.session_state.history = []
            st.rerun()
    else:
        st.caption("No runs yet — your past topics will show up here.")

# ----------------------------------------------------------------------------
# Hero header
# ----------------------------------------------------------------------------
st.markdown(
    """
    <div class="hero">
        <h1>🔎 AI Research Pipeline</h1>
        <p>Enter a topic below and it'll run the search agent, reader agent,
        writer chain, and critic chain — same pipeline.py logic, nicer view.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ----------------------------------------------------------------------------
# Input row
# ----------------------------------------------------------------------------
col_input, col_button = st.columns([5, 1], vertical_alignment="bottom")
with col_input:
    topic = st.text_input(
        "Research topic",
        placeholder="e.g. Latest developments in quantum computing",
        label_visibility="collapsed",
    )
with col_button:
    run_button = st.button("🚀 Run Pipeline", type="primary", use_container_width=True)

# ----------------------------------------------------------------------------
# Run pipeline
# ----------------------------------------------------------------------------
if run_button:
    if not topic.strip():
        st.warning("Please enter a topic first.")
    else:
        progress = st.progress(0, text="Starting pipeline…")
        status = st.empty()

        # Purely cosmetic staged progress — run_research_pipeline still runs as one call.
        status.info("🔍 Running search agent…")
        progress.progress(20, text="Searching the web…")

        state = run_research_pipeline(topic)

        progress.progress(70, text="Reading & synthesizing…")
        status.info("📝 Compiling report & critic feedback…")
        progress.progress(100, text="Done")
        status.empty()
        progress.empty()

        st.session_state.current_state = state
        st.session_state.current_topic = topic
        st.session_state.history.append(
            {
                "topic": topic,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "state": state,
            }
        )
        st.success("Pipeline finished!")

# ----------------------------------------------------------------------------
# Results
# ----------------------------------------------------------------------------
state = st.session_state.current_state
if state:
    st.markdown(f"<span class='stage-badge'>TOPIC</span>", unsafe_allow_html=True)
    st.subheader(st.session_state.current_topic)

    tab_report, tab_search, tab_scraped, tab_critic, tab_debug = st.tabs(
        ["📝 Final Report", "🔍 Search Result", "📄 Scraped Content", "🧐 Critic Feedback", "🛠️ Raw State"]
    )

    with tab_report:
        report = state.get("report", "No report generated.")
        st.markdown(report)
        st.download_button(
            "⬇️ Download report as .md",
            data=report,
            file_name=f"{(st.session_state.current_topic or 'report').replace(' ', '_')}.md",
            mime="text/markdown",
        )

    with tab_search:
        st.write(state.get("search_result", "No search result found."))

    with tab_scraped:
        st.write(state.get("scraped_content", "No scraped content found."))

    with tab_critic:
        st.write(state.get("feedback", "No feedback generated."))

    with tab_debug:
        st.json(state, expanded=False)
else:
    st.markdown(
        "<div class='footer-note'>Run a topic above to see results here.</div>",
        unsafe_allow_html=True,
    )