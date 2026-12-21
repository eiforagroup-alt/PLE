from datetime import date
import json
import re
import time
import pandas as pd
import requests
import streamlit as st
from google import genai

st.set_page_config(
    page_title="CommerceOS — Business Operating System",
    page_icon="💠",
    layout="wide",
    initial_sidebar_state="expanded",
)

if "theme_mode" not in st.session_state:
  st.session_state.theme_mode = "Light"
if "business_profile" not in st.session_state:
  st.session_state.business_profile = {
      "name": "",
      "niche": "",
      "channels": ["Shopify", "Amazon"],
      "audience": "",
  }
if "products_df" not in st.session_state:
  st.session_state.products_df = pd.DataFrame(
      columns=[
          "SKU",
          "Product",
          "Channel",
          "Price",
          "Cost",
          "Stock",
          "Reorder_At",
      ]
  )
if "orders_df" not in st.session_state:
  st.session_state.orders_df = pd.DataFrame(
      columns=[
          "Date",
          "Order_ID",
          "Channel",
          "Product",
          "Qty",
          "Revenue",
          "Status",
      ]
  )
if "expenses_df" not in st.session_state:
  st.session_state.expenses_df = pd.DataFrame(
      columns=["Date", "Category", "SKU_Ref", "Amount", "Notes"]
  )
if "gallery_items" not in st.session_state:
  st.session_state.gallery_items = []


