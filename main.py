import auth_db
import billing
import ops_finance
import pandas as pd
import streamlit as st
import tools
import ui_theme
import video_studio

st.set_page_config(
    page_title="CommerceOS — Business Operating System",
    page_icon="💠",
    layout="wide",
    initial_sidebar_state="expanded",
)

ops_finance.init_ops_finance_state()
billing.init_billing_state()

PRIMARY_SECTIONS = (
    "📊 Dashboard",
    "📦 Products",
    "🛒 Orders",
    "💰 Money & Profit",
    "🧾 Expenses",
    "🔍 Competitor Research",
    "🚀 Business Studio",
    "🎬 AI Video Studio",
)
SECONDARY_SECTIONS = (
    "📑 Help & Resources",
    "⚙️ Settings",
)
ALL_SECTIONS = PRIMARY_SECTIONS + SECONDARY_SECTIONS

if (
    "nav_page" not in st.session_state
    or st.session_state.nav_page not in ALL_SECTIONS
):
  st.session_state.nav_page = "📊 Dashboard"
if "theme" not in st.session_state or st.session_state.theme not in (
    "Dark",
    "Light",
):
  st.session_state.theme = "Dark"
if "guided_mode" not in st.session_state:
  st.session_state.guided_mode = True
if "api_key" not in st.session_state:
  st.session_state.api_key = ""
if "profile" not in st.session_state or not isinstance(
    st.session_state.profile, dict
):
  st.session_state.profile = {
      "name": "",
      "niche": "",
      "channels": list(("Shopify", "Amazon")),
      "audience": "",
  }

ui_theme.apply_theme(st.session_state.theme)

if not auth_db.render_auth_gate():
  st.stop()


def go_to(target: str):
  if target in ALL_SECTIONS:
    st.session_state.nav_page = target


def sync_settings_theme():
  st.session_state.theme = st.session_state.settings_theme_select


# --- RESPONSIVE COLLAPSIBLE LEFT SIDEBAR ---
with st.sidebar:
  brand_name = st.session_state.profile.get("name") or "CommerceOS"
  st.markdown(f"## 💠 {brand_name}")
  if st.session_state.get("auth_user"):
    st.caption(f"🟢 {st.session_state.auth_user.email}")
  else:
    st.caption("Multi-Channel Business OS")

  st.divider()
  st.caption("MAIN WORKSPACE")
  st.radio(
      "Navigation",
      ALL_SECTIONS,
      key="nav_page",
      label_visibility="collapsed",
  )

  st.divider()
  st.selectbox(
      "🎨 Theme Mode",
      ("Dark", "Light"),
      key="theme",
  )

  if st.session_state.get("auth_user"):
    if st.button("🚪 Sign Out", use_container_width=True):
      st.session_state.auth_user = None
      st.session_state.products = list()
      st.session_state.orders = list()
      st.session_state.expenses = list()
      st.rerun()

guided = st.session_state.guided_mode
api_key = st.session_state.api_key
page = st.session_state.nav_page

# ==========================================
# 1. DASHBOARD
# ==========================================
if page == "📊 Dashboard":
  ui_theme.page_header(
      "📊 Business Overview",
      "Track your revenue, net profit, order activity, and stock alerts in one"
      " place.",
      guided,
  )

  active_ords = list(
      o for o in st.session_state.orders if o.get("status") != "Returned"
  )
  rev = sum(float(o.get("revenue", 0.0)) for o in active_ords)
  cogs = sum(float(o.get("cogs", 0.0)) for o in active_ords)
  opex = sum(float(e.get("amount", 0.0)) for e in st.session_state.expenses)
  net = rev - cogs - opex
  margin_pct = (net / rev * 100) if rev > 0 else 0.0
  pend = sum(1 for o in st.session_state.orders if o.get("status") == "Pending")
  stk = sum(int(p.get("stock", 0)) for p in st.session_state.products)

  k1, k2, k3, k4 = st.columns(4)
  k1.metric("Total Revenue", f"${rev:,.2f}", f"{len(active_ords)} active orders")
  k2.metric("Estimated Net Profit", f"${net:,.2f}", f"{margin_pct:.1f}% margin")
  k3.metric("Total Orders", f"{len(st.session_state.orders)}", f"{pend} pending")
  k4.metric(
      "Active Products",
      f"{len(st.session_state.products)}",
      f"{stk:,} units in stock",
  )

  st.write("")
  bento_left, bento_right = st.columns((1.65, 1))

  with bento_left:
    with st.container(border=True):
      st.markdown("#### 📈 Revenue vs. Costs")
      if rev > 0 or (cogs + opex) > 0:
        chart_df = pd.DataFrame(
            {"USD ($)": (rev, cogs + opex, max(net, 0.0))},
            index=("Total Revenue", "Total Costs", "Net Profit"),
        )
        st.bar_chart(chart_df, height=240)
      else:
        st.info(
            "Your revenue and profit chart will appear automatically once you"
            " add a product in **Products** and log your first sale in"
            " **Orders**."
        )

    with st.container(border=True):
      st.markdown("#### ⚡ Recommended Next Actions")
      a1, a2, a3 = st.columns(3)
      a1.button(
          "📦 Manage Products",
          on_click=go_to,
          args=("📦 Products",),
          use_container_width=True,
      )
      a2.button(
          "🛒 Record an Order",
          on_click=go_to,
          args=("🛒 Orders",),
          use_container_width=True,
      )
      a3.button(
          "🔍 Research Competitors",
          on_click=go_to,
          args=("🔍 Competitor Research",),
          use_container_width=True,
      )

  with bento_right:
    with st.container(border=True):
      st.markdown("#### ⚠️ Low-Stock & Business Alerts")
      low_items = list(
          p for p in st.session_state.products if int(p.get("stock", 0)) <= 15
      )
      if not st.session_state.products:
        st.caption(
            "No products added yet. Open **Products** to add your first SKU."
        )
      elif low_items:
        for item in low_items:
          st.warning(
              f"**{item['sku']}** ({item['name']}) — only"
              f" **{item['stock']}** left"
          )
      else:
        st.success("All catalog products have healthy stock levels.")

    with st.container(border=True):
      st.markdown("#### 🧾 Recent Orders")
      if st.session_state.orders:
        rec_df = pd.DataFrame(st.session_state.orders).tail(5)
        st.dataframe(
            rec_df[["ref", "product", "revenue", "status"]],
            use_container_width=True,
            hide_index=True,
        )
      else:
        st.caption("No orders recorded yet. Your latest sales will show here.")

