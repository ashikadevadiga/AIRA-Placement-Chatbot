import streamlit as st
import html
from urllib.parse import quote_plus
from chatbot import get_response_stream
from eligibility import check_eligibility

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="AIRA-Placement Assistant",
    page_icon="🎓",
    layout="centered"
)

# ---------------- CUSTOM DESIGN ----------------

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #edf3ff, #f3edff, #e9f7fa);
    color: #26344b;
}

.block-container {
    max-width: 950px;
    padding-top: 2rem;
    padding-bottom: 2rem;
}

h1 {
    text-align: center;
    color: #294779;
    font-size: 34px;
    font-weight: 800;
}

[data-testid="stCaptionContainer"] {
    text-align: center;
    color: #64748b;
}

[data-testid="stSidebar"] {
    background: #e7edfa;
}

/* AI bubble - LEFT */
.ai-bubble {
    background: #dfedff;
    color: #203b60;
    border: 1px solid #c9dcfa;
    border-radius: 5px 18px 18px 18px;
    padding: 14px 18px;
    margin: 8px 0 18px 0;
    overflow-wrap: anywhere;
    line-height: 1.7;
}

/* User bubble - RIGHT */
.user-bubble {
    background: #e9e1ff;
    color: #34275c;
    border: 1px solid #d9ccff;
    border-radius: 18px 5px 18px 18px;
    padding: 14px 18px;
    margin: 8px 0 18px 0;
    overflow-wrap: anywhere;
    line-height: 1.7;
}

.chat-label {
    font-size: 13px;
    font-weight: 700;
    margin-bottom: 6px;
}

.chat-text {
    font-size: 15px;
}

/* Chat input */
[data-testid="stChatInput"] {
    background: white;
    border: 1px solid #ccd9ef;
    border-radius: 15px;
}

[data-testid="stChatInput"] textarea {
    color: #26344b !important;
}

/* Buttons */
.stButton button {
    background: #496fba;
    color: white;
    border-radius: 10px;
    border: none;
    padding: 10px;
}

.stButton button:hover {
    background: #294779;
    color: white;
}

