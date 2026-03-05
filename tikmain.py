import streamlit as st
import requests
import time
import random
import string

# --- 1. إعدادات الصفحة ---
st.set_page_config(page_title="TikTok Sniper | 7o.f", page_icon="📱", layout="wide")

# --- 2. التنسيق (CSS) ---
st.markdown("""
    <style>
    .stApp { background-color: #0d1117; color: #adbac7; }
    [data-testid="stVerticalBlock"] > div:has(div.element-container) {
        background-color: #161b22; border: 1px solid #30363d; border-radius: 12px; padding: 20px;
    }
    .stButton>button { width: 100%; border-radius: 8px; font-weight: 600; height: 45px; }
    .user-entry { font-family: monospace; padding: 4px; border-left: 3px solid #ff0050; background: #0d1117; margin-bottom: 2px; font-size: 13px; }
    .footer { 
        position: fixed; left: 0; bottom: 0; width: 100%; 
        background: #0d1117; padding: 10px; text-align: center; 
        border-top: 1px solid #30363d; color: #00f2ea; z-index: 100;
    }
    .made-in { font-weight: bold; margin-top: 5px; color: #adbac7; }
    </style>
    """, unsafe_allow_html=True)

if "data" not in st.session_state:
    st.session_state.data = {"valid": [], "taken": [], "error": []}
if "is_running" not in st.session_state: 
    st.session_state.is_running = False

st.title("📱 TikTok User Sniper")

left_col, right_col = st.columns([1, 2], gap="large")

with left_col:
    st.subheader("⚙️ Settings")
    is_ar = st.radio("Language", ["العربية", "English"], horizontal=True, label_visibility="collapsed") == "العربية"
    
    gen_limit = st.slider("الكمية" if is_ar else "Count", 100, 100000, 5000, 100)
    u_len = st.number_input("Username Length" if not is_ar else "عدد أحرف اليوزر", 2, 24, 4)
    u_prefix = st.text_input("يبدأ اليوزر بـ" if is_ar else "User Starts With", value="")
    
    speed_option = st.select_slider(
        "Scanning Speed" if not is_ar else "سرعة الفحص",
        options=["Slow", "Normal", "Fast", "Extreme"],
        value="Normal"
    )
    
    # السرعات لـ تيك توك (أبطأ قليلاً لتجنب الحظر السريع)
    delay_map = {"Slow": 1.5, "Normal": 0.8, "Fast": 0.4, "Extreme": 0.1}
    current_delay = delay_map[speed_option]
    
    use_under = st.checkbox("ضع شرطة أو نقطة باليوزر" if is_ar else "Add Underscore/Dot")
    use_numbers = st.checkbox("إضافة أرقام باليوزر" if is_ar else "Add numbers", value=True)

    st.divider()
    
    if not st.session_state.is_running:
        if st.button("🚀 " + ("ابدأ" if is_ar else "Start"), type="primary"):
            st.session_state.is_running = True
            st.rerun()
    else:
        if st.button("🛑 " + ("إيقاف" if is_ar else "Stop"), type="secondary"):
            st.session_state.is_running = False
            st.rerun()

    if st.button("🗑️ " + ("مسح" if is_ar else "Clear")):
        st.session_state.data = {k: [] for k in st.session_state.data}
        st.rerun()

    if st.session_state.data["valid"]:
        st.download_button(
            label="📥 " + ("حفظ المتاح" if is_ar else "Save Valid"),
            data="\n".join(st.session_state.data["valid"]),
            file_name="users.txt",
            mime="text/plain",
            use_container_width=True
        )

with right_col:
    stats_placeholder = st.empty()
    tabs_placeholder = st.empty()

def update_ui():
    with stats_placeholder:
        total = sum(len(v) for v in st.session_state.data.values())
        m = st.columns(3)
        m[0].metric("TOTAL", total)
        m[1].metric("AVAILABLE ✅", len(st.session_state.data["valid"]))
        m[2].metric("TAKEN ❌", len(st.session_state.data["taken"]))
    
    with tabs_placeholder:
        tabs = st.tabs(["✅ متاح", "❌ مستخدم", "⚠️ أخطاء"] if is_ar else ["✅ Available", "❌ Taken", "⚠️ Errors"])
        cats = ["valid", "taken", "error"]
        for i, cat in enumerate(cats):
            with tabs[i]:
                for item in reversed(st.session_state.data[cat][-12:]):
                    st.markdown(f'<div class="user-entry">{item}</div>', unsafe_allow_html=True)

update_ui()

# --- محرك القنص لـ تيك توك ---
if st.session_state.is_running:
    # تيك توك يسمح بـ (حروف، أرقام، شرطة سفلية، نقطة)
    chars = string.ascii_lowercase
    if use_numbers:
        chars += string.digits
    
    while st.session_state.is_running:
        total_found = sum(len(v) for v in st.session_state.data.values())
        if total_found >= gen_limit:
            st.session_state.is_running = False; st.rerun(); break
            
        needed = max(0, u_len - len(u_prefix))
        body = "".join(random.choices(chars, k=needed))
        user = u_prefix + body
        
        # إضافة النقطة أو الشرطة (تيك توك لا يقبل النقطة في آخر اليوزر)
        if use_under and len(user) > 3:
            l_u = list(user); idx = random.randint(1, len(l_u) - 2)
            l_u[idx] = random.choice(["_", "."])
            user = "".join(l_u)

        try:
            # استخدام API الفحص العام لتيك توك
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
            }
            r = requests.get(f"https://www.tiktok.com/@{user}", headers=headers, timeout=1.5)
            
            # تيك توك يرجع 404 إذا كان اليوزر متاحاً
            if r.status_code == 404:
                st.session_state.data["valid"].append(user)
            elif r.status_code == 200:
                st.session_state.data["taken"].append(user)
            elif r.status_code == 429:
                # إذا حصل حظر IP
                time.sleep(10)
            else:
                st.session_state.data["error"].append(user)
        except:
            pass
        
        update_ui()
        if current_delay > 0: time.sleep(current_delay)

# الفوتر - السطر الأول حقوق، السطر الثاني السعودية
st.markdown(f"""
    <div class="footer">
        <div>Developed by: 7o.f | discord: 7o.f | Mode: {speed_option}</div>
        <div class="made-in">Made in Saudi Arabia 🇸🇦</div>
    </div>
""", unsafe_allow_html=True)
