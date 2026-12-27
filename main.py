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
      "channels": ["Shopify", "Amazon"],
      "audience": "",
  }

ui_theme.apply_square_executive_theme(st.session_state.theme)

# --- AUTHENTICATION GATE (SUPABASE) ---
if not auth_db.render_auth_gate():
  st.stop()

# Auto-sync user workspace to Supabase on every interaction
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
SECONDARY_NAV = ("📑 Help & Resources",)

with st.sidebar:
  brand_disp = st.session_state.profile["name"] or "CommerceOS"
  st.markdown(f"## 💠 {brand_disp}")
  if st.session_state.get("auth_user"):
    st.caption(
        f"🟢 {st.session_state.auth_user.email} •"
        f" **{st.session_state.user_plan}**"
    )
  else:
    st.caption("Simple on the surface. Powerful underneath.")

  st.session_state.nav_page = st.radio(
      "Main Workspace",
      PRIMARY_NAV + SECONDARY_NAV,
      index=(PRIMARY_NAV + SECONDARY_NAV).index(st.session_state.nav_page),
      label_visibility="collapsed",
  )

  st.divider()
  with st.expander("⚙️ Settings & Appearance", expanded=False):
    st.session_state.theme = st.selectbox(
        "Color Theme",
        ("Light", "Dark"),
        index=("Light", "Dark").index(st.session_state.theme),
    )
    st.session_state.guided_mode = st.toggle(
        "Beginner Guided Tips",
        value=st.session_state.guided_mode,
        help="Shows helpful descriptions and tips under page titles.",
    )
    st.session_state.api_key = st.text_input(
        "Google AI Studio Key",
        value=st.session_state.api_key,
        type="password",
        placeholder="Paste key...",
    ).strip()
    st.caption(
        "🟢 AI Connected" if st.session_state.api_key else "⚪ Add key to enable AI"
    )
    if st.session_state.get("auth_user"):
      if st.button("🚪 Sign Out", use_container_width=True):
        st.session_state.auth_user = None
        st.session_state.products = []
        st.session_state.orders = []
        st.session_state.expenses = []
        st.rerun()

  with st.expander("🏢 Business Profile", expanded=False):
    bp = st.session_state.profile
    bp["name"] = st.text_input("Brand Name", bp["name"])
    bp["niche"] = st.text_input("Niche / Category", bp["niche"])
    bp["audience"] = st.text_input("Target Buyer", bp["audience"])

guided = st.session_state.guided_mode
api_key = st.session_state.api_key
page = st.session_state.nav_page

# ==========================================
# 1. SQUARE-BOX BENTO DASHBOARD
# ==========================================
if page == "📊 Dashboard":
  ui_theme.page_banner(
      "📊 Business Command Centre",
      "Your real-time overview of revenue, net profit, inventory health, and"
      " recommended next steps.",
      guided,
  )

  active_ords = [
      o for o in st.session_state.orders if o.get("status") != "Returned"
  ]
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
            "No financial activity recorded yet. Add a product and record an"
            " order to see live revenue and profit charts."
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
      low_items = [
          p for p in st.session_state.products if p.get("stock", 0) <= 15
      ]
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
  ui_theme.page_banner(
      "🔍 Competitor Research & Sourcing",
      "Analyze competitor product links, generate marketplace listings, and"
      " draft factory quote requests.",
      guided,
  )
  tools.render_product_spy(api_key)

elif page == "🚀 Business Studio":
  ui_theme.page_banner(
      "🚀 AI Business Creation Studio",
      "Turn an idea into a brand identity, color palette, business plan, and"
      " step-by-step launch checklist.",
      guided,
  )
  tools.render_business_studio(api_key)

elif page == "🎬 AI Video Studio":
  ui_theme.page_banner(
      "🎬 AI Video & Presenter Studio",
      "Upload a product photo, customize your presenter and voice, select a"
      " script, and generate video ads.",
      guided,
  )
  video_studio.render_video_studio(api_key)

elif page == "📑 Help & Resources":
  ui_theme.page_banner(
      "📑 Help, Admin Docs, Billing & AI Advisor",
      "Manage your subscription tier, generate contract templates, get"
      " contextual business advice, and review your quick-start guide.",
      guided,
  )
  billing.render_billing_panel()
  st.divider()
  with st.expander("📘 First-Day Quick-Start Guide", expanded=False):
    st.markdown(
        "1. **Add Your API Key:** Open **Settings & Appearance** in the left"
        " sidebar and paste your free Google AI Studio key.\n"
        "2. **Research & Validate:** Use **Competitor Research** to inspect"
        " pricing, flaws, and margins.\n"
        "3. **Build Your Catalog:** Add your products in **Products** (edit"
        " prices/costs anytime via the `⋮` menu).\n"
        "4. **Track Sales & Costs:** Record sales in **Orders** and costs in"
        " **Expenses**—your **Dashboard** updates automatically."
    )
  tools.render_docs_advisor(api_key)
