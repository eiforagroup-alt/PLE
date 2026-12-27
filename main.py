import auth_db
import billing
import ops_finance
import pandas as pd
import streamlit as st
import tools
import video_studio

st.set_page_config(
    page_title="CommerceOS — Business Operating System",
    page_icon="💠",
    layout="wide",
    initial_sidebar_state="collapsed",
)

ops_finance.init_ops_finance_state()
billing.init_billing_state()

if "nav_page" not in st.session_state:
  st.session_state.nav_page = "📊 Dashboard"
if "theme" not in st.session_state:
  st.session_state.theme = "Light"
if "guided_mode" not in st.session_state:
  st.session_state.guided_mode = True
if "api_key" not in st.session_state:
  st.session_state.api_key = ""
if "profile" not in st.session_state:
  st.session_state.profile = {
      "name": "",
      "niche": "",
      "channels": list(("Shopify", "Amazon")),
      "audience": "",
  }

def apply_bubble_theme(mode: str):
  if mode == "Dark":
    bg = "#0B0E14"
    card = "#141923"
    input_bg = "#1B2230"
    txt = "#F8FAFC"
    sub = "#94A3B8"
    brd = "#263042"
    acc = "#10B981"
    pill_hover = "#1E2636"
    shadow = "0 8px 24px rgba(0, 0, 0, 0.35)"
  else:
    bg = "#F1F5F9"
    card = "#FFFFFF"
    input_bg = "#F8FAFC"
    txt = "#0F172A"
    sub = "#475569"
    brd = "#E2E8F0"
    acc = "#059669"
    pill_hover = "#ECFDF5"
    shadow = "0 6px 20px rgba(15, 23, 42, 0.05)"

  st.markdown(
      f"""<style>
      /* Hide default Streamlit sidebar & header clutter */
      [data-testid="collapsedControl"], section[data-testid="stSidebar"], header[data-testid="stHeader"] {{
          display: none !important;
      }}
      .block-container {{
          padding-top: 1.5rem !important;
          padding-bottom: 2.5rem !important;
          max-width: 1320px !important;
      }}

      /* Global Theme Surface & Typography */
      .stApp {{
          background-color: {bg} !important;
          color: {txt} !important;
      }}
      .stApp p, .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp h4,
      div[data-testid="stMarkdownContainer"] p,
      div[data-testid="stWidgetLabel"] p {{
          color: {txt} !important;
      }}
      .stApp small, div[data-testid="stCaptionContainer"] p {{
          color: {sub} !important;
      }}

      /* Inputs, Selectboxes, Textareas & Popovers */
      div[data-baseweb="input"] > div,
      div[data-baseweb="select"] > div,
      textarea,
      div[data-testid="stPopoverBody"] {{
          background-color: {input_bg} !important;
          color: {txt} !important;
          border: 1px solid {brd} !important;
          border-radius: 14px !important;
      }}
      input, textarea {{
          color: {txt} !important;
          -webkit-text-fill-color: {txt} !important;
      }}

      /* Rounded Bubble Metric Cards */
      div[data-testid="stMetric"] {{
          background: {card} !important;
          border: 1px solid {brd} !important;
          border-radius: 18px !important;
          padding: 18px 20px !important;
          box-shadow: {shadow} !important;
      }}
      div[data-testid="stMetricLabel"] p {{
          color: {sub} !important;
          font-size: 0.78rem !important;
          font-weight: 700 !important;
          text-transform: uppercase;
          letter-spacing: 0.04em;
      }}
      div[data-testid="stMetricValue"] > div {{
          color: {txt} !important;
          font-size: 1.65rem !important;
          font-weight: 800 !important;
      }}
      div[data-testid="stMetricDelta"] > div {{
          color: {acc} !important;
          font-weight: 600 !important;
      }}

      /* Rounded Bubble Bento Containers */
      div[data-testid="stVerticalBlockBorderWrapper"] {{
          background: {card} !important;
          border: 1px solid {brd} !important;
          border-radius: 18px !important;
          padding: 6px !important;
          box-shadow: {shadow} !important;
      }}

      /* Pill-Shaped Rounded Buttons */
      .stButton > button,
      div[data-testid="stFormSubmitButton"] > button,
      div[data-testid="stPopover"] > button {{
          background: {card} !important;
          color: {txt} !important;
          border: 1px solid {brd} !important;
          border-radius: 999px !important;
          font-weight: 600 !important;
          font-size: 0.85rem !important;
          padding: 8px 16px !important;
          transition: all 0.15s ease !important;
      }}
      .stButton > button:hover,
      div[data-testid="stFormSubmitButton"] > button:hover,
      div[data-testid="stPopover"] > button:hover {{
          background: {pill_hover} !important;
          border-color: {acc} !important;
          transform: translateY(-1px);
      }}
      </style>""",
      unsafe_allow_html=True,
  )

apply_bubble_theme(st.session_state.theme)

if not auth_db.render_auth_gate():
  st.stop()

auth_db.save_user_workspace()

def go_to(target):
  st.session_state.nav_page = target

PRIMARY_NAV = (
    "📊 Dashboard",
    "📦 Products",
    "🛒 Orders",
    "💰 Money & Profit",
    "🧾 Expenses",
    "🔍 Competitor Research",
    "🚀 Business Studio",
    "🎬 AI Video Studio",
)

