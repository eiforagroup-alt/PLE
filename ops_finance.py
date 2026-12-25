import pandas as pd
import streamlit as st


def init_ops_finance_state():
  """Initializes session state tables for Products, Orders, and Expenses."""
  if "products" not in st.session_state:
    st.session_state.products = []
  if "orders" not in st.session_state:
    st.session_state.orders = []
  if "expenses" not in st.session_state:
    st.session_state.expenses = []
  if "editing_sku" not in st.session_state:
    st.session_state.editing_sku = None


def render_operations():
  """E-Commerce Operations Centre: Product Catalog, Inventory & Orders."""
  init_ops_finance_state()
  st.subheader("📦 E-Commerce Operations Centre")
  tab_cat, tab_ord = st.tabs(
      ("📋 Product & Parts Catalog", "🚚 Order & Inventory Tracker")
  )

  # --- TAB 1: PRODUCT CATALOG WITH THREE-DOT MENU ---
  with tab_cat:
    with st.expander(
        "➕ Add New Product / SKU",
        expanded=(len(st.session_state.products) == 0),
    ):
      with st.form("add_product_form", clear_on_submit=True):
        c1, c2, c3 = st.columns(3)
        sku = c1.text_input("SKU / Part ID", placeholder="e.g., PL-001")
        name = c2.text_input(
            "Product Name", placeholder="e.g., Bamboo Travel Bowl"
        )
        channel = c3.selectbox(
            "Primary Channel",
            ("Shopify", "Amazon", "Etsy", "eBay", "WooCommerce", "Social"),
        )
        c4, c5, c6 = st.columns(3)
        price = c4.number_input(
            "Retail Price ($)", min_value=0.0, value=29.99, step=0.50
        )
        cost = c5.number_input(
            "Landed Unit Cost ($)", min_value=0.0, value=6.50, step=0.25
        )
        stock = c6.number_input("Stock On Hand", min_value=0, value=100, step=1)

        if st.form_submit_button(
            "Save Product to Catalog", use_container_width=True
        ):
          if not sku.strip() or not name.strip():
            st.warning("Please enter both a SKU and Product Name.")
          elif any(p["sku"] == sku.strip() for p in st.session_state.products):
            st.error("That SKU already exists.")
          else:
            margin = ((price - cost) / price * 100) if price > 0 else 0.0
            st.session_state.products.append({
                "sku": sku.strip(),
                "name": name.strip(),
                "channel": channel,
                "price": float(price),
                "cost": float(cost),
                "margin": round(margin, 1),
                "stock": int(stock),
            })
            st.success(f"Added {name.strip()} ({sku.strip()}).")
            st.rerun()

    if not st.session_state.products:
      st.info("No products in your catalog yet. Add your first SKU above.")
    else:
      h1, h2, h3, h4, h5, h6, h7 = st.columns(
          (1.2, 2.2, 1.2, 1.1, 1.1, 1.1, 0.7)
      )
      h1.markdown("**SKU**")
      h2.markdown("**Product**")
      h3.markdown("**Channel**")
      h4.markdown("**Price**")
      h5.markdown("**Cost**")
      h6.markdown("**Margin**")
      h7.markdown("**Actions**")
      st.divider()

      for idx, item in enumerate(st.session_state.products):
        r1, r2, r3, r4, r5, r6, r7 = st.columns(
            (1.2, 2.2, 1.2, 1.1, 1.1, 1.1, 0.7)
        )
        r1.write(item["sku"])
        stock_badge = " ⚠️" if item["stock"] <= 15 else ""
        r2.write(f"{item['name']} ({item['stock']} in stock{stock_badge})")
        r3.write(item["channel"])
        r4.write(f"${item['price']:,.2f}")
        r5.write(f"${item['cost']:,.2f}")
        r6.write(f"{item['margin']:.1f}%")

        # Three-dot action menu
        with r7.popover("⋮"):
          if st.button(
              "✏️ Edit", key=f"edit_btn_{item['sku']}", use_container_width=True
          ):
            st.session_state.editing_sku = item["sku"]
            st.rerun()
          if st.button(
              "🗑️ Delete",
              key=f"del_btn_{item['sku']}",
              use_container_width=True,
          ):
            st.session_state.products.pop(idx)
            if st.session_state.editing_sku == item["sku"]:
              st.session_state.editing_sku = None
            st.rerun()

        # Pre-filled inline editor when Edit is clicked
        if st.session_state.editing_sku == item["sku"]:
          with st.container(border=True):
            st.caption(f"Editing **{item['sku']} — {item['name']}**")
            ec1, ec2, ec3 = st.columns(3)
            new_name = ec1.text_input(
                "Name", value=item["name"], key=f"ename_{idx}"
            )
            new_price = ec2.number_input(
                "Price ($)",
                min_value=0.0,
                value=float(item["price"]),
                step=0.50,
                key=f"eprice_{idx}",
            )
            new_cost = ec3.number_input(
                "Cost ($)",
                min_value=0.0,
                value=float(item["cost"]),
                step=0.25,
                key=f"ecost_{idx}",
            )
            ec4, ec5, ec6 = st.columns(3)
            new_stock = ec4.number_input(
                "Stock",
                min_value=0,
                value=int(item["stock"]),
                step=1,
                key=f"estock_{idx}",
            )
            preview_margin = (
                ((new_price - new_cost) / new_price * 100)
                if new_price > 0
                else 0.0
            )
            ec5.metric("Updated Margin", f"{preview_margin:.1f}%")

            b1, b2 = ec6.columns(2)
            if b1.button(
                "Save",
                key=f"save_edit_{idx}",
                type="primary",
                use_container_width=True,
            ):
              st.session_state.products[idx]["name"] = (
                  new_name.strip() or item["name"]
              )
              st.session_state.products[idx]["price"] = float(new_price)
              st.session_state.products[idx]["cost"] = float(new_cost)
              st.session_state.products[idx]["stock"] = int(new_stock)
              st.session_state.products[idx]["margin"] = round(
                  preview_margin, 1
              )
              st.session_state.editing_sku = None
              st.rerun()
            if b2.button(
                "Cancel", key=f"cancel_edit_{idx}", use_container_width=True
            ):
              st.session_state.editing_sku = None
              st.rerun()

  # --- TAB 2: ORDER & INVENTORY TRACKER ---
  with tab_ord:
    if not st.session_state.products:
      st.info("Add a product in the Catalog tab before recording customer orders.")
    else:
      with st.form("record_order_form", clear_on_submit=True):
        oc1, oc2, oc3, oc4 = st.columns(4)
        sku_options = [
            f"{p['sku']} - {p['name']}" for p in st.session_state.products
        ]
        selected_prod = oc1.selectbox("Product", sku_options)
        qty = oc2.number_input("Units Sold", min_value=1, value=1, step=1)
        status = oc3.selectbox(
            "Order Status", ("Completed", "Pending", "Shipped", "Returned")
        )
        customer = oc4.text_input(
            "Customer / Order Ref", placeholder="e.g., #1042"
        )

        if st.form_submit_button("Record Order", use_container_width=True):
          chosen_sku = selected_prod.split(" - ")[0]
          for p in st.session_state.products:
            if p["sku"] == chosen_sku:
              order_rev = round(p["price"] * qty, 2)
              order_cogs = round(p["cost"] * qty, 2)
              if status != "Returned":
                p["stock"] = max(0, p["stock"] - int(qty))
              st.session_state.orders.append({
                  "ref": (
                      customer.strip()
                      or f"ORD-{len(st.session_state.orders) + 1001}"
                  ),
                  "sku": chosen_sku,
                  "product": p["name"],
                  "channel": p["channel"],
                  "qty": int(qty),
                  "revenue": order_rev,
                  "cogs": order_cogs,
                  "status": status,
              })
              st.success(f"Recorded {qty}x {p['name']} (${order_rev:,.2f}).")
              st.rerun()

      if st.session_state.orders:
        st.dataframe(
            pd.DataFrame(st.session_state.orders),
            use_container_width=True,
            hide_index=True,
        )


