import json
import re
import time
from google import genai
import ops_finance
import requests
import streamlit as st


def ask_ai(key, prompt, as_json=False):
  client = genai.Client(api_key=key)
  cfg = {"response_mime_type": "application/json"} if as_json else None
  for m in ("gemini-2.5-flash-lite", "gemini-2.5-flash"):
    for _ in range(2):
      try:
        return client.models.generate_content(
            model=m, contents=prompt, config=cfg
        ).text
      except Exception as e:
        if "503" in str(e) or "429" in str(e):
          time.sleep(1.5)
          continue
        raise e
  raise RuntimeError("AI servers busy—retry in 10s.")


def fetch_url(url):
  url = url.strip().rstrip("\\/")
  if not url:
    return "", ""
  if not url.startswith(("http://", "https://")):
    url = f"https://{url}"
  m = re.search(r"/(?:dp|gp/aw/d|gp/product)/([A-Z0-9]{10})", url)
  if "amazon." in url and m:
    url = "https://amazon.com" + m.group(1)
  try:
    r = requests.get(
        "https://jina.ai" + url,
        headers={"User-Agent": "Mozilla/5.0"},
        timeout=18,
    )
    if (
        r.status_code == 200
        and len(r.text) > 500
        and "Robot Check" not in r.text
    ):
      return url, r.text[:14000]
  except Exception:
    pass
  return url, ""


def render_business_studio(api_key):
  c1, c2 = st.columns(2)
  niche = c1.text_input(
      "Niche / Product Category", placeholder="e.g., Pet travel gear"
  )
  cap = c1.selectbox(
      "Capital",
      ("$0-$500 (Lean)", "$500-$2,500 (Private Label)", "$2,500+"),
  )
  ch = c2.multiselect(
      "Channels",
      ("Shopify", "Amazon", "Etsy", "eBay", "WooCommerce", "Social"),
      default=("Shopify", "Amazon"),
  )
  out = c2.selectbox(
      "Output",
      ("Brand Names + Hex Colors", "1-Page Business Plan", "Launch Checklist"),
  )
  if st.button("⚡ Generate Blueprint", use_container_width=True):
    if not api_key or not niche:
      st.warning("Paste your Gemini API key in the sidebar and enter a niche.")
    else:
      with st.spinner("Generating..."):
        st.markdown(
            ask_ai(
                api_key,
                f"Create concise {out} for Niche: {niche} | Capital: {cap} |"
                f" Channels: {ch}. Tight bullets & numbers only.",
            )
        )


