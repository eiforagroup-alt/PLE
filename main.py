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

def apply_saas_layout(mode: str):
  if mode == "Dark":
    bg, card, txt, sub, brd, acc, active_bg = (
        "#090A0F",
        "#11131C",
        "#F8FAFC",
        "#94A3B8",
        "#222738",
        "#10B981",
        "#1A2030",
    )
  else:
    bg, card, txt, sub, brd, acc, active_bg = (
        "#F4F6F9",
        "#FFFFFF",
        "#0F172A",
        "#475569",
        "#CBD5E1",
        "#059669",
        "#ECFDF5",
    )

  st.markdown(
      f"""<style>
      [data-testid="collapsedControl"], section[data-testid="stSidebar"] {{ display: none !important; }}
      .block-container {{ padding-top: 1.2rem !important; max-width: 1360px !important; }}
      .stApp {{ background-color: {bg} !important; color: {txt} !important; }}
      .stApp p, .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp h4 {{ color: {txt} !important; }}

      div[data-testid="stMetric"] {{
          background: {card} !important;
          border: 1px solid {brd} !important;
          border-radius: 2px !important;
          padding: 16px 18px !important;
      }}
      div[data-testid="stMetricLabel"] p {{
          color: {sub} !important;
          font-size: 0.76rem !important;
          font-weight: 700 !important;
          text-transform: uppercase;
          letter-spacing: 0.05em;
      }}
      div[data-testid="stMetricValue"] > div {{
          color: {txt} !important;
          font-size: 1.65rem !important;
          font-weight: 800 !important;
      }}
      div[data-testid="stMetricDelta"] > div {{ color: {acc} !important; font-weight: 600 !important; }}

      div[data-testid="stVerticalBlockBorderWrapper"] {{
          background: {card} !important;
          border: 1px solid {brd} !important;
          border-radius: 2px !important;
      }}
      .stButton > button, div[data-testid="stFormSubmitButton"] > button {{
          background: {card} !important;
          color: {txt} !important;
          border: 1px solid {brd} !important;
          border-radius: 2px !important;
          font-weight: 600 !important;
          font-size: 0.84rem !important;
          padding: 7px 10px !important;
      }}
      .stButton > button:hover, div[data-testid="stFormSubmitButton"] > button:hover {{
          background: {active_bg} !important;
          border-color: {acc} !important;
      }}
      div[data-baseweb="input"] > div, div[data-baseweb="select"] > div, textarea {{
          border-radius: 2px !important;
      }}
      </style>""",
      unsafe_allow_html=True,
  )

apply_saas_layout(st.session_state.theme)

if not auth_db.render_auth_gate():
  st.stop()

auth_db.save_user_workspace()

def go_to(target):
  st.session_state.nav_page = target

NAV_ITEMS = (
    "📊 Dashboard",
    "📦 Products",
    "🛒 Orders",
    "💰 Money & Profit",
    "🧾 Expenses",
    "🔍 Competitor Research",
    "🚀 Business Studio",
    "🎬 AI Video Studio",
    "📑 Help & Resources",
)

top_brand, top_status, top_settings = st.columns((3, 2, 1.3))
brand_name = st.session_state.profile["name"] or "CommerceOS"
top_brand.markdown(f"### 💠 {brand_name}")

user_email = (
    st.session_state.auth_user.email
    if st.session_state.get("auth_user")
    else "Local Mode"
)
top_status.caption(f"🟢 {user_email} • **{st.session_state.user_plan}**")

with top_settings:
  with st.popover("⚙️ Workspace", use_container_width=True):
    st.session_state.theme = st.selectbox(
        "Theme",
        ("Light", "Dark"),
        index=("Light", "Dark").index(st.session_state.theme),
    )
    st.session_state.guided_mode = st.toggle(
        "Beginner Guided Tips", value=st.session_state.guided_mode
    )
    st.session_state.api_key = st.text_input(
        "Gemini API Key", value=st.session_state.api_key, type="password"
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

nav_cols = st.columns(len(NAV_ITEMS))
for col, label in zip(nav_cols, NAV_ITEMS):
  icon, short_label = label.split(" ", 1)
  marker = "▪ " if st.session_state.nav_page == label else ""
  col.button(
      f"{marker}{icon} {short_label}",
      key=f"nav_{label}",
      on_click=go_to,
      args=(label,),
      use_container_width=True,
  )

st.divider()

guided = st.session_state.guided_mode
api_key = st.session_state.api_key
page = st.session_state.nav_page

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
            " sale in **Orders**."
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
          p for p in st.session_state.products if p.get("stock", 0) <= 15
      )
      if not st.session_state.products:
        st.caption(
            "Step 1: Add your first SKU in **Products** to start tracking"
            " inventory."
        )
      elif low_items:
        for item in low_items:
          st.warning(
              f"**{item['sku']}** ({item['name']}) — only"
              f" **{item['stock']}** left"
          )
      else:
        st.success("All catalog SKUs are above low-stock thresholds.")

    with st.container(border=True):
      st.markdown("#### 🛒 Recent Orders")
      if st.session_state.orders:
        rec_df = pd.DataFrame(st.session_state.orders).tail(5)
        st.dataframe(
            rec_df[["ref", "product", "revenue", "status"]],
            use_container_width=True,
            hide_index=True,
        )
      else:
        st.caption("No customer orders recorded yet.")

elif page == "📦 Products":
  ops_finance.render_products_page(guided)
elif page == "🛒 Orders":
  ops_finance.render_orders_page(guided)
elif page == "💰 Money & Profit":
  ops_finance.render_profit_page(guided)
elif page == "🧾 Expenses":
  ops_finance.render_expenses_page(guided)
elif page == "🔍 Competitor Research":
  tools.render_product_spy(api_key)
elif page == "🚀 Business Studio":
  tools.render_business_studio(api_key)
elif page == "🎬 AI Video Studio":
  video_studio.render_video_studio(api_key)
elif page == "📑 Help & Resources":
  billing.render_billing_panel()
  st.divider()
  with st.expander("📘 First-Day Quick-Start Guide", expanded=False):
    st.markdown(
        "1. **Add Your API Key:** Click **⚙️ Workspace** in the top-right"
        " corner and paste your Google AI Studio key.\n"
        "2. **Research & Validate:** Use **Competitor Research** to inspect"
        " pricing, flaws, and margins.\n"
        "3. **Build Your Catalog:** Add your products in **Products** (edit"
        " prices/costs anytime via the `⋮` menu).\n"
        "4. **Track Sales & Costs:** Record sales in **Orders** and costs in"
        " **Expenses**—your **Dashboard** updates automatically."
    )
