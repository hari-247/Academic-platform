import streamlit as st
import asyncio
import yaml
import os
import re
from yt_agent import agent_logic, load_prompts, load_subject_details

# --- Page Configuration ---
st.set_page_config(
    page_title="Strands Educational Advisor",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Custom Styling (Rich Aesthetics) ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* Main Background */
    .stApp {
        background: radial-gradient(circle at top right, #1e293b 0%, #020617 40%, #000 100%);
        color: #f8fafc;
    }

    /* Sidebar Styling */
    section[data-testid="stSidebar"] {
        background-color: rgba(15, 23, 42, 0.8) !important;
        backdrop-filter: blur(10px);
        border-right: 1px solid rgba(56, 189, 248, 0.2);
    }

    /* Glassmorphic Container */
    .glass-card {
        background: rgba(30, 41, 59, 0.4);
        backdrop-filter: blur(16px) saturate(180%);
        -webkit-backdrop-filter: blur(16px) saturate(180%);
        background-color: rgba(17, 25, 40, 0.75);
        border-radius: 20px;
        border: 1px solid rgba(255, 255, 255, 0.125);
        padding: 2rem;
        margin-bottom: 2rem;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
    }

    /* Title Styling */
    .hero-title {
        font-size: 4rem;
        font-weight: 800;
        letter-spacing: -2px;
        margin-bottom: 0.5rem;
        background: linear-gradient(to right, #38bdf8, #818cf8, #c084fc);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
    }

    .hero-subtitle {
        font-size: 1.25rem;
        color: #94a3b8;
        text-align: center;
        margin-bottom: 3rem;
        font-weight: 300;
    }

    /* Recommendation Section */
    .rec-topic {
        color: #38bdf8;
        font-size: 1.5rem;
        font-weight: 700;
        margin-top: 1.5rem;
        border-bottom: 1px solid rgba(56, 189, 248, 0.3);
        padding-bottom: 0.5rem;
    }

    .video-card {
        background: rgba(255, 255, 255, 0.03);
        border-left: 4px solid #818cf8;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 0 12px 12px 0;
        transition: transform 0.2s;
    }

    .video-card:hover {
        transform: translateX(10px);
        background: rgba(255, 255, 255, 0.05);
    }

    /* Button Styling */
    .stButton > button {
        width: 100%;
        background: linear-gradient(90deg, #38bdf8 0%, #818cf8 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 0.75rem 1.5rem !important;
        font-weight: 700 !important;
        font-size: 1.1rem !important;
        text-transform: uppercase;
        letter-spacing: 1px;
        transition: all 0.3s ease !important;
        margin-top: 1rem;
    }

    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 20px rgba(56, 189, 248, 0.4);
    }

    /* Tooltip/Labels */
    label {
        color: #cbd5e1 !important;
        font-weight: 600 !important;
        margin-bottom: 0.5rem !important;
    }

    /* Text Area */
    .stTextArea textarea {
        background-color: rgba(15, 23, 42, 0.6) !important;
        color: #f1f5f9 !important;
        border: 1px solid rgba(148, 163, 184, 0.2) !important;
        border-radius: 12px !important;
    }

    .stTextArea textarea:focus {
        border-color: #38bdf8 !important;
        box-shadow: 0 0 0 1px #38bdf8 !important;
    }
</style>
""", unsafe_allow_html=True)

# --- Sidebar Content ---
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/3413/3413535.png", width=80)
    st.title("Settings")
    
    with st.expander("📝 Course Context", expanded=True):
        subject_details = load_subject_details()
        st.info("The agent uses this context to identify learning gaps.")
        st.text_area("Course Modules", value=subject_details, height=300, disabled=True)
    
    st.divider()
    st.markdown("### About Strands")
    st.caption("Strands is an advanced academic advisor agent that leverages Exa's neural search to find the best learning resources for students.")

# --- Main UI ---
st.markdown('<div class="hero-title">Educational Agent</div>', unsafe_allow_html=True)
st.markdown('<div class="hero-subtitle">Bridges learning gaps with AI-curated YouTube resources</div>', unsafe_allow_html=True)

# Input container
st.markdown('<div class="glass-card">', unsafe_allow_html=True)
feedback_input = st.text_area(
    "Student Feedback",
    placeholder="Example: Student is weak in understanding flip-flops and counters, especially the J-K flip flop timing diagram.",
    help="Enter the student's current difficulties or feedback from an assessment."
)
analyze_click = st.button("🚀 Analyze & Recommend")
st.markdown('</div>', unsafe_allow_html=True)

def normalize_youtube_links(text: str) -> str:
    """Normalize and sanitize YouTube links so Streamlit renders valid click targets."""
    if not text:
        return text

    def _strip_trailing(url: str) -> str:
        # LLM outputs often include trailing punctuation after URLs.
        return url.rstrip(").,;:!?]>")

    # Normalize youtu.be short links to youtube.com/watch?v=...
    def _normalize_short(match: re.Match) -> str:
        video_id = match.group(1)
        return f"https://www.youtube.com/watch?v={video_id}"

    text = re.sub(
        r"https?://(?:www\.)?youtu\.be/([A-Za-z0-9_-]{11})(?:\S*)?",
        _normalize_short,
        text,
    )

    # Clean trailing punctuation for any YouTube URL.
    return re.sub(
        r"https?://(?:www\.)?(?:youtube\.com|youtu\.be)/[^\s)\]}]+[)\]}.,;:!?]*",
        lambda m: _strip_trailing(m.group(0)),
        text,
    )

# --- Logic Execution ---
if analyze_click:
    if not feedback_input:
        st.warning("Please enter some feedback first!")
    else:
        with st.status("Providing Feedback ...", expanded=True) as status:
            st.write("🔍 Analyzing feedback against course modules...")
            prompts = load_prompts()
            subject_details = load_subject_details()
            
            st.write("🤖 Consulting the Strands Advisor agent...")
            try:
                # We need to run the async agent logic in a way that works with Streamlit's sync nature
                # Check for existing loop
                try:
                    loop = asyncio.get_event_loop()
                except RuntimeError:
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                
                # Execute the agent and ensure result is a string
                raw_result = loop.run_until_complete(agent_logic(
                    prompts=prompts,
                    subject_details=subject_details,
                    feedback=feedback_input
                ))
                result = str(raw_result)
                
                status.update(label="Analysis Complete!", state="complete", expanded=False)
                
                # Display Results
                st.markdown("## 🎯 Learning Recommendations")
                
                if "Execution Error" in result:
                    st.error(f"The advisor encountered an issue: {result}")
                    st.info("💡 Tip: Check if YouTube API key is set and Ollama is running.")
                else:
                    st.markdown("### 📚 Your Personalized Study Guide")
                    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
                    
                    # Enhanced parsing for better layout
                    # Try to separate topics and videos
                    content = str(result)
                    content = normalize_youtube_links(content)
                    
                    # Replace headings with our styled ones
                    content = content.replace("## ", "#### ") # Standardize
                    
                    # Render the markdown
                    st.markdown(content)
                    
                    st.markdown('</div>', unsafe_allow_html=True)
                    st.success("You're all set! Follow these resources to master the topics.")
                    
            except Exception as e:
                status.update(label="Execution Failed", state="error")
                st.error(f"Critical System Error: {e}")

# --- Footer ---
st.divider()
st.caption("Built with Strands SDK, YouTube MCP, and Streamlit. © 2026 Academic Advisor AI.")
