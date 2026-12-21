import re
import time
import requests
import streamlit as st
from google import genai

# Page setup
st.set_page_config(
    page_title="PLE Command Center", page_icon="🚀", layout="wide"
)
st.title("🚀 Private Label E-Com Command Center")
st.caption(
    "All-in-One Competitor Spy, Profit Calculator & AI Ad Studio (Zero-Budget"
    " Edition)"
)


# Helper: Clean Amazon URLs to short /dp/ASIN format so readers don't get blocked
def clean_product_url(url: str) -> str:
  url = url.strip().rstrip("\\/")
  asin_match = re.search(r"/(?:dp|gp/aw/d|gp/product)/([A-Z0-9]{10})", url)
  if "amazon." in url and asin_match:
    domain_match = re.search(r"(https?://[^/]+)", url)
    domain = domain_match.group(1) if domain_match else "https://amazon.com"
    return f"{domain}/dp/{asin_match.group(1)}"
  return url


# Helper: Auto-retry with backup models if Google servers have a traffic spike
def ask_gemini(api_key: str, prompt: str) -> str:
  client = genai.Client(api_key=api_key)
  models_to_try = ["gemini-3.5-flash-lite", "gemini-2.5-flash-lite"]
  last_error = ""
  for model_name in models_to_try:
    for attempt in range(2):
      try:
        result = client.models.generate_content(
            model=model_name, contents=prompt
        )
        return result.text
      except Exception as e:
        last_error = str(e)
        if "503" in last_error or "429" in last_error:
          time.sleep(2)
          continue
        raise e
  raise RuntimeError(
      f"Google AI servers are temporarily busy. Try again in 10 seconds."
      f" ({last_error})"
  )


# Sidebar for your free Google AI Studio API Key
with st.sidebar:
  st.header("🔑 Setup")
  api_key = st.text_input(
      "Paste your Google AI Studio API Key:", type="password"
  ).strip()
  st.info(
      "Your key stays in your browser session and powers the AI analysis for"
      " free."
  )

# Create the 4 tabs of your software
tab1, tab2, tab3, tab4 = st.tabs([
    "🔍 Paste-a-Link Spy",
    "💰 Revenue & Profit",
    "🏭 Supplier Outreach",
    "🎬 AI Video Ad Studio",
])

# --- TAB 1: PASTE-A-LINK PRODUCT SPY ---
with tab1:
  st.subheader("Analyze Any Competitor Product Link")
  raw_url = st.text_input(
      "Paste an Amazon, Shopify, or AliExpress product link here:"
  )
  manual_notes = st.text_area(
      "Optional: Paste extra customer reviews or product details here (helpful"
      " if a site blocks automated reading):",
      height=120,
  )

  if st.button("Analyze Product & Find Private Label Opportunity"):
    if not api_key:
      st.error(
          "Please paste your Google AI Studio API key in the left sidebar"
          " first!"
      )
    elif not raw_url and not manual_notes:
      st.warning("Please paste a product link or some product text first.")
    else:
      product_url = clean_product_url(raw_url) if raw_url else ""
      with st.spinner(
          "Reading product page and analyzing private label opportunities..."
      ):
        page_content = ""
        if product_url:
          try:
            headers = {"User-Agent": "Mozilla/5.0"}
            response = requests.get(
                f"https://jina.ai{product_url}", headers=headers, timeout=25
            )
            if response.status_code == 200 and len(response.text) > 300:
              page_content = response.text[:14000]
            else:
              st.warning(
                  "Amazon/site limited automated reading—using any manual notes"
                  " + URL context."
              )
          except Exception:
            st.warning(
                "Could not auto-read the link directly—using any manual notes"
                " you pasted."
            )

        combined_data = (
            f"Cleaned URL: {product_url}\n\nWeb Content:\n{page_content}\n\nExtra"
            f" Notes/Reviews:\n{manual_notes}"
        )

        prompt = f"""
                You are an expert Private Label E-Commerce strategist. Analyze this competitor product data and give me:
                1. **Product Summary & Price Point**: What is it and what does it sell for?
                2. **Top Customer Complaints / Weaknesses**: What do buyers hate or wish was better?
                3. **Private Label Differentiation Plan**: 3 specific ways I can improve this product, bundle it, or upgrade the packaging to beat this competitor.
                4. **Target Audience & Pain Points**: Who buys this and why?
                5. **Estimated Sourcing Feasibility**: Is this easy to private label on Alibaba? What should I watch out for (defects, shipping size, compliance)?

                Product Data:
                {combined_data}
                """
        try:
          report = ask_gemini(api_key, prompt)
          st.markdown(report)
        except Exception as e:
          st.error(f"AI Error: {e}")

