import streamlit as st
from agent import process_query   # importing process_query from your agent.py

# ─── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Agent",
    page_icon="🤖",
    layout="centered"
)

# ─── Title ─────────────────────────────────────────────────────────────────────
st.title("🤖 AI Agent")
st.caption("Ask me about weather 🌤️  |  Stocks 📈  |  Run commands 💻")
st.divider()

# ─── Chat history (stored in session so it persists across reruns) ──────────────
if "messages" not in st.session_state:
    st.session_state.messages = []   # each item: {"role": "user"/"assistant", "content": "..."}

# ─── Display existing chat messages ────────────────────────────────────────────
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ─── Chat input box at the bottom ──────────────────────────────────────────────
if user_input := st.chat_input("Ask me anything... e.g. 'price of AAPL' or 'weather in Chennai'"):

    # 1. Show user message immediately
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    # 2. Call your agent and show a spinner while it thinks
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            response = process_query(user_input)   # calls your existing agent logic
        st.markdown(response)

    # 3. Save assistant reply to history
    st.session_state.messages.append({"role": "assistant", "content": response})

# ─── Sidebar with example queries ──────────────────────────────────────────────
with st.sidebar:
    st.header("💡 Try these")
    examples = [
        "What is the weather in Chennai?",
        "Price of AAPL stock",
        "Price of TCS.NS stock",
        "Price of TSLA",
        "What is the weather in London?",
    ]
    for example in examples:
        if st.button(example):
            # clicking a button runs the query automatically
            st.session_state.messages.append({"role": "user", "content": example})
            with st.spinner("Thinking..."):
                response = process_query(example)
            st.session_state.messages.append({"role": "assistant", "content": response})
            st.rerun()   # refresh the page to show new messages

    st.divider()

    # Clear chat button
    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.rerun()