# ==========================================
# 2–8. EXISTING WORKSPACES (PRESERVED)
# ==========================================
elif page == "📦 Products":
  ops_finance.render_products_page(guided)

elif page == "🛒 Orders":
  ops_finance.render_orders_page(guided)

elif page == "💰 Money & Profit":
  ops_finance.render_profit_page(guided)

elif page == "🧾 Expenses":
  ops_finance.render_expenses_page(guided)

elif page == "🔍 Competitor Research":
  ui_theme.page_header(
      "🔍 Competitor Research",
      "Analyze competitor listings, generate product copy, and draft supplier"
      " quotes.",
      guided,
  )
  tools.render_product_spy(api_key)

elif page == "🚀 Business Studio":
  ui_theme.page_header(
      "🚀 Business Studio",
      "Generate brand names, color palettes, business plans, and launch"
      " checklists.",
      guided,
  )
  tools.render_business_studio(api_key)

elif page == "🎬 AI Video Studio":
  ui_theme.page_header(
      "🎬 AI Video Studio",
      "Upload a product photo, customize your presenter and voice, and create"
      " video ads.",
      guided,
  )
  video_studio.render_video_studio(api_key)

# ==========================================
# SECONDARY: HELP & RESOURCES / SETTINGS
# ==========================================
elif page == "📑 Help & Resources":
  ui_theme.page_header(
      "📑 Help & Resources",
      "Review the quick-start guide, manage your plan, and generate business"
      " documents.",
      guided,
  )
  with st.expander("📘 Beginner Quick-Start Guide", expanded=True):
    st.markdown(
        "1. **Connect AI (Optional):** Open **Settings** in the left sidebar"
        " and paste your free Google AI Studio key.\n"
        "2. **Add Your Products:** Go to **Products** to enter your items,"
        " retail prices, and unit costs.\n"
        "3. **Record Sales & Costs:** Log customer sales in **Orders** and"
        " business bills in **Expenses**.\n"
        "4. **Monitor Profit:** Check **Dashboard** and **Money & Profit**"
        " anytime to see real-time margins."
    )
  billing.render_billing_panel()
  st.divider()
  tools.render_docs_advisor(api_key)

elif page == "⚙️ Settings":
  ui_theme.page_header(
      "⚙️ Workspace Settings",
      "Customize your appearance theme, guided tips, AI key, and business"
      " profile.",
      guided,
  )
  c1, c2 = st.columns(2)
  with c1:
    with st.container(border=True):
      st.markdown("#### 🎨 Appearance & Guidance")
      st.selectbox(
          "Theme Preference",
          ("Dark", "Light"),
          index=("Dark", "Light").index(st.session_state.theme),
          key="settings_theme_select",
          on_change=sync_settings_theme,
      )

      st.session_state.guided_mode = st.toggle(
          "Beginner Guided Descriptions",
          value=st.session_state.guided_mode,
          help="Displays helpful 1-line explanations under each section title.",
      )
      st.session_state.api_key = st.text_input(
          "Google AI Studio Key",
          value=st.session_state.api_key,
          type="password",
          placeholder="Paste your Gemini API key...",
      ).strip()
      st.caption(
          "🟢 AI Connected"
          if st.session_state.api_key
          else "⚪ Paste key to enable AI tools"
      )

  with c2:
    with st.container(border=True):
      st.markdown("#### 🏢 Business Profile")
      bp = st.session_state.profile
      bp["name"] = st.text_input(
          "Brand / Store Name",
          bp.get("name", ""),
          placeholder="e.g., Apex Home Co.",
      )
      bp["niche"] = st.text_input(
          "Niche / Category",
          bp.get("niche", ""),
          placeholder="e.g., Ergonomic desk accessories",
      )
      bp["audience"] = st.text_input(
          "Target Customer",
          bp.get("audience", ""),