# --- TAB 2: REVENUE & PROFIT CALCULATOR ---
with tab2:
  st.subheader("Competitor Revenue & Private Label Profit Estimator")
  col1, col2 = st.columns(2)

  with col1:
    st.markdown("**Competitor Sales Estimator**")
    selling_price = st.number_input(
        "Selling Price ($ USD)", min_value=1.0, value=29.99, step=1.0
    )
    est_daily_sales = st.number_input(
        "Estimated Daily Units Sold", min_value=1, value=15, step=1
    )
    monthly_units = est_daily_sales * 30
    monthly_revenue = selling_price * monthly_units
    st.metric("Est. Monthly Units Sold", f"{monthly_units:,} units")
    st.metric("Est. Monthly Gross Revenue", f"${monthly_revenue:,.2f}")

  with col2:
    st.markdown("**Your Private Label Unit Economics**")
    unit_cost = st.number_input(
        "Alibaba Product + Packaging Cost per Unit ($)",
        min_value=0.1,
        value=4.50,
        step=0.25,
    )
    shipping_per_unit = st.number_input(
        "Freight Shipping to U.S. Warehouse per Unit ($)",
        min_value=0.1,
        value=1.50,
        step=0.25,
    )
    platform_fee_pct = st.slider(
        "Amazon FBA / 3PL + Referral Fees (%)", 10, 50, 32
    )
    ad_spend_pct = st.slider("Estimated PPC / Ad Spend (%)", 0, 40, 15)

    fee_dollars = selling_price * (platform_fee_pct / 100)
    ad_dollars = selling_price * (ad_spend_pct / 100)
    net_profit_per_unit = (
        selling_price - unit_cost - shipping_per_unit - fee_dollars - ad_dollars
    )
    net_margin = (net_profit_per_unit / selling_price) * 100
    monthly_net_profit = net_profit_per_unit * monthly_units

    st.metric(
        "Net Profit Per Unit",
        f"${net_profit_per_unit:,.2f}",
        f"{net_margin:.1f}% Margin",
    )
    st.metric("Est. Monthly Net Profit", f"${monthly_net_profit:,.2f}")

# --- TAB 3: SUPPLIER OUTREACH GENERATOR ---
with tab3:
  st.subheader("Alibaba Private Label Supplier Outreach")
  product_idea = st.text_input(
      "What product are you sourcing? (e.g., Insulated Stainless Steel Dog"
      " Bowl)"
  )
  custom_changes = st.text_input(
      "What custom changes/branding do you want? (e.g., Custom matte black"
      " finish, laser logo, custom box)"
  )
  target_qty = st.number_input(
      "Starting Order Quantity (MOQ)", min_value=50, value=200, step=50
  )

  if st.button("Generate Supplier Message"):
    if not api_key:
      st.error(
          "Please paste your Google AI Studio API key in the left sidebar"
          " first!"
      )
    elif not product_idea:
      st.warning("Enter your product idea first.")
    else:
      with st.spinner("Writing professional supplier inquiry..."):
        prompt = f"""
                Write a concise, professional Alibaba RFQ (Request for Quotation) message to a manufacturer for a private label product.
                Product: {product_idea}
                Customizations: {custom_changes}
                Initial Order Quantity: {target_qty} units (with plans to scale)
                Ask for: EXW and DDP shipping quotes to the USA, sample cost with shipping to Trinidad and Tobago, production lead time, and custom logo/packaging options. Keep it crisp and business-like so factories take me seriously.
                """
        try:
          msg = ask_gemini(api_key, prompt)
          st.code(msg, language="markdown")
        except Exception as e:
          st.error(f"AI Error: {e}")

# --- TAB 4: AI VIDEO AD STUDIO ---
with tab4:
  st.subheader("Viral TikTok / Reels Video Ad & AI Prompt Generator")
  ad_product = st.text_input(
      "Product Name & Key Benefit (e.g., Posture Corrector for Desk Workers -"
      " stops back pain in 15 mins)"
  )
  ad_audience = st.text_input(
      "Target Customer (e.g., Remote workers, gamers, nurses)"
  )

  if st.button("Generate Video Ad Scripts & AI Video Prompts"):
    if not api_key:
      st.error(
          "Please paste your Google AI Studio API key in the left sidebar"
          " first!"
      )
    elif not ad_product:
      st.warning("Enter your product name and benefit first.")
    else:
      with st.spinner("Creating scroll-stopping video scripts..."):
        prompt = f"""
                Create a complete short-form video ad package for TikTok, Instagram Reels, and YouTube Shorts for this private label product:
                Product: {ad_product}
                Audience: {ad_audience}

                Provide:
                1. **3 Scroll-Stopping Hooks (First 3 Seconds)**
                2. **Full 20-Second UGC (User-Generated Content) Voiceover Script**
                3. **Scene-by-Scene AI Video Prompts** (written specifically so I can paste them into free AI video generators like CapCut, Kling, or Google Veo to generate the visuals).
                """
        try:
          ad_pack = ask_gemini(api_key, prompt)
          st.markdown(ad_pack)
        except Exception as e:
          st.error(f"AI Error: {e}")
