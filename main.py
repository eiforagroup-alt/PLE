import auth_db
import billing
import ops_finance
import pandas as pd
import streamlit as st
import tools
import ui_theme
import video_studio

st.set_page_config(page_title="CommerceOS", page_icon="💠", layout="wide", initial_sidebar_state="collapsed")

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
  st.session_state.profile = {"name": "", "niche": "", "channels": list(("Shopify", "Amazon")), "audience": ""}

ui_theme.apply_bubble_theme(st.session_state.theme)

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

h_brand, h_user, h_help, h_settings = st.columns((2.6, 2.2, 1.3, 1.3))
h_brand.markdown(f"### 💠 {st.session_state.profile['name'] or 'CommerceOS'}")
user_email = st.session_state.auth_user.email if st.session_state.get("auth_user") else "Workspace Ready"
h_user.caption(f"🟢 {user_email} • **{st.session_state.user_plan}**")
h_help.button("📑 Help & Billing", on_click=go_to, args=("📑 Help & Resources",), use_container_width=True)

with h_settings:
  with st.popover("⚙️ Settings", use_container_width=True):
    chosen_theme = st.selectbox("Appearance Theme", ("Light", "Dark"), index=("Light", "Dark").index(st.session_state.theme))
    if chosen_theme != st.session_state.theme:
      st.session_state.theme = chosen_theme
      st.rerun()
    st.session_state.guided_mode = st.toggle("Beginner Guided Tips", value=st.session_state.guided_mode)
    st.session_state.api_key = st.text_input("Google AI Studio Key", value=st.session_state.api_key, type="password").strip()
    st.divider()
    bp = st.session_state.profile
    bp["name"] = st.text_input("Brand Name", bp["name"])
    bp["niche"] = st.text_input("Niche", bp["niche"])
    bp["audience"] = st.text_input("Target Buyer", bp["audience"])
    if st.session_state.get("auth_user") and st.button("🚪 Sign Out", use_container_width=True):
      st.session_state.auth_user = None
      st.session_state.products, st.session_state.orders, st.session_state.expenses = list(), list(), list()
      st.rerun()

for row_items in (PRIMARY_NAV[:4], PRIMARY_NAV[4:]):
  for col, label in zip(st.columns(4), row_items):
    mark = "● " if st.session_state.nav_page == label else ""
    col.button(f"{mark}{label}", key=f"nav_{label}", on_click=go_to, args=(label,), use_container_width=True)

st.write("")
guided, api_key, page = st.session_state.guided_mode, st.session_state.api_key, st.session_state.nav_page

if page == "📊 Dashboard":
  active_ords = list(o for o in st.session_state.orders if o.get("status") != "Returned")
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
  k4.metric("Active Products", f"{len(st.session_state.products)}", f"{stk:,} units in stock")

  st.write("")
  bento_left, bento_right = st.columns((1.7, 1))

  with bento_left:
    with st.container(border=True):
      st.markdown("#### 📈 Revenue vs. Costs Breakdown")
      if rev > 0 or (cogs + opex) > 0:
        st.bar_chart(pd.DataFrame({"USD ($)": (rev, cogs + opex, max(net, 0.0))}, index=("Total Revenue", "Total Costs", "Net Profit")), height=230)
      else:
        st.info("No financial activity yet. Add a SKU in **Products** and record a sale in **Orders** to see live charts.")

    with st.container(border=True):
      st.markdown("#### ⚡ Recommended Next Actions")
      a1, a2, a3 = st.columns(3)
      a1.button("📦 Add Products", on_click=go_to, args=("📦 Products",), use_container_width=True)
      a2.button("🔍 Research Competitors", on_click=go_to, args=("🔍 Competitor Research",), use_container_width=True)
      a3.button("🎬 Create Video Ad", on_click=go_to, args=("🎬 AI Video Studio",), use_container_width=True)

  with bento_right:
    with st.container(border=True):
      st.markdown("#### ⚠️ Low-Stock & Business Alerts")
      low_items = list(p for p in st.session_state.products if p.get("stock", 0) <= 15)
      if not st.session_state.products:
        st.caption("Step 1: Add your first SKU in **Products** to start tracking inventory.")
      elif low_items:
        for item in low_items:
          st.warning(f"**{item['sku']}** ({item['name']}) — only **{item['stock']}** left")
      else:
        st.success("All catalog SKUs are above low-stock thresholds.")

    with st.container(border=True):
      st.markdown("#### 🛒 Recent Orders")
      if st.session_state.orders:
        st.dataframe(pd.DataFrame(st.session_state.orders).tail(5)[["ref", "product", "revenue", "status"]], use_container_width=True, hide_index=True)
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
    st.markdown("1. **Add API Key:** Click **⚙️ Settings** above and paste your Google AI Studio key.\n2. **Research:** Use **Competitor Research** to inspect pricing & margins.\n3. **Catalog:** Add SKUs in **Products** (edit anytime via `⋮`).\n4. **Track:** Log sales in **Orders** and costs in **Expenses**.")
  tools.render_docs_advisor(api_key)
