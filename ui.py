import streamlit as st

CSS = """
<style>
header[data-testid="stHeader"]{background:transparent}
[data-testid="stMain"]:focus,[data-testid="stMain"]:focus-visible{outline:none}
.stApp{background:
 radial-gradient(circle at 25% 25%,rgba(150,115,240,.75),transparent 35%),
 radial-gradient(circle at 75% 30%,rgba(110,165,250,.70),transparent 35%),
 radial-gradient(circle at 65% 75%,rgba(235,160,230,.55),transparent 35%),
 radial-gradient(circle at 30% 70%,rgba(130,215,235,.55),transparent 35%),
 #eeebff;
 background-size:180% 180%,200% 200%,170% 170%,190% 190%,auto;
 animation:flow 16s ease-in-out infinite alternate}
@keyframes flow{
 0%{background-position:0% 0%,100% 0%,100% 100%,0% 100%,0 0}
 33%{background-position:80% 30%,20% 70%,40% 10%,70% 20%,0 0}
 66%{background-position:30% 100%,0% 20%,0% 60%,100% 60%,0 0}
 100%{background-position:100% 60%,70% 100%,60% 0%,20% 0%,0 0}}
.block-container{max-width:1080px;padding-top:2.5rem}
h1,h2,h3{color:#1b2150;letter-spacing:-.01em}
.hero{text-align:center;background:linear-gradient(120deg,#20254b,#35345f,#6a55a8,#35345f);
 background-size:250% 100%;animation:drift 14s ease-in-out infinite alternate;
 border-radius:24px;padding:2rem 1.5rem;box-shadow:0 14px 34px rgba(53,52,95,.28)}
.hero h1{color:#fff!important;font-size:clamp(2.4rem,6vw,3.6rem);margin:0;padding:0}
.hero h1 span{color:#c9b8ff}
.hero .tag{color:#fff;font-size:1.15rem;letter-spacing:.12em;margin:.4rem 0 1rem}
.hero .pill{display:inline-block;background:rgba(255,255,255,.14);color:#fff;
 border-radius:99px;padding:.5rem 1.4rem}
.hero p.sub{color:#dcd8f5;margin:.9rem 0 0}
@keyframes drift{to{background-position:100% 0}}
.stTabs{padding:.6rem 1.2rem 1.2rem;box-shadow:0 8px 24px rgba(53,52,95,.1)}
.stTabs [data-baseweb="tab-list"]{gap:.3rem;flex-wrap:wrap}
.stButton>button{font-weight:600;transition:transform .15s,box-shadow .15s}
.stButton>button:hover{transform:translateY(-1px);box-shadow:0 6px 16px rgba(91,70,201,.22)}
section[data-testid="stSidebar"]{background:linear-gradient(180deg,#20254b,#35345f,#51447b)}
section[data-testid="stSidebar"] *{color:#f8f6ff}
[data-testid="stExpander"],.stTabs,[data-testid="stMetric"]{border-radius:30px!important;box-shadow:0 12px 32px rgba(105,85,175,.18)}
[data-testid="stExpander"]{overflow:hidden}
[data-testid="stExpander"] details{border:none!important}
[data-testid="stTextInputRootElement"],[data-testid="stTextAreaRootElement"],
[data-testid="stSelectbox"] div:has(>input),[data-testid="stFileUploaderDropzone"]{
 border-radius:22px!important;border:1px solid #cdbcf5!important;
 background:linear-gradient(110deg,#d9c8ff,#f4e6ff,#d5cdfd,#e6d6ff)!important;
 background-size:300% 100%!important;animation:lilac 5s linear infinite alternate;
 transition:transform .2s,box-shadow .2s}
[data-testid="stTextInputRootElement"] *,[data-testid="stTextAreaRootElement"] *,
[data-testid="stSelectbox"] div:has(>input) input{background:transparent!important}
[data-testid="stTextInputRootElement"]:hover,[data-testid="stTextAreaRootElement"]:hover,
[data-testid="stSelectbox"] div:has(>input):hover,[data-testid="stFileUploaderDropzone"]:hover,
[data-testid="stTextInputRootElement"]:focus-within,[data-testid="stTextAreaRootElement"]:focus-within{
 transform:translateY(-2px);box-shadow:0 8px 18px rgba(124,101,196,.3)}
.stButton>button,[data-testid="stAlertContainer"]{border-radius:99px}
[data-testid="stAlertContainer"]{background:rgba(255,255,255,.45)}
[data-testid="stTab"]{border-radius:99px;padding:.3rem .9rem;transition:transform .2s,background .2s}
[data-testid="stTab"]:hover{transform:translateY(-2px);background:#e3d6ff}
hr{display:none}
@media (prefers-reduced-motion:reduce){.stApp,.hero{animation:none}.stButton>button{transition:none}}
[data-testid="stExpander"],.stTabs,[data-testid="stVerticalBlockBorderWrapper"],[data-testid="stMetric"]{
 background:linear-gradient(120deg,#e9deff,#f1e6ff,#ddd4fb,#ebe0ff);
 background-size:300% 300%;animation:lilac 10s ease infinite alternate}
[data-testid="stExpander"] details,[data-testid="stExpander"] summary{background:transparent}
[data-testid="stMetric"]{border-radius:14px;padding:.8rem}
.stTextInput [data-baseweb="input"],.stTextArea [data-baseweb="textarea"],
.stSelectbox [data-baseweb="select"]>div,[data-testid="stFileUploaderDropzone"]{
 background:linear-gradient(120deg,#f3ecff,#e4d8fd)!important;
 transition:transform .2s,box-shadow .2s}
.stTextInput input,.stTextArea textarea{background:transparent!important}
.stTextInput [data-baseweb="input"]:hover,.stTextArea [data-baseweb="textarea"]:hover,
.stSelectbox [data-baseweb="select"]>div:hover,[data-testid="stFileUploaderDropzone"]:hover,
.stTextInput [data-baseweb="input"]:focus-within,.stTextArea [data-baseweb="textarea"]:focus-within{
 transform:translateY(-2px);box-shadow:0 8px 18px rgba(124,101,196,.3)}
.stButton>button{background:linear-gradient(110deg,#d9c8ff,#f0ddff,#c9c2fb,#d9c8ff);
 background-size:300% 100%;animation:lilac 5s linear infinite alternate;color:#1b2150;border:1px solid #c3b1f0}
.stTabs [data-baseweb="tab"]{transition:transform .2s}
.stTabs [data-baseweb="tab"]:hover{transform:translateY(-2px)}
[role="tabpanel"],.stAlert{animation:rise .5s ease}
@keyframes lilac{from{background-position:0% 50%}to{background-position:100% 50%}}
@keyframes rise{from{opacity:0;transform:translateY(10px)}}
@media (prefers-reduced-motion:reduce){.stApp *{animation:none!important;transition:none!important}}
</style>
"""

HERO = """
<div class="hero">
  <h1>LearnAble <span>AI</span></h1>
  <div class="tag">Learn • Practice • Grow</div>
  <div class="pill">Your Personal AI Learning Companion</div>
  <p class="sub">Learn programming at your own pace, in English or Tamil.<br>
  Build understanding, not just memorisation.</p>
</div>
"""


def apply_theme():
    st.markdown(CSS, unsafe_allow_html=True)


def hero():
    st.html(HERO)