def apply_theme(mode: str):
  if mode == "Light":
    bg = "#f6f7f9"
    card_bg = "#ffffff"
    text = "#111827"
    subtext = "#4b5563"
    border = "#e5e7eb"
    accent = "#047857"
    input_bg = "#ffffff"
  elif mode == "Dark":
    bg = "#0b0f19"
    card_bg = "#131a2a"
    text = "#f9fafb"
    subtext = "#9ca3af"
    border = "#1f2937"
    accent = "#10b981"
    input_bg = "#111827"
  else:
    st.markdown(
        """
        <style>
        @media (prefers-color-scheme: light) {
            .stApp, .stApp p, .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp h4 { color: #111827 !important; }
            .stApp { background-color: #f6f7f9 !important; }
            .tool-card, div[data-testid="stMetric"] { background: #ffffff !important; border: 1px solid #e5e7eb !important; }
        }
        @media (prefers-color-scheme: dark) {
            .stApp, .stApp p, .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp h4 { color: #f9fafb !important; }
            .stApp { background-color: #0b0f19 !important; }
            .tool-card, div[data-testid="stMetric"] { background: #131a2a !important; border: 1px solid #1f2937 !important; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    return

  st.markdown(
      f"""
      <style>
      .stApp {{
          background-color: {bg} !important;
          color: {text} !important;
      }}
      .stApp p, .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp h4,
      div[data-testid="stMarkdownContainer"] p,
      div[data-testid="stWidgetLabel"] p {{
          color: {text} !important;
      }}
      section[data-testid="stSidebar"] {{
          background-color: {card_bg} !important;
          border-right: 1px solid {border};
      }}
      section[data-testid="stSidebar"] p, section[data-testid="stSidebar"] label,
      section[data-testid="stSidebar"] h2, section[data-testid="stSidebar"] span {{
          color: {text} !important;
      }}
      .tool-card {{
          background: {card_bg};
          border: 1px solid {border};
          border-radius: 12px;
          padding: 16px 18px;
          margin-bottom: 12px;
          box-shadow: 0 1px 3px rgba(0,0,0,0.06);
      }}
      .tool-title {{
          font-size: 1.02rem;
          font-weight: 700;
          color: {text};
          margin-bottom: 4px;
      }}
      .tool-desc {{
          font-size: 0.85rem;
          color: {subtext};
          margin: 0;
      }}
      .section-head {{
          font-size: 1.25rem;
          font-weight: 800;
          color: {text};
          margin-top: 14px;
          margin-bottom: 2px;
      }}
      .section-sub {{
          font-size: 0.88rem;
          color: {subtext};
          margin-bottom: 14px;
      }}
      div[data-testid="stMetric"] {{
          background: {card_bg} !important;
          border: 1px solid {border} !important;
          border-radius: 12px !important;
          padding: 14px 16px !important;
      }}
      div[data-testid="stMetricValue"] > div {{
          color: {accent} !important;
          font-weight: 800 !important;
      }}
      div[data-testid="stMetricLabel"] p {{
          color: {subtext} !important;
          font-weight: 600 !important;
      }}
      .stButton > button {{
          background-color: {accent} !important;
          color: #ffffff !important;
          font-weight: 600 !important;
          border-radius: 8px !important;
          border: none !important;
      }}
      .stButton > button p {{
          color: #ffffff !important;
      }}
      input, textarea {{
          background-color: {input_bg} !important;
          color: {text} !important;
      }}
      </style>
      """,
      unsafe_allow_html=True,
  )


def clean_product_url(url: str) -> str:
  url = url.strip().rstrip("\\/")
  asin_match = re.search(r"/(?:dp|gp/aw/d|gp/product)/([A-Z0-9]{10})", url)
  if "amazon." in url and asin_match:
    return f"https://amazon.com{asin_match.group(1)}"
  return url


def fetch_page_text(url: str) -> str:
  if not url:
    return ""
  try:
    r = requests.get(
        f"https://jina.ai{url}",
        headers={"User-Agent": "Mozilla/5.0"},
        timeout=18,
    )
    if (
        r.status_code == 200
        and len(r.text) > 500
        and "Robot Check" not in r.text
    ):
      return r.text[:14000]
  except Exception:
    pass
  return ""


def ask_gemini(api_key: str, prompt: str, json_mode: bool = False) -> str:
  client = genai.Client(api_key=api_key)
  models_to_try = ["gemini-3.5-flash-lite", "gemini-2.5-flash-lite"]
  config = {"response_mime_type": "application/json"} if json_mode else None
  last_error = ""
  for model_name in models_to_try:
    for _ in range(2):
      try:
        res = client.models.generate_content(
            model=model_name, contents=prompt, config=config
        )
        return res.text
      except Exception as e:
        last_error = str(e)
        if "503" in last_error or "429" in last_error:
          time.sleep(1.5)
          continue
        raise e
  raise RuntimeError(f"AI servers temporarily busy—retry in 10s. ({last_error})")


def render_tool_card(icon: str, title: str, desc: str):
  st.markdown(
      f"""
      <div class="tool-card">
          <div class="tool-title">{icon} {title}</div>
          <p class="tool-desc">{desc}</p>
      </div>
      """,
      unsafe_allow_html=True,
  )


with st.sidebar:
  st.markdown("## 💠 CommerceOS")
  st.caption("AI E-Commerce Operating System • v4.0")

  st.session_state.theme_mode = st.selectbox(
      "🎨 Theme Appearance",
      ["Light", "Dark", "System"],
      index=["Light", "Dark", "System"].index(st.session_state.theme_mode),
  )
  apply_theme(st.session_state.theme_mode)

  api_key = st.text_input(
      "🔑 Google AI Studio Key", type="password", placeholder="Paste key..."
  ).strip()
  if api_key:
    st.success("AI Engine Connected")
  else:
    st.info("Paste free Gemini key to enable AI tools")

  st.divider()
  with st.expander("🏢 Business Profile", expanded=False):
    bp = st.session_state.business_profile
    bp["name"] = st.text_input("Brand Name", value=bp["name"])
    bp["niche"] = st.text_input("Niche / Category", value=bp["niche"])
    bp["audience"] = st.text_input("Target Buyer", value=bp["audience"])
    bp["channels"] = st.multiselect(
        "Sales Channels",
        [
            "Shopify",
            "Amazon",
            "Etsy",
            "eBay",
            "WooCommerce",
            "Independent Site",
            "Social Media",
        ],
        default=bp["channels"],
    )

  with st.expander("🔌 Platform Connections", expanded=False):
    st.caption("🟢 **Live:** Gemini AI Engine, Asset Gallery, CSV Ledger")
    st.caption("🟡 **Next:** Supabase User Auth & Cloud Database")
    st.caption("⚪ **Planned:** Shopify, Amazon, Etsy, eBay & WooCommerce APIs")

brand_header = (
    st.session_state.business_profile["name"] or "CommerceOS Workspace"
)
st.markdown(f"### 💠 {brand_header}")

nav = st.tabs([
    "🏠 Home & Gallery",
    "🚀 Business Studio",
    "🔍 Product Spy & Listing",
    "🎬 AI Video & Ad Studio",
    "📦 Operations & Orders",
    "💰 Finance & Profit",
    "📑 Docs & AI Advisor",
])

with nav[0]:
  orders = st.session_state.orders_df
  expenses = st.session_state.expenses_df
  products = st.session_state.products_df

  total_rev = float(orders["Revenue"].sum()) if not orders.empty else 0.0
  total_exp = float(expenses["Amount"].sum()) if not expenses.empty else 0.0
  net_profit = total_rev - total_exp
  pending_cnt = (
      int((orders["Status"] == "Pending").sum()) if not orders.empty else 0
  )
  total_stock = int(products["Stock"].sum()) if not products.empty else 0

  k1, k2, k3, k4, k5 = st.columns(5)
  k1.metric("Total Revenue", f"${total_rev:,.2f}")
  k2.metric("Total Expenses", f"${total_exp:,.2f}")
  k3.metric("Net Profit", f"${net_profit:,.2f}")
  k4.metric("Pending Orders", f"{pending_cnt}")
  k5.metric("Inventory Units", f"{total_stock:,}")

  st.markdown(
      '<div class="section-head">Run your business</div>',
      unsafe_allow_html=True,
  )
  st.markdown(
      '<div class="section-sub">Research, validate, launch, and track every'
      " corner of your brand.</div>",
      unsafe_allow_html=True,
  )

  r1c1, r1c2, r1c3 = st.columns(3)
  with r1c1:
    render_tool_card(
        "🏭",
        "Supplier Finder & RFQ",
        "Generate factory quotes & MOQ inquiries for Alibaba.",
    )
  with r1c2:
    render_tool_card(
        "🔍",
        "Product Research & Spy",
        "Extract competitor pricing, flaws, and margin potential.",
    )
  with r1c3:
