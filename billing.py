from datetime import date
import streamlit as st

PLANS = {
    "Starter (Free)": {"price": "$0/mo", "max_skus": 5, "daily_ai": 10},
    "Growth Pro": {"price": "$29/mo", "max_skus": 500, "daily_ai": 200},
    "Scale Agency": {"price": "$79/mo", "max_skus": 9999, "daily_ai": 1000},
}

def init_billing_state():
  if "user_plan" not in st.session_state:
    st.session_state.user_plan = "Starter (Free)"
  if "ai_usage" not in st.session_state:
    st.session_state.ai_usage = {"date": str(date.today()), "count": 0}
  if st.session_state.ai_usage.get("date") != str(date.today()):
    st.session_state.ai_usage = {"date": str(date.today()), "count": 0}

def check_and_increment_ai() -> bool:
  init_billing_state()
  plan_cfg = PLANS.get(st.session_state.user_plan, PLANS["Starter (Free)"])
  used = st.session_state.ai_usage["count"]
  if used >= plan_cfg["daily_ai"]:
    st.error(
        f"🚫 Daily AI limit reached ({used}/{plan_cfg['daily_ai']} runs on"
        f" **{st.session_state.user_plan}**). Upgrade your plan in **Help &"
        " Resources -> Billing & Plans** for higher limits."
    )
    return False
  st.session_state.ai_usage["count"] += 1
  return True

def render_billing_panel():
  init_billing_state()
  cur = st.session_state.user_plan
  cfg = PLANS[cur]
  used_ai = st.session_state.ai_usage["count"]
  used_skus = len(st.session_state.get("products", []))

  st.markdown("#### 💳 Subscription Plan & Usage Limits")
  u1, u2, u3 = st.columns(3)
  u1.metric("Current Plan", cur, cfg["price"])
  u2.metric("Catalog SKUs Used", f"{used_skus} / {cfg['max_skus']}")
  u3.metric("Daily AI Runs Used", f"{used_ai} / {cfg['daily_ai']}")

  st.write("")
  c1, c2, c3 = st.columns(3)
  for col, (p_name, p_info) in zip((c1, c2, c3), PLANS.items()):
    with col:
      with st.container(border=True):
        st.markdown(f"**{p_name}**")
        st.markdown(f"### {p_info['price']}")
        st.caption(f"• Up to **{p_info['max_skus']}** active SKUs")
        st.caption(f"• **{p_info['daily_ai']}** AI generations / day")
        st.caption("• Cloud sync & CSV ledger exports")
        if cur == p_name:
          st.button("✓ Active Plan", key=f"plan_{p_name}", disabled=True, use_container_width=True)
        else:
          if st.button(f"Select {p_name}", key=f"plan_{p_name}", use_container_width=True):
            st.session_state.user_plan = p_name
            st.info(
                "ℹ️ Demo Tier Switched. Connect a **Stripe Payment Link** in"
                " `st.secrets['STRIPE_PRO_URL']` before charging live customers."
            )
            st.rerun()
