import asyncio
import random
import streamlit as st
from agent.search_agent import (
    ask_agent,
    create_agent_context,
    create_agent_memory,
    create_news_agent,
)
from tools.news_search import fetch_latest_headlines

# Page configuration
st.set_page_config(
    page_title="AI News Assistant",
    page_icon="📰",
    layout="wide",
)

# Styling
st.markdown(
    """
<style>
.stApp { background: #f5f7fc; }
.block-container { max-width: 1150px; padding-top: 2rem; }

.hero {
    background: linear-gradient(120deg, #111c40, #2563eb);
    padding: 38px;
    border-radius: 20px;
    margin-bottom: 30px;
}
.hero h1 { color: white; font-size: 38px; }
.hero p { color: #dbeafe; font-size: 16px; margin-bottom: 0; }

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: white;
    border: 1px solid #e2e8f0;
    border-radius: 14px;
}

.stButton button, .stLinkButton a {
    border-radius: 9px;
    font-weight: 600;
}
</style>
""",
    unsafe_allow_html=True,
)

# Header
st.markdown(
    """
<div class="hero">
    <h1>📰 AI News Assistant</h1>
    <p>Stay informed. Explore stories. Understand the world with AI.</p>
</div>
""",
    unsafe_allow_html=True,
)

# Homepage headlines (preserved)
@st.cache_data(ttl=600, show_spinner=False)
def get_headlines():
    return fetch_latest_headlines()

if "featured" not in st.session_state:
    with st.spinner("Discovering the latest headlines..."):
        news = get_headlines()
        st.session_state.featured = random.sample(news, min(3, len(news)))

st.subheader("✨ Latest Headlines")
st.caption("A selection of recent stories from around the world.")

if st.button("🔄 Refresh Headlines"):
    get_headlines.clear()
    with st.spinner("Finding fresh headlines..."):
        news = get_headlines()
        st.session_state.featured = random.sample(news, min(3, len(news)))

articles = st.session_state.featured
if articles:
    columns = st.columns(len(articles))

    for col, article in zip(columns, articles):
        with col:
            with st.container(border=True):
                st.caption(article.get("source", "Latest News"))
                st.markdown(f"**{article.get('title', 'Untitled')}**")

                if article.get("published"):
                    st.caption(f"📅 {article['published']}")

                if article.get("url"):
                    st.link_button(
                        "Read Full Story ↗",
                        article["url"],
                        use_container_width=True,
                    )
else:
    st.info("No headlines available. Try refreshing later.")

# Initialize per-user agent, context, memory, and reusable event loop
def init_chat_session():
    if "agent" not in st.session_state:
        st.session_state.agent = create_news_agent()
        st.session_state.ctx = create_agent_context(st.session_state.agent)
        st.session_state.memory = create_agent_memory(st.session_state.agent)
    if "loop" not in st.session_state or st.session_state.loop.is_closed():
        st.session_state.loop = asyncio.new_event_loop()

if "messages" not in st.session_state:
    st.session_state.messages = []

# Chat section
st.divider()

header_col, action_col = st.columns([4, 1])
with header_col:
    st.subheader("💬 AI News Assistant Chat")
    st.caption(
        "Ask about current news, topics, or locations — and ask follow-up questions."
    )
with action_col:
    if st.button("🗑️ Clear Conversation", use_container_width=True):
        st.session_state.messages = []
        if "agent" in st.session_state:
            st.session_state.ctx = create_agent_context(st.session_state.agent)
            st.session_state.memory = create_agent_memory(st.session_state.agent)
        st.rerun()

# Chat history container (always stays ABOVE the input bar)
chat_container = st.container()

with chat_container:
    if not st.session_state.messages:
        st.info(
            'Try asking: "Show me the latest AI news", "What\'s happening in Egypt?", '
            'or "Compare the latest AI developments in Egypt and France".'
        )
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

# Chat input + No. of Articles selector (always stays at the BOTTOM)
input_col, topk_col = st.columns([5, 1.4], vertical_alignment="bottom")
with input_col:
    user_prompt = st.chat_input("Ask about the latest news, a topic, or a location...")
with topk_col:
    top_k = st.selectbox(
        "No. of Articles",
        options=[1, 2, 3, 4, 5],
        index=2,
        help="Choose how many articles the assistant retrieves per search (1–5).",
        format_func=lambda n: f"📰 {n} {'Article' if n == 1 else 'Articles'}",
    )

if user_prompt and user_prompt.strip():
    clean_prompt = user_prompt.strip()
    st.session_state.messages.append({"role": "user", "content": clean_prompt})

    with chat_container:
        with st.chat_message("user"):
            st.markdown(clean_prompt)

        with st.chat_message("assistant"):
            with st.spinner("Searching news and analyzing articles..."):
                try:
                    init_chat_session()
                    answer = ask_agent(
                        st.session_state.agent,
                        st.session_state.ctx,
                        st.session_state.memory,
                        clean_prompt,
                        top_k=top_k,
                        loop=st.session_state.loop,
                    )
                    st.markdown(answer)
                    st.session_state.messages.append(
                        {"role": "assistant", "content": answer}
                    )
                except Exception as e:
                    error_msg = f"Error: {e}"
                    st.error(error_msg)
                    st.session_state.messages.append(
                        {"role": "assistant", "content": error_msg}
                    )