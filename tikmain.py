import streamlit as st
import requests
import time
import random
import string
import base64

st.set_page_config(page_title="TikTok Sniper | 7o.f", page_icon="📱", layout="wide")

if "data" not in st.session_state: st.session_state.data = {"valid": [], "taken": [], "error": []}
if "is_running" not in st.session_state: st.session_state.is_running = False
if "theme" not in st.session_state: st.session_state.theme = "dark"

bg = "#0d1117" if st.session_state.theme == "dark" else "#ffffff"
txt = "#adbac7" if st.session_state.theme == "dark" else "#1c1e21"

st.markdown(f"""<style>
    .stApp {{ background-color: {bg}; color: {txt}; }}
    [data-testid="stVerticalBlock"] > div:has(div.element-container) {{ background-color: {"#161b22" if st.session_state.theme=="dark" else "#f0f2f5"}; border: 1px solid #30363d; border-radius: 12px; padding: 20px; }}
    .stButton>button {{ width: 100%; border-radius: 8px; font-weight: 600; height: 45px; background-color: #ff0050 !important; color: white; border:none; }}
    .user-entry {{ font-family: monospace; padding: 6px; border-left: 3px solid #ff0050; background: {bg}; margin-bottom: 3px; color: #e6edf3; }}
    .footer {{ position: fixed; left: 0; bottom: 0; width: 100%; background: {bg}; padding: 10px; text-align: center; border-top: 1px solid #30363d; color: #ff0050; z-index: 100; }}
</style>""", unsafe_allow_html=True)

with open("image_1.png", "rb") as f: #
    img_b64 = base64.b64encode(f.read()).decode()

st.markdown(f'<div style="display:flex;align-items:center;gap:15px;"><img src="data:image/png;base64,{img_b64}" width="50"><h1>TIKTOK SNIPER USER</h1></div>', unsafe_allow_html=True)

col1, col2 = st.columns([1, 2], gap="large")

with col1:
    if st.button("☀️ Light / 🌑 Dark"):
        st.session_state.theme = "light" if st.session_state.theme == "dark" else "dark"
        st.rerun()
    
    u_len = st.number_input("Length", 2, 24, 4)
    u_prefix = st.text_input("Starts With")
    u_suffix = st.text_input("Ends With") # خيار النهاية
    
    use_sym = st.checkbox("Add . or _")
    
    if not st.session_state.is_running:
        if st.button("🚀 START", type="primary"): st.session_state.is_running = True; st.rerun()
    else:
        if st.button("🛑 STOP", type="primary"): st.session_state.is_running = False; st.rerun()
    
    if st.button("🗑️ CLEAR"): st.session_state.data = {k: [] for k in st.session_state.data}; st.rerun()
    if st.session_state.data["valid"]:
        st.download_button("📥 SAVE", "\n".join(st.session_state.data["valid"]), "users.txt")

with col2:
    d = st.session_state.data
    st.columns(3)[0].metric("TOTAL", sum(len(v) for v in d.values()))
    t = st.tabs(["✅ Available", "❌ Taken", "⚠️ Error"])
    for i, cat in enumerate(["valid", "taken", "error"]):
        with t[i]:
            for item in reversed(d[cat][-12:]): st.markdown(f'<div class="user-entry">{item}</div>', unsafe_allow_html=True)

if st.session_state.is_running:
    body_len = max(1, u_len - len(u_prefix) - len(u_suffix))
    user = u_prefix + "".join(random.choices(string.ascii_lowercase + string.digits, k=body_len)) + u_suffix
    if use_sym and len(user) > 3:
        l = list(user); l[random.randint(1, len(l)-2)] = random.choice([".", "_"]); user = "".join(l)
    
    try:
        h = {"User-Agent": "Mozilla/5.0"}
        r = requests.get(f"https://www.tiktok.com/@{user}", headers=h, timeout=0.5) # سرعة 0.5
        if r.status_code == 404: st.session_state.data["valid"].append(user)
        elif r.status_code == 200: st.session_state.data["taken"].append(user)
    except: pass
    st.rerun()

st.markdown(f'<div class="footer">Developed by: 7o.f | discord: 7o.f | Mode: Extreme<br>Made in Saudi Arabia 🇸🇦</div>', unsafe_allow_html=True)