hr {
    border-color: #d8e2f3;
}
</style>
""", unsafe_allow_html=True)


# ---------------- COLLEGE LINK FUNCTION ----------------

def get_college_link(question):

    keywords = [
        "college",
        "university",
        "institute",
        "engineering college",
        "placement officer",
        "placement cell",
        "jssate",
        "jss academy"
    ]

    question_lower = question.lower()

    if any(word in question_lower for word in keywords):

        search_query = quote_plus(
            question + " official website"
        )

        return (
            "https://www.google.com/search?q="
            + search_query
        )

    return None


# ---------------- MESSAGE DISPLAY FUNCTION ----------------

def display_message(role, content, college_link=None):

    safe_content = html.escape(
        str(content)
    ).replace("\n", "<br>")

    if role == "assistant":

        left, right = st.columns([1, 1])

        with left:

            st.markdown(
                f"""
                <div class="ai-bubble">
                    <div class="chat-label">🤖 AIRA</div>
                    <div class="chat-text">{safe_content}</div>
                </div>
                """,
                unsafe_allow_html=True
            )

            if college_link:

                st.markdown(
                    f"[🔗 Find official college information]({college_link})"
                )

    else:

        left, right = st.columns([1, 1])

        with right:

            st.markdown(
                f"""
                <div class="user-bubble">
                    <div class="chat-label">👩‍🎓 You</div>
                    <div class="chat-text">{safe_content}</div>
                </div>
                """,
                unsafe_allow_html=True
            )


# ---------------- SESSION STATE ----------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "eligibility_step" not in st.session_state:
    st.session_state.eligibility_step = 0

if "eligibility_data" not in st.session_state:
    st.session_state.eligibility_data = {}


# ---------------- HEADER ----------------

st.title("🎓Placement Assistant")

st.caption(
    "Your Intelligent Career Preparation Companion"
)

st.markdown("---")


# ---------------- SIDEBAR ----------------

with st.sidebar:

    st.subheader("🎓 AIRA")

    st.write("Your AI assistant can help with:")

    st.write("💻 Programming and DSA")
    st.write("🧠 Aptitude and Reasoning")
    st.write("🎯 Placement Preparation")
    st.write("📄 Resume Preparation")
    st.write("🤝 Interview Preparation")
    st.write("🚀 Career Guidance")
    st.write("✅ Placement Eligibility")

    st.divider()

    if st.button("🗑️ Clear Chat", use_container_width=True):

        st.session_state.messages = []
        st.session_state.eligibility_step = 0
        st.session_state.eligibility_data = {}

        st.rerun()

    st.caption(
        "Type 'Check my eligibility' to check placement eligibility."
    )


# ---------------- DISPLAY OLD MESSAGES ----------------

for message in st.session_state.messages:

    display_message(
        message["role"],
        message["content"],
        message.get("college_link")
    )


# ---------------- CHAT INPUT ----------------

user_input = st.chat_input(
    "💬 Ask AIRA your question..."
)


if user_input:

    history = st.session_state.messages[-6:]

    # Display and save user message
    display_message("user", user_input)

    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    # ---------------- AI RESPONSE ----------------

    response = ""
    college_link = get_college_link(user_input)

    # Start eligibility checker
    if "check my eligibility" in user_input.lower():

        st.session_state.eligibility_step = 1
        st.session_state.eligibility_data = {}

        response = (
            "Sure! 😊 Let's check your placement eligibility.\n\n"
            "What is your CGPA (out of 10)?"
        )

        display_message("assistant", response)

    # Continue eligibility checker
    elif st.session_state.eligibility_step > 0:

        step = st.session_state.eligibility_step
        data = st.session_state.eligibility_data

        try:

            if step == 1:

                data["cgpa"] = float(user_input)

                if not 0 <= data["cgpa"] <= 10:
                    raise ValueError

                response = "How many active backlogs do you have?"
                st.session_state.eligibility_step = 2

            elif step == 2:

                data["backlogs"] = int(user_input)

                if data["backlogs"] < 0:
                    raise ValueError

                response = "What is the company's minimum CGPA requirement?"
                st.session_state.eligibility_step = 3

            elif step == 3:

                data["min_cgpa"] = float(user_input)

                if not 0 <= data["min_cgpa"] <= 10:
                    raise ValueError

                response = "What is the maximum number of active backlogs allowed?"
                st.session_state.eligibility_step = 4

            elif step == 4:

                data["max_backlogs"] = int(user_input)

                if data["max_backlogs"] < 0:
                    raise ValueError

                response = check_eligibility(
                    data["cgpa"],
                    data["backlogs"],
                    data["min_cgpa"],
                    data["max_backlogs"]
                )

                st.session_state.eligibility_step = 0
                st.session_state.eligibility_data = {}

        except ValueError:

            response = "⚠️ Please enter a valid number. Try again."

        display_message("assistant", response)

    # Normal AI chatbot response
    else:

        left, right = st.columns([1, 1])

        with left:

            placeholder = st.empty()
            response_parts = []

            try:

                for chunk in get_response_stream(user_input, history):

                    response_parts.append(chunk)

                    current_response = "".join(response_parts)

                    safe_response = html.escape(
                        current_response
                    ).replace("\n", "<br>")

                    placeholder.markdown(
                        f"""
                        <div class="ai-bubble">
                            <div class="chat-label">🤖 AIRA</div>
                            <div class="chat-text">{safe_response}</div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                response = "".join(response_parts)

                if college_link:

                    st.markdown(
                        f"[🔗 Find official college information]({college_link})"
                    )

            except Exception as error:

                print("Chatbot error:", error)

                response = (
                    "Sorry, something went wrong. Please try again."
                )

                placeholder.markdown(
                    f"""
                    <div class="ai-bubble">
                        <div class="chat-label">🤖 AIRA</div>
                        {html.escape(response)}
                    </div>
                    """,
                    unsafe_allow_html=True
                )

    # Save assistant response
    st.session_state.messages.append({
        "role": "assistant",
        "content": response,
        "college_link": college_link
    })
 