def render_product_spy(api_key):
  t1, t2, t3 = st.tabs(
      ("🔍 Competitor Spy", "✨ Listing Optimizer", "🏭 Alibaba RFQ")
  )
  with t1:
    a, b = st.columns((2, 1))
    url_in = a.text_input("Product URL (Amazon, Shopify, Etsy, eBay, AliExpress)")
    daily_in = b.number_input("Est. Daily Units", 1, 1000, 12)
    notes_in = st.text_area(
        "Product Title, Price & Reviews (Paste here if site blocks auto-read)",
        height=85,
    )
    if st.button("⚡ Run Numbers Analysis", use_container_width=True):
      if not api_key:
        st.error("Paste your Gemini API key in the sidebar first.")
      else:
        clean_u, scraped = fetch_url(url_in)
        if not scraped and not notes_in.strip():
          st.error(
              "🚫 Site blocked auto-reading. Paste the product title & price in"
              " the box above so AI uses real data."
          )
        else:
          with st.spinner("Analyzing..."):
            p_txt = (
                'Analyze ONLY provided data (never guess). Return JSON:'
                ' {"name": "short name", "price": 29.99, "cogs": 4.5,'
                ' "score": 8, "flaws": ["f1","f2","f3"], "upgrades":'
                ' ["u1","u2","u3"], "verdict": "12-word max"} Data:'
                f" {clean_u} {scraped} {notes_in}"
            )
            raw_json = ask_ai(api_key, p_txt, as_json=True)
            clean_json = re.sub(
                r"^```(?:json)?|```$", "", raw_json.strip()
            ).strip()
            try:
              d = json.loads(clean_json)
            except json.JSONDecodeError:
              st.error("AI returned an unexpected format—click Run again.")
              st.stop()
            pr, co = float(d.get("price") or 25), float(d.get("cogs") or 4)
            net = pr - co - 1.5 - (pr * 0.3)
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Retail Price", f"${pr:,.2f}")
            m2.metric("Est. Monthly Rev", f"${pr * daily_in * 30:,.0f}")
            m3.metric(
                "Est. Net Margin",
                f"{(net / pr * 100) if pr else 0:.1f}%",
                f"${net:,.2f}/unit",
            )
            m4.metric("Opportunity Score", f"{d.get('score', 7)}/10")
            ca, cb = st.columns(2)
            ca.markdown(
                "**❌ Buyer Flaws**\n"
                + "\n".join(f"- {x}" for x in d.get("flaws", ()))
            )
            cb.markdown(
                "**✅ Product Upgrades**\n"
                + "\n".join(f"- {x}" for x in d.get("upgrades", ()))
            )
            st.info(f"**Verdict:** {d.get('verdict', '')}")

  with t2:
    lp = st.text_input("Product Name & Key Features")
    plat = st.selectbox(
        "Platform", ("Shopify / WooCommerce", "Amazon", "Etsy", "eBay")
    )
    if st.button("✨ Generate Listing & Photo Prompts", use_container_width=True):
      if not api_key or not lp:
        st.warning("Enter API key and product info.")
      else:
        with st.spinner("Writing..."):
          st.markdown(
              ask_ai(
                  api_key,
                  f"Write {plat} listing for {lp}: 1) SEO Title, 2) 5 short"
                  " bullets, 3) 60-word description, 4) 3 AI product photo"
                  " prompts.",
              )
          )

  with t3:
    x1, x2, x3 = st.columns(3)
    sp_n = x1.text_input("Product to Source")
    sp_c = x2.text_input("Custom Logo / Box")
    sp_m = x3.number_input("MOQ", 50, 10000, 200, 50)
    if st.button("⚡ Generate Alibaba RFQ", use_container_width=True):
      if not api_key or not sp_n:
        st.warning("Enter API key and product.")
      else:
        st.code(
            ask_ai(
                api_key,
                f"Write crisp 100-word Alibaba RFQ for {sp_m} units of {sp_n}"
                f" ({sp_c}). Ask EXW/DDP USA, sample shipping to Trinidad &"
                " Tobago, lead time. Bullets only.",
            )
        )


def render_operations():
  ops_finance.render_operations()


def render_finance():
  ops_finance.render_finance()


def render_docs_advisor(api_key):
  d1, d2 = st.columns(2)
  with d1:
    dt = st.selectbox(
        "Template",
        (
            "Purchase Order",
            "Customer Invoice",
            "Manufacturing Agreement",
            "Return Policy",
            "Creator Agreement",
        ),
    )
    dd = st.text_area("Terms & Parties", height=90)
    if st.button("Generate Document"):
      if not api_key:
        st.error("Paste API key in sidebar.")
      else:
        brand_name = st.session_state.get("profile", {}).get("name") or "[Brand]"
        st.code(
            ask_ai(
                api_key,
                f"Draft {dt} template for {brand_name}. Terms: {dd}",
            ),
            language="markdown",
        )
        st.caption(
            "⚖️ Template only—have a qualified legal professional review"
            " contracts before signing."
        )

  with d2:
    uq = st.text_area("Ask Business Advisor:", height=90)
    if st.button("Ask Advisor"):
      if not api_key or not uq:
        st.warning("Enter API key and question.")
      else:
        bp = st.session_state.get("profile", {})
        st.markdown(
            ask_ai(
                api_key,
                f"Executive e-com advisor. Brand={bp.get('name', '')},"
                f" Niche={bp.get('niche', '')},"
                f" Channels={bp.get('channels', '')}. Answer with numbers:"
                f" {uq}",
            )
        )
