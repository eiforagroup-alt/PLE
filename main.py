import pandas as pd
import streamlit as st
import tools
import video_studio

st.set_page_config(page_title="CommerceOS", page_icon="💠", layout="wide")

PAGES = (
    "Home",
    "Business Studio",
    "Product Spy & RFQ",
    "AI Video & Ads",
    "Operations",
    "Finance",
    "Docs & Advisor",
)

if "page" not in st.session_state:
  st.session_state.page = "Home"
if "theme" not in st.session_state:
  st.session_state.theme = "Light"
if "profile" not in st.session_state:
  st.session_state.profile = {
      "name": "",
      "niche": "",
      "channels": list(("Shopify", "Amazon")),
      "audience": "",
  }
if "products" not in st.session_state:
  st.session_state.products = pd.DataFrame(
      columns=("SKU", "Product", "Channel", "Price", "Cost", "Stock")
  )
if "orders" not in st.session_state:
  st.session_state.orders = pd.DataFrame(
      columns=("Date", "Order_ID", "Channel", "Product", "Revenue", "Status")
  )
if "expenses" not in st.session_state:
  st.session_state.expenses = pd.DataFrame(
      columns=("Date", "Category", "SKU", "Amount", "Notes")
  )
if "gallery" not in st.session_state:
  st.session_state.gallery = list()


def go(target):
  st.session_state.page = target


def set_theme(mode):
  if mode == "Dark":
    bg, card, txt, brd, acc = (
        "#0b0f19",
        "#131a2a",
        "#f9fafb",
        "#1f2937",
        "#10b981",
    )
  else:
    bg, card, txt, brd, acc = (
        "#f6f7f9",
        "#ffffff",
        "#111827",
        "#e5e7eb",
        "#047857",
    )
  st.markdown(
      f"""<style>
      .stApp {{ background:{bg} !important; color:{txt} !important; }}
      .stApp p, .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp h4 {{ color:{txt} !important; }}
      section[data-testid="stSidebar"] {{ background:{card} !important; border-right:1px solid {brd}; }}
      div[data-testid="stMetric"] {{ background:{card} !important; border:1px solid {brd} !important; border-radius:12px; padding:12px; }}
      div[data-testid="stMetricValue"] > div {{ color:{acc} !important; font-weight:800 !important; }}
      .stButton > button {{ background:{card} !important; color:{txt} !important; border:1px solid {brd} !important; border-radius:10px !important; padding:14px !important; font-weight:600 !important; }}
      .stButton > button:hover {{ border-color:{acc} !important; }}
      </style>""",
      unsafe_allow_html=True,
  )


with st.sidebar:
  st.markdown("## 💠 CommerceOS")
  st.session_state.page = st.radio(
      "Workspace", PAGES, index=PAGES.index(st.session_state.page)
  )
  st.divider()
  st.session_state.theme = st.selectbox(
      "🎨 Theme",
      ("Light", "Dark"),
      index=("Light", "Dark").index(st.session_state.theme),
  )
  set_theme(st.session_state.theme)
  api_key = st.text_input("🔑 Gemini API Key", type="password").strip()
  st.success("AI Armed") if api_key else st.info("Paste Gemini key above")
  with st.expander("🏢 Business Profile"):
    bp = st.session_state.profile
    bp["name"] = st.text_input("Brand Name", bp["name"])
    bp["niche"] = st.text_input("Niche", bp["niche"])
    bp["audience"] = st.text_input("Target Buyer", bp["audience"])

page = st.session_state.page
st.markdown(
    f"### 💠 {st.session_state.profile['name'] or 'CommerceOS'} — {page}"
)

if page == "Home":
  ords = st.session_state.orders
  exps = st.session_state.expenses
  prods = st.session_state.products
  rev = float(ords["Revenue"].sum()) if not ords.empty else 0.0
  exp = float(exps["Amount"].sum()) if not exps.empty else 0.0
  pend = int((ords["Status"] == "Pending").sum()) if not ords.empty else 0
  stk = int(prods["Stock"].sum()) if not prods.empty else 0

  k1, k2, k3, k4, k5 = st.columns(5)
  k1.metric("Total Revenue", f"${rev:,.2f}")
  k2.metric("Total Expenses", f"${exp:,.2f}")
  k3.metric("Net Profit", f"${rev - exp:,.2f}")
  k4.metric("Pending Orders", f"{pend}")
  k5.metric("Inventory Units", f"{stk:,}")

  st.markdown("#### Run your business (Click any tool to open)")
  c1, c2, c3 = st.columns(3)
  c1.button(
      "🚀 Business Studio — Ideas & Launch Plan",
      on_click=go,
      args=("Business Studio",),
      use_container_width=True,
  )
  c2.button(
      "🔍 Product Spy & RFQ — Links & Quotes",
      on_click=go,
      args=("Product Spy & RFQ",),
      use_container_width=True,
  )
  c3.button(
      "📦 Operations — SKUs & Multi-Channel Orders",
      on_click=go,
      args=("Operations",),
      use_container_width=True,
  )

  c4, c5, c6 = st.columns(3)
  c4.button(
      "🎬 AI Video & Ads — Hooks & Scripts",
      on_click=go,
      args=("AI Video & Ads",),
      use_container_width=True,
  )
  c5.button(
      "💰 Finance — Profit Calculator & Ledger",
      on_click=go,
      args=("Finance",),
      use_container_width=True,
  )
  c6.button(
      "📑 Docs & Advisor — Contracts & AI Help",
      on_click=go,
      args=("Docs & Advisor",),
      use_container_width=True,
  )

  st.divider()
  st.markdown("#### Product photo gallery")
  g1, g2 = st.columns((1, 2))
  with g1:
    files = st.file_uploader(
        "Upload Product Photos",
        type=("png", "jpg", "jpeg", "webp"),
        accept_multiple_files=True,
    )
    if files:
      for f in files:
        if not any(x["name"] == f.name for x in st.session_state.gallery):
          st.session_state.gallery.append(
              {"name": f.name, "bytes": f.getvalue()}
          )
  with g2:
    if st.session_state.gallery:
      cols = st.columns(3)
      for i, item in enumerate(st.session_state.gallery):
        cols[i % 3].image(
            item["bytes"], caption=item["name"], use_container_width=True
        )
    else:
      st.info("Upload product shots on the left to build your visual library.")

elif page == "Business Studio":
  tools.render_business_studio(api_key)
elif page == "Product Spy & RFQ":
  tools.render_product_spy(api_key)
elif page == "AI Video & Ads":
  video_studio.render_video_studio(api_key)
elif page == "Operations":
  tools.render_operations()
elif page == "Finance":
  tools.render_finance()
elif page == "Docs & Advisor":
  tools.render_docs_advisor(api_key)