# --- TOP HEADER BAR ---
h_brand, h_user, h_help, h_settings = st.columns((2.6, 2.2, 1.3, 1.3))
brand_name = st.session_state.profile["name"] or "CommerceOS"
h_brand.markdown(f"### 💠 {brand_name}")

user_email = (
    st.session_state.auth_user.email
    if st.session_state.get("auth_user")
    else "Workspace Ready"
)
h_user.caption(f"🟢 {user_email} • **{st.session_state.user_plan}**")

h_help.button(
    "📑 Help & Billing",
    on_click=go_to,
    args=("📑 Help & Resources",),
    use_container_width=True,
)

with h_settings:
  with st.popover("⚙️ Settings", use_container_width=True):
    chosen_theme = st.selectbox(
        "Appearance Theme",
        ("Light", "Dark"),
        index=("Light", "Dark").index(st.session_state.theme),
    )
    if chosen_theme != st.session_state.theme:
      st.session_state.theme = chosen_theme
      st.rerun()

    st.session_state.guided_mode = st.toggle(
        "Beginner Guided Tips", value=st.session_state.guided_mode
    )
    st.session_state.api_key = st.text_input(
        "Google AI Studio Key",
        value=st.session_state.api_key,
        type="password",
        placeholder="Paste key...",
    ).strip()
    st.divider()
    bp = st.session_state.profile
    bp["name"] = st.text_input("Brand Name", bp["name"])
    bp["niche"] = st.text_input("Niche", bp["niche"])
    bp["audience"] = st.text_input("Target Buyer", bp["audience"])
    if st.session_state.get("auth_user"):
      if st.button("🚪 Sign Out", use_container_width=True):
        st.session_state.auth_user = None
        st.session_state.products = list()
        st.session_state.orders = list()
        st.session_state.expenses = list()
        st.rerun()

# --- CLEAN 2-ROW PILL NAVIGATION (4 + 4 SO TEXT NEVER WRAPS OR CRAMPS) ---
row1_cols = st.columns(4)
for col, label in zip(row1_cols, PRIMARY_NAV[:4]):
  mark = "● " if st.session_state.nav_page == label else ""
  col.button(
      f"{mark}{label}",
      key=f"nav_{label}",
      on_click=go_to,
      args=(label,),
      use_container_width=True,
  )

row2_cols = st.columns(4)
for col, label in zip(row2_cols, PRIMARY_NAV[4:]):
  mark = "● " if st.session_state.nav_page == label else ""
  col.button(
      f"{mark}{label}",
      key=f"nav_{label}",
      on_click=go_to,
      args=(label,),
      use_container_width=True,
  )

st.write("")

guided = st.session_state.guided_mode
api_key = st.session_state.api_key
page = st.session_state.nav_page

# ==========================================
# DASHBOARD — ROUNDED BENTO GRID
# ==========================================
if page == "📊 Dashboard":
  active_ords = list(
      o for o in st.session_state.orders if o.get("status") != "Returned"
  )
  rev = sum(o.get("revenue", 0.0) for o in active_ords)
  cogs = sum(o.get("cogs", 0.0) for o in active_ords)
  opex = sum(e.get("amount", 0.0) for e in st.session_state.expenses)
  net = rev - cogs - opex
  margin_pct = (net / rev * 100) if rev > 0 else 0.0
  pend = sum(1 for o in st.session_state.orders if o.get("status") == "Pending")
  stk = sum(p.get("stock", 0) for p in st.session_state.products)

  k1, k2, k3, k4 = st.columns(4)
  k1.metric("Total Revenue", f"${rev:,.2f}", f"{len(active_ords)} orders")
  k2.metric("Estimated Net Profit", f"${net:,.2f}", f"{margin_pct:.1f}% margin")
  k3.metric("Total Orders", f"{len(st.session_state.orders)}", f"{pend} pending")
  k4.metric(
      "Active Products",
      f"{len(st.session_state.products)}",
      f"{stk:,} units in stock",
  )

  st.write("")
  bento_left, bento_right = st.columns((1.7, 1))

  with bento_left:
    with st.container(border=True):
      st.markdown("#### 📈 Revenue vs. Costs Breakdown")
      if rev > 0 or (cogs + opex) > 0:
        chart_df = pd.DataFrame(
            {"USD ($)": (rev, cogs + opex, max(net, 0.0))},
            index=("Total Revenue", "Total Costs", "Net Profit"),
        )
        st.bar_chart(chart_df, height=230)
      else:
        st.info(
            "No financial activity yet. Add a SKU in **Products** and record a"
            " sale in **Orders** to see live charts."
        )

    with st.container(border=True):
      st.markdown("#### ⚡ Recommended Next Actions")
      a1, a2, a3 = st.columns(3)
      a1.button(
          "📦 Add Products",
          on_click=go_to,
          args=("📦 Products",),
          use_container_width=True,
      )
      a2.button(
          "🔍 Research Competitors",
          on_click=go_to,
          args=("🔍 Competitor Research",),
          use_container_width=True,
      )
      a3.button(
          "🎬 Create Video Ad",
          on_click=go_to,
          args=("🎬 AI Video Studio",),
          use_container_width=True,
      )

  with bento_right:
    with st.container(border=True):
      st.markdown("#### ⚠️ Low-Stock & Business Alerts")
      low_items = list(
