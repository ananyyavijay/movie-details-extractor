import streamlit as st
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel
from typing import List, Optional
from langchain_core.output_parsers import PydanticOutputParser
import json

load_dotenv()

# ─── Page Config ────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="CineExtract",
    page_icon="🎬",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# ─── Custom CSS ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;0,700;1,400&family=DM+Sans:wght@300;400;500&display=swap');

/* ── Root Variables ── */
:root {
    --cream:     #FAF7F2;
    --warm-bg:   #F5EFE6;
    --card-bg:   #FFFDF9;
    --gold:      #C9923F;
    --gold-lt:   #E8B96A;
    --ink:       #2C2416;
    --ink-mid:   #5A4E3C;
    --ink-lt:    #8C7E6A;
    --border:    #E6DDD0;
    --accent:    #7B3F20;
    --teal:      #2D7D6F;
    --shadow:    rgba(44, 36, 22, 0.10);
}

/* ── Global Reset ── */
html, body, [data-testid="stAppViewContainer"] {
    background-color: var(--cream) !important;
    font-family: 'DM Sans', sans-serif !important;
    color: var(--ink) !important;
}

[data-testid="stHeader"] { background: transparent !important; }
[data-testid="stToolbar"] { display: none !important; }
.block-container { padding: 2rem 1.5rem 4rem !important; max-width: 760px !important; }

/* ── Hero Header ── */
.hero {
    text-align: center;
    padding: 2.5rem 1rem 1.5rem;
    position: relative;
}
.hero-badge {
    display: inline-block;
    background: var(--gold);
    color: #fff;
    font-size: 0.7rem;
    font-weight: 500;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    padding: 4px 14px;
    border-radius: 20px;
    margin-bottom: 0.75rem;
}
.hero h1 {
    font-family: 'Playfair Display', serif !important;
    font-size: 3rem !important;
    font-weight: 700 !important;
    color: var(--ink) !important;
    line-height: 1.1 !important;
    margin: 0 0 0.5rem !important;
    letter-spacing: -0.02em;
}
.hero h1 em {
    font-style: italic;
    color: var(--gold);
}
.hero p {
    color: var(--ink-lt) !important;
    font-size: 0.95rem !important;
    font-weight: 300 !important;
    margin: 0 !important;
}
.divider {
    width: 48px; height: 2px;
    background: linear-gradient(90deg, var(--gold), var(--gold-lt));
    margin: 1.25rem auto 2rem;
    border-radius: 2px;
}

/* ── Input Card ── */
.input-card {
    background: var(--card-bg);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 1.75rem;
    box-shadow: 0 4px 24px var(--shadow);
    margin-bottom: 1.5rem;
}
.input-label {
    font-size: 0.72rem;
    font-weight: 500;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: var(--ink-lt);
    margin-bottom: 0.6rem;
}

/* ── Textarea Overrides ── */
textarea {
    background: var(--warm-bg) !important;
    border: 1.5px solid var(--border) !important;
    border-radius: 10px !important;
    color: var(--ink) !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 0.93rem !important;
    line-height: 1.6 !important;
    padding: 0.85rem 1rem !important;
    transition: border-color 0.2s !important;
}
textarea:focus { border-color: var(--gold) !important; outline: none !important; box-shadow: 0 0 0 3px rgba(201,146,63,0.12) !important; }

/* ── Button ── */
div[data-testid="stButton"] > button {
    width: 100% !important;
    background: linear-gradient(135deg, var(--gold) 0%, var(--accent) 100%) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 10px !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 0.88rem !important;
    font-weight: 500 !important;
    letter-spacing: 0.06em !important;
    padding: 0.7rem 1.5rem !important;
    cursor: pointer !important;
    transition: opacity 0.2s, transform 0.15s !important;
    box-shadow: 0 4px 16px rgba(201,146,63,0.35) !important;
    margin-top: 0.75rem !important;
}
div[data-testid="stButton"] > button:hover {
    opacity: 0.92 !important;
    transform: translateY(-1px) !important;
}
div[data-testid="stButton"] > button:active { transform: translateY(0) !important; }

/* ── Result Card ── */
.result-card {
    background: var(--card-bg);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 2rem;
    box-shadow: 0 4px 24px var(--shadow);
    animation: fadeUp 0.4s ease;
    margin-top: 1rem;
}
@keyframes fadeUp {
    from { opacity:0; transform:translateY(12px); }
    to   { opacity:1; transform:translateY(0);    }
}

/* ── Movie Title block ── */
.movie-title-block { margin-bottom: 1.4rem; }
.movie-title {
    font-family: 'Playfair Display', serif !important;
    font-size: 2rem !important;
    font-weight: 700 !important;
    color: var(--ink) !important;
    line-height: 1.15 !important;
    margin: 0 0 0.3rem !important;
}
.movie-year {
    font-size: 0.82rem;
    font-weight: 500;
    letter-spacing: 0.1em;
    color: var(--gold);
    text-transform: uppercase;
}