def render_finance():
  """Finance & Accounting Centre: P&L, Expense Ledger & Margin Calculator."""
  init_ops_finance_state()
  st.subheader("💰 Finance & Accounting Centre")

  active_orders = [
      o for o in st.session_state.orders if o["status"] != "Returned"
  ]
  total_rev = sum(o["revenue"] for o in active_orders)
  total_cogs = sum(o["cogs"] for o in active_orders)
  total_opex = sum(e["amount"] for e in st.session_state.expenses)
  net_profit = total_rev - total_cogs - total_opex
  net_margin = (net_profit / total_rev * 100) if total_rev > 0 else 0.0

  m1, m2, m3, m4 = st.columns(4)
  m1.metric("Gross Revenue", f"${total_rev:,.2f}")
  m2.metric("Product COGS", f"${total_cogs:,.2f}")
  m3.metric("Operating Expenses", f"${total_opex:,.2f}")
  m4.metric("Net Profit", f"${net_profit:,.2f}", f"{net_margin:.1f}% margin")

  st.divider()
  t_exp, t_calc = st.tabs(
      ("🧾 Expense Tracker & Ledger", "🧮 Unit Margin & Pricing Calculator")
  )

  with t_exp:
    with st.form("add_expense_form", clear_on_submit=True):
      ec1, ec2, ec3 = st.columns((2, 1, 1))
      desc = ec1.text_input(
          "Expense Description", placeholder="e.g., Meta Ads Campaign / Freight"
      )
      cat = ec2.selectbox(
          "Category",
          (
              "Advertising & Marketing",
              "Shipping & Logistics",
              "Software & Subscriptions",
              "Samples & Packaging",
              "Other",
          ),
      )
      amt = ec3.number_input("Amount ($)", min_value=0.01, value=50.00, step=5.00)


