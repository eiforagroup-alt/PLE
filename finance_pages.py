import auth_db
import ops_finance
import pandas as pd
import streamlit as st
import ui_theme


def render_profit_page(guided: bool = True):
  ops_finance.init_ops_finance_state()
  ui_theme.page_header(
      "💰 Money & Profit Centre",
      "Real-time Profit & Loss metrics plus a unit pricing & margin simulator.",
      guided,
  )

  active = list(
      o for o in st.session_state.orders if o.get("status") != "Returned"
  )
  rev = sum(float(o.get("revenue", 0.0)) for o in active)
  cogs = sum(float(o.get("cogs", 0.0)) for o in active)
  opex = sum(float(e.get("amount", 0.0)) for e in st.session_state.expenses)
  net = rev - cogs - opex
  margin = (net / rev * 100) if rev > 0 else 0.0

  m1, m2, m3, m4 = st.columns(4)
  m1.metric("Gross Revenue", f"${rev:,.2f}")
  m2.metric("Product COGS", f"${cogs:,.2f}")
  m3.metric("Operating Expenses", f"${opex:,.2f}")
  m4.metric("Net Profit", f"${net:,.2f}", f"{margin:.1f}% margin")

  st.write("")
  with st.container(border=True):
    st.markdown("#### 🧮 Unit Margin & Pricing Simulator")
    c1, c2 = st.columns(2)
    sell_p = c1.number_input("Target Retail Price ($)", 1.0, 9999.0, 29.99)
    unit_c = c1.number_input("Landed Unit Cost ($)", 0.1, 9999.0, 6.50)
    fee_p = c1.slider("Platform & Payment Fees (%)", 0.0, 40.0, 15.0)
    ad_p = c1.slider("Target Ad Spend (%)", 0.0, 40.0, 10.0)

    net_u = sell_p - unit_c - (sell_p * fee_p / 100) - (sell_p * ad_p / 100)
    net_m = (net_u / sell_p * 100) if sell_p > 0 else 0.0
    c2.metric("Net Profit / Unit", f"${net_u:,.2f}", f"{net_m:.1f}% Net Margin")
    c2.bar_chart(
        pd.DataFrame(
            {
                "USD": (
                    max(net_u, 0),
                    unit_c,
                    sell_p * fee_p / 100,
                    sell_p * ad_p / 100,
                )
            },
            index=("Net Profit", "Unit Cost", "Platform Fees", "Ad Spend"),
        ),
        height=200,
    )


def render_expenses_page(guided: bool = True):
  ops_finance.init_ops_finance_state()
  ui_theme.page_header(
      "🧾 Expense Ledger",
      "Track marketing, shipping, software, and sample costs with 1-click CSV"
      " export.",
      guided,
  )

  l_exp, r_exp = st.columns((1, 2.2))
  with l_exp:
    with st.container(border=True):
      st.markdown("**➕ Log Expense**")
      with st.form("add_expense_form", clear_on_submit=True):
        desc = st.text_input("Description", placeholder="e.g., Meta Ads / Freight")
        cat = st.selectbox(
            "Category",
            (
                "Advertising & Marketing",
                "Shipping & Logistics",
                "Software & Subscriptions",
                "Samples & Packaging",
                "Other",
            ),
        )
        amt = st.number_input("Amount ($)", min_value=0.01, value=50.00, step=5.00)
        if st.form_submit_button("Save Expense", use_container_width=True):
          if not desc.strip():
            st.warning("Please enter an expense description.")
          else:
            st.session_state.expenses.append({
                "description": desc.strip(),
                "category": cat,
                "amount": float(amt),
            })
            auth_db.save_user_workspace()
            st.rerun()

  with r_exp:
    with st.container(border=True):
      if len(st.session_state.expenses) > 0:
        exp_df = pd.DataFrame(st.session_state.expenses)
        st.dataframe(exp_df, use_container_width=True, hide_index=True)
        st.download_button(
            "⬇️ Export CSV",
            data=exp_df.to_csv(index=False).encode("utf-8"),
            file_name="commerceos_expenses.csv",
            mime="text/csv",
        )
      else:
        st.info("No expenses logged yet. Record your first expense on the left.")