/* ── Metadata Pill Row ── */
.pills { display:flex; flex-wrap:wrap; gap:8px; margin-bottom:1.4rem; }
.pill {
    display: inline-flex; align-items: center; gap: 5px;
    background: var(--warm-bg);
    border: 1px solid var(--border);
    border-radius: 20px;
    padding: 4px 12px;
    font-size: 0.78rem;
    font-weight: 500;
    color: var(--ink-mid);
}
.pill.genre  { background:#FFF4E6; border-color:#E8B96A; color:var(--accent); }
.pill.rating { background:#E8F5F2; border-color:#8DC8BF; color:var(--teal); font-weight:600; }

/* ── Info Grid ── */
.info-grid { display:grid; grid-template-columns:1fr 1fr; gap:1rem 1.5rem; margin-bottom:1.4rem; }
.info-item {}
.info-key {
    font-size: 0.68rem;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: var(--ink-lt);
    font-weight: 500;
    margin-bottom: 4px;
}
.info-val {
    font-size: 0.9rem;
    color: var(--ink);
    font-weight: 400;
    line-height: 1.45;
}

/* ── Summary ── */
.summary-block {
    background: var(--warm-bg);
    border-left: 3px solid var(--gold);
    border-radius: 0 8px 8px 0;
    padding: 1rem 1.2rem;
}
.summary-block p {
    font-family: 'Playfair Display', serif !important;
    font-style: italic !important;
    font-size: 0.93rem !important;
    line-height: 1.7 !important;
    color: var(--ink-mid) !important;
    margin: 0 !important;
}

/* ── Error / Info ── */
.err-box {
    background: #FEF2F2; border: 1px solid #FECACA;
    border-radius: 10px; padding: 1rem 1.2rem;
    color: #991B1B; font-size: 0.88rem; margin-top:1rem;
}
.info-box {
    background: #EFF6FF; border: 1px solid #BFDBFE;
    border-radius: 10px; padding: 1rem 1.2rem;
    color: #1D4ED8; font-size: 0.88rem; margin-top: 0.5rem;
}

/* ── Spinner override ── */
[data-testid="stSpinner"] > div { border-top-color: var(--gold) !important; }

/* ── Tip text ── */
.tip { font-size:0.78rem; color:var(--ink-lt); margin-top:0.5rem; text-align:center; }
</style>
""", unsafe_allow_html=True)


# ─── Pydantic Model ──────────────────────────────────────────────────────────
class Movie(BaseModel):
    title: str
    release_year: int
    genre: List[str]
    director: Optional[str] = None
    cast: List[str]
    rating: Optional[float] = None
    summary: str


# ─── LangChain Setup ─────────────────────────────────────────────────────────
@st.cache_resource
def get_chain():
    from langchain.chat_models import init_chat_model
    model = init_chat_model("groq:llama-3.1-8b-instant")
    parser = PydanticOutputParser(pydantic_object=Movie)
    prompt = ChatPromptTemplate.from_messages([
        ("system",
         """You are an information extraction system.

Extract movie details from the given paragraph.

IMPORTANT:
- Follow the format instructions STRICTLY.
- Return ONLY valid JSON.
- Do NOT add explanations or extra text.
- If a field is missing, return null.

{format_instructions}
"""),
        ("human", "{parragraph}")
    ])
    return model, parser, prompt


def extract_movie(paragraph: str) -> dict:
    model, parser, prompt = get_chain()
    final_prompt = prompt.invoke({
        "parragraph": paragraph,
        "format_instructions": parser.get_format_instructions()
    })
    response = model.invoke(final_prompt)
    raw = response.content.strip()
    # Strip markdown fences if present
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    return json.loads(raw.strip())


# ─── Hero Header ─────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <div class="hero-badge">AI Powered</div>
    <h1>Cine<em>Extract</em></h1>
    <p>Paste any movie paragraph — get structured data instantly.</p>
</div>
<div class="divider"></div>
""", unsafe_allow_html=True)

# ─── Input Section ───────────────────────────────────────────────────────────
st.markdown('<div class="input-card">', unsafe_allow_html=True)
st.markdown('<div class="input-label">📝 Movie Paragraph</div>', unsafe_allow_html=True)

paragraph = st.text_area(
    label="paragraph_input",
    label_visibility="collapsed",
    placeholder="e.g. The Dark Knight (2008), directed by Christopher Nolan, stars Christian Bale as Batman and Heath Ledger as the Joker. It is a critically acclaimed action thriller rated 9.0 on IMDb...",
    height=160,
    key="paragraph_input"
)

run = st.button("✦  Extract Movie Details", key="extract_btn")
st.markdown('</div>', unsafe_allow_html=True)

st.markdown('<p class="tip">Powered by Llama 3.1 · LangChain · Groq</p>', unsafe_allow_html=True)

# ─── Extraction & Result ─────────────────────────────────────────────────────
if run:
    if not paragraph.strip():
        st.markdown('<div class="info-box">⚠️ Please enter a movie paragraph first.</div>', unsafe_allow_html=True)
    else:
        with st.spinner("Extracting movie details…"):
            try:
                data = extract_movie(paragraph)

                st.markdown('<div class="input-label" style="margin-top:1.5rem;">🎬 Extracted Movie Data</div>', unsafe_allow_html=True)
                st.json(data)

            except json.JSONDecodeError as e:
                st.markdown(f'<div class="err-box">⚠️ Could not parse model response as JSON.<br><small>{e}</small></div>', unsafe_allow_html=True)
            except Exception as e:
                st.markdown(f'<div class="err-box">⚠️ Error: {e}</div>', unsafe_allow_html=True)