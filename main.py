from datetime import date
import json
import re
import time
import pandas as pd
import requests
import streamlit as st
from google import genai

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="CommerceOS — AI Business Operating System",
    page_icon="💠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- SESSION STATE INITIALIZATION (NO FAKE HARDCODED METRICS) ---
if "theme_mode" not in st.session_state:
  st.session_state.theme_mode = "Dark"
if "business_profile" not in st.session_state:
  st.session_state.business_profile = {
      "name": "",
      "niche": "",
      "channels": ["Shopify", "Amazon"],
      "currency": "USD",
      "audience": "",
  }
if "products_df" not in st.session_state:
  st.session_state.products_df = pd.DataFrame(
      columns=["SKU", "Product", "Channel", "Price", "Cost", "Stock", "Reorder_At"]
  )
if "orders_df" not in st.session_state:
  st.session_state.orders_df = pd.DataFrame(
      columns=["Date", "Order_ID", "Channel", "Product", "Qty", "Revenue", "Status"]
  )
if "expenses_df" not in st.session_state:
  st.session_state.expenses_df = pd.DataFrame(
      columns=["Date", "Category", "SKU_Ref", "Amount", "Notes"]
  )
if "chat_history" not in st.session_state:
  st.session_state.chat_history = []

# --- THEME ENGINE (LIGHT / DARK / SYSTEM) ---
def apply_theme(mode: str):
  if mode == "Light":
    bg = "#f8fafc"
    card_bg = "#ffffff"
    text = "#0f172a"
    subtext = "#475569"
    border = "#e2e8f0"
    accent = "#2563eb"
  elif mode == "Dark":
    bg = "#090d16"
    card_bg = "#111827"
    text = "#f8fafc"
    subtext = "#94a3b8"
    border = "#1e293b"
    accent = "#38bdf8"
  else:  # System Adaptive CSS
    st.markdown(
        """
        <style>
        @media (prefers-color-scheme: light) {
            .stApp { background-color: #f8fafc; color: #0f172a; }
            div[data-testid="stMetric"] { background: #ffffff; border: 1px solid #e2e8f0; }
        }
        @media (prefers-color-scheme: dark) {
            .stApp { background-color: #090d16; color: #f8fafc; }
            div[data-testid="stMetric"] { background: #111827; border: 1px solid #1e293b; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
    return

  st.markdown(
      f"""
      <style>
      .stApp {{ background-color: {bg}; color: {text}; }}
      .os-banner {{
          background: {card_bg};
          border: 1px solid {border};
          border-left: 5px solid {accent};
          border-radius: 12px;
          padding: 18px 22px;
          margin-bottom: 18px;
      }}
      .os-title {{ font-size: 1.65rem; font-weight: 800; color: {text}; margin: 0; }}
      .os-sub {{ font-size: 0.9rem; color: {subtext}; margin-top: 4px; }}
      div[data-testid="stMetric"] {{
          background: {card_bg};
          border: 1px solid {border};
          border-radius: 12px;
          padding: 14px 16px;
      }}
      .stButton > button {{
          background: {accent};
          color: #ffffff;
          font-weight: 600;
          border-radius: 8px;
          border: none;
      }}
      </style>
      """,
      unsafe_allow_html=True,
  )


# --- AI & SCRAPER HELPERS ---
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
    if r.status_code == 200 and len(r.text) > 500 and "Robot Check" not in r.text:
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


# --- SIDEBAR: APPEARANCE, API KEY & BUSINESS PROFILE ---
with st.sidebar:
  st.markdown("## 💠 CommerceOS")
  st.caption("AI Business Operating System • v3.0")

  # Theme Switcher
  st.session_state.theme_mode = st.selectbox(
      "🎨 Appearance",
      ["Dark", "Light", "System"],
      index=["Dark", "Light", "System"].index(st.session_state.theme_mode),
  )
  apply_theme(st.session_state.theme_mode)

  # API Key
  api_key = st.text_input(
      "🔑 Google AI Studio Key", type="password", placeholder="Paste key..."
  ).strip()
  if api_key:
    st.success("AI Engine Connected")
  else:
    st.info("Add free Gemini key to enable AI modules")

  st.divider()
  # Business Profile (Feeds context to AI Assistant & Docs)
  with st.expander("🏢 Business Profile (Context)", expanded=False):
    bp = st.session_state.business_profile
    bp["name"] = st.text_input("Brand / Company Name", value=bp["name"])
    bp["niche"] = st.text_input("Niche / Category", value=bp["niche"])
    bp["audience"] = st.text_input("Target Customer", value=bp["audience"])
    bp["channels"] = st.multiselect(
        "Active Sales Channels",
        ["Shopify", "Amazon", "Etsy", "eBay", "WooCommerce", "Independent Site", "Social Media"],
        default=bp["channels"],
    )

  with st.expander("🔌 Platform Integrations Status", expanded=False):
    st.caption("🟢 **Active:** Gemini AI, CSV Data Import/Export")
    st.caption("🟡 **Phase 2 Roadmap:** Supabase Multi-User Auth & DB")
    st.caption("⚪ **Phase 4 Roadmap:** Shopify, Amazon, Etsy, eBay, WooCommerce Live APIs (Requires OAuth & Seller Dev Keys)")

# --- HEADER ---
brand_label = st.session_state.business_profile["name"] or "Your Business"
st.markdown(
    f"""
    <div class="os-banner">
        <div class="os-title">💠 {brand_label} — Command Centre</div>
        <div class="os-sub">Multi-Channel Operations • AI Creation Studios • Transparent Financial Ledger</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- MAIN NAVIGATION ---
nav = st.tabs([
    "📊 Command Centre",
    "🚀 Business Creation",
    "📦 Product & Spy Studio",
    "🎬 Marketing & Ads",
    "⚙️ E-Com Operations",
    "💰 Finance & Accounting",
    "📑 Admin Docs & AI Advisor",
])

# ==========================================
# 1. MAIN DASHBOARD — BUSINESS COMMAND CENTRE
# ==========================================
with nav[0]:
  orders = st.session_state.orders_df
  expenses = st.session_state.expenses_df
  products = st.session_state.products_df

  total_rev = float(orders["Revenue"].sum()) if not orders.empty else 0.0
  total_exp = float(expenses["Amount"].sum()) if not expenses.empty else 0.0
  net_profit = total_rev - total_exp
  pending_cnt = int((orders["Status"] == "Pending").sum()) if not orders.empty else 0
  completed_cnt = int((orders["Status"] == "Completed").sum()) if not orders.empty else 0
  total_stock = int(products["Stock"].sum()) if not products.empty else 0
  low_stock_df = products[products["Stock"] <= products["Reorder_At"]] if not products.empty else pd.DataFrame()

  k1, k2, k3, k4, k5, k6 = st.columns(6)
  k1.metric("Total Revenue", f"${total_rev:,.2f}")
  k2.metric("Total Expenses", f"${total_exp:,.2f}")
  k3.metric("Net Profit", f"${net_profit:,.2f}")
  k4.metric("Pending Orders", f"{pending_cnt}")
  k5.metric("Completed Orders", f"{completed_cnt}")
  k6.metric("Inventory Units", f"{total_stock:,}", f"{len(low_stock_df)} Low Stock")

  if orders.empty and products.empty and expenses.empty:
    st.info(
        "📌 **Live Ledger Ready:** Your dashboard displays 100% real data from"
        " your Operations & Finance tabs (zero fake sample metrics). Add your"
        " first product, order, or expense—or import a CSV—to populate live charts."
    )
  else:
    c_left, c_right = st.columns([1.4, 1])
    with c_left:
      st.subheader("Revenue by Sales Channel")
      if not orders.empty:
        rev_by_ch = orders.groupby("Channel")["Revenue"].sum()
        st.bar_chart(rev_by_ch, height=240)
    with c_right:
      st.subheader("Low-Stock Alerts")
      if not low_stock_df.empty:
        st.dataframe(low_stock_df[["SKU", "Product", "Stock", "Reorder_At"]], use_container_width=True)
      else:
        st.success("All tracked SKUs are above reorder thresholds.")

# ==========================================
# 2. AI BUSINESS CREATION STUDIO
# ==========================================
with nav[1]:
  st.subheader("Launch a Business From Scratch")
  col1, col2 = st.columns(2)
  with col1:
    b_interest = st.text_input("Interests, Skills, or Market Niche", placeholder="e.g., Ergonomic home office gear or eco-friendly pet accessories")
    b_budget = st.selectbox("Starting Capital Tier", ["$0 - $500 (Digital / Dropship / Pre-sell)", "$500 - $2,500 (Lean Private Label)", "$2,500+ (Custom Brand Launch)"])
  with col2:
    b_channels = st.multiselect("Target Platforms", ["Shopify", "Amazon", "Etsy", "eBay", "WooCommerce", "TikTok Shop / Social"], default=["Shopify", "Amazon"])
    b_goal = st.selectbox("Output Needed", ["Full Brand Identity + Names + Color Palette", "Lean 1-Page Business Plan", "Step-by-Step Launch Checklist"])

  if st.button("⚡ Generate Business Blueprint", use_container_width=True):
    if not api_key or not b_interest:
      st.warning("Enter your Google AI Studio key in the sidebar and a niche/interest first.")
    else:
      with st.spinner("Building blueprint..."):
