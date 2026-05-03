import streamlit as st
import pandas as pd
import time
from BackEnd import (
    authenticate_user, get_inventory_dataframe, record_sale, 
    add_new_user, add_new_supplier, get_purchase_orders_dataframe, 
    get_suppliers_with_rating, run_expiry_audit
)
import PIL 
from PIL import Image

# 1. Page Configuration
st.set_page_config(page_title="Inventory Management System", page_icon="📦", layout="wide")

# --- THE PREMIUM THEME CSS ---
def set_premium_theme():
    """Injects custom CSS for the twilight gradient and glass UI."""
    st.markdown("""
        <style>
        /* Main background gradient */
        .stApp {
            background: linear-gradient(135deg, #0f2027, #203a43, #2c5364);
            color: #ffffff;
        }
        
        /* Make the sidebar a sleek, semi-transparent dark glass */
        [data-testid="stSidebar"] {
            background-color: rgba(15, 32, 39, 0.8) !important;
        }
        
        /* Make the metric cards (KPIs) stand out like glass panels */
        [data-testid="stMetric"] {
            background-color: rgba(255, 255, 255, 0.1);
            border-radius: 10px;
            padding: 15px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
        }
        
        /* Form backgrounds (Login and Data Entry) */
        div[data-testid="stForm"] {
            background-color: rgba(23, 43, 54, 0.9);
            padding: 40px; 
            border-radius: 15px;
            border: 1px solid rgba(255,255,255,0.1);
            box-shadow: 0px 10px 30px rgba(0, 0, 0, 0.5); 
        }

        /* Fix text colors for forms */
        .stTextInput label p, .stNumberInput label p, .stSelectbox label p {
            color: #00d2ff !important;
            font-weight: 600;
        }
        </style>
    """, unsafe_allow_html=True)

# 2. Session State for Login Tracking
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False
    st.session_state['role'] = None

# 3. Login Screen
def login_page():
    set_premium_theme() # Apply the dark theme to login as well!
    
    spacer, col1, col2, right_spacer = st.columns([0.1, 1.2, 1, 0.2], gap="large")

    with col1:
        st.markdown("<div style='padding-top: 100px; padding-left: 15%;'>", unsafe_allow_html=True)
        try:
            logo = Image.open("logo.png")
            resized_logo = logo.resize((150, 150))
            st.image(resized_logo)
        except:
            pass
            
        st.markdown("<h1 style='color: #ffffff; font-size: 3.5rem; margin-bottom: 0px;'>TechFlow</h1>", unsafe_allow_html=True)
        st.markdown("<h3 style='color: #00d2ff; margin-top: 0px;'>Inventory Management System</h3>", unsafe_allow_html=True)
        st.markdown("<p style='color: #e0e0e0; font-size: 1.1rem; line-height: 1.6;'>Streamline your retail operations with real-time tracking, automated reordering, and powerful analytics.</p>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.write("") 
        with st.form("login_form"):
            st.markdown("<h2 style='text-align: center; color: #ffffff; margin-bottom: 30px;'>Sign In</h2>", unsafe_allow_html=True)
            
            username = st.text_input("Username", placeholder="e.g., admin_user")
            st.write("") 
            password = st.text_input("Password", type="password", placeholder="••••••••")
            
            remember_me = st.checkbox("Remember me for 30 days")
            
            st.write("") 
            submit = st.form_submit_button("Secure Login", use_container_width=True)

            if submit:
                if not username or not password:
                    st.warning("⚠️ Please fill in both fields.")
                else:
                    with st.spinner("Authenticating..."):
                        time.sleep(0.8)
                        role = authenticate_user(username, password)
                        
                    if role:
                        st.toast(f"Login Successful! Welcome, {role}!", icon="🎉")
                        st.session_state['username'] = username
                        st.success("Redirecting to dashboard...")
                        time.sleep(1.2)
                        
                        st.session_state['logged_in'] = True
                        st.session_state['role'] = role
                        st.rerun()
                    else:
                        st.toast("Access Denied", icon="🚨")
                        st.error("Invalid Username or Password.")

        st.markdown("<p style='text-align: center; font-size: 12px; color: #7f8c8d; margin-top: 15px;'>Test Accounts: admin_user (admin123) | sales_rep (sales123)</p>", unsafe_allow_html=True)

# 4. Main Application
def main_app():
    set_premium_theme() # Keep the gradient going!

    # 1. SETUP & SESSION DATA
    role = st.session_state.get('role', 'User')
    username = st.session_state.get('username', 'Employee') 

    # 2. THE TOP PORTION (Welcome Header)
    st.markdown(f"""
        <div style='text-align: center; padding: 10px; margin-bottom: 20px;'>
            <h1 style='color: #ffffff; margin-bottom: 0px;'>Welcome, {username}!</h1>
            <p style='color: #00d2ff; font-size: 1.1rem; font-weight: 500;'>{role} Control Panel</p>
            <hr style='border: 0.5px solid rgba(255,255,255,0.2); margin-top: 10px;'>
        </div>
    """, unsafe_allow_html=True)

    # 3. DYNAMIC SIDEBAR NAVIGATION
    st.sidebar.title("Navigation Menu")
    st.sidebar.write(f"Active Account: **{username}**")
    st.sidebar.markdown("---")
    
    if role in ['Admin', 'Administrator']:
        menu_options = ["📊 Live Dashboard", "🛒 Record Sale", "📦 Procurement", "👤 User Management"]
    elif role == 'Inventory Manager':
        menu_options = ["📊 Live Dashboard", "🛒 Record Sale", "📦 Procurement"]
    else:
        menu_options = ["🛒 Sales Terminal"]

    selection = st.sidebar.radio("Go to:", menu_options)
    
    st.sidebar.markdown("---")
    
    if st.sidebar.button("Logout", use_container_width=True):
        with st.sidebar.spinner("Logging out..."):
            time.sleep(0.5)
        st.toast("Successfully logged out. See you next time!", icon="👋")
        time.sleep(1.2)
        st.session_state['logged_in'] = False
        st.session_state['role'] = None
        st.rerun()

    # ==========================================
    # PAGE ROUTING 
    # ==========================================

    # --- PAGE 1: LIVE DASHBOARD ---
    if selection == "📊 Live Dashboard":
        st.subheader("📊 Live Inventory Dashboard")
        st.write("Real-time view of all branch stock levels and key metrics.")
        
        df = get_inventory_dataframe()
        
        if not df.empty:
            df['Total Value'] = df['Stock Level'] * df['Price']
            total_inventory_value = df['Total Value'].sum()
            total_items = df['Stock Level'].sum()
            
            low_stock_df = df[df['Stock Level'] <= df['Reorder Threshold']]
            low_stock_count = len(low_stock_df)
            
            col1, col2, col3 = st.columns(3)
            col1.metric("Total Items in Stock", f"{total_items:,}")
            col2.metric("Total Inventory Value", f"₹{total_inventory_value:,.2f}")
            
            if low_stock_count > 0:
                col3.metric("Urgent Restocks", low_stock_count, delta="- Action Needed", delta_color="inverse")
                st.markdown("---")
                st.error(f"⚠️ Action Required: {low_stock_count} product(s) are at or below their reorder threshold!")
                low_stock_names = ", ".join(low_stock_df['Product'].tolist())
                st.warning(f"**Please reorder:** {low_stock_names}")
            else:
                col3.metric("Urgent Restocks", "0", delta="All Stock Good", delta_color="normal")
            
            st.markdown("---")
            
            st.subheader("Inventory Distribution Insights")
            chart_col1, chart_col2 = st.columns(2)
            
            with chart_col1:
                st.write("**Stock Levels per Product**")
                st.bar_chart(df.set_index('Product')['Stock Level'])
                
            with chart_col2:
                st.write("**Total Inventory Volume by Branch**")
                branch_totals = df.groupby('Branch')['Stock Level'].sum()
                st.bar_chart(branch_totals)
                
            st.markdown("---")
            st.subheader("Raw Data Table")
            display_df = df.drop(columns=['Total Value'])
            st.dataframe(display_df, use_container_width=True, hide_index=True)
        else:
            st.warning("No inventory data found in the database.")

    # --- PAGE 2: RECORD SALE (or Sales Terminal) ---
    elif selection in ["🛒 Record Sale", "🛒 Sales Terminal"]:
        st.subheader(selection)
        st.caption("Sales recorded here are processed using an ACID-compliant MySQL Stored Procedure.")
        with st.form("sale_form"):
            col1, col2 = st.columns(2)
            with col1:
                branch_id = st.number_input("Branch ID", min_value=1, step=1)
                product_id = st.number_input("Product ID", min_value=1, step=1)
            with col2:
                quantity = st.number_input("Quantity Sold", min_value=1, step=1)
                unit_price = st.number_input("Unit Price (₹)", min_value=1.0, step=0.5)
            
            if st.form_submit_button("Submit Transaction", use_container_width=True):
                if record_sale(branch_id, product_id, quantity, unit_price):
                    st.success("Sale processed atomically! Inventory successfully updated.")
                else:
                    st.error("Transaction failed. Check database constraints.")

    # --- PAGE 3: PROCUREMENT (NEW PL/SQL FEATURES) ---
    elif selection == "📦 Procurement":
        st.subheader("📦 Supplier & Procurement Management")
        st.write("Manage vendor relations, automated purchase orders, and expiry audits.")
        
        # Section A: PL/SQL Functions & Triggers
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("### 🏢 Current Suppliers")
            st.caption("Ratings generated by PL/SQL Function.")
            df_suppliers = get_suppliers_with_rating()
            if not df_suppliers.empty:
                st.dataframe(df_suppliers, use_container_width=True, hide_index=True)
            else:
                st.info("No suppliers found.")
                
        with col2:
            st.markdown("### 📝 Active Purchase Orders")
            st.caption("Auto-generated by MySQL Trigger on low stock.")
            df_pos = get_purchase_orders_dataframe()
            if not df_pos.empty:
                st.dataframe(df_pos, use_container_width=True, hide_index=True)
            else:
                st.success("All stock levels are healthy. No pending orders.")
            
        st.markdown("---")
        
        # Section B: PL/SQL Cursors
        st.markdown("### ⚠️ Perishable Goods Audit")
        st.caption("Executes a database Cursor to scan for items expiring within 30 days.")
        if st.button("Run Expiry Audit", use_container_width=True):
            with st.spinner("Scanning inventory..."):
                time.sleep(1)
                alerts_df = run_expiry_audit()
                if not alerts_df.empty:
                    st.error("Action Required: Expiring stock detected!")
                    st.dataframe(alerts_df, use_container_width=True, hide_index=True)
                else:
                    st.success("Audit Complete: No items expiring soon.")
                    
        st.markdown("---")
        
        # Section C: Admin Controls
        if role in ['Admin', 'Administrator']:
            st.markdown("### 🛠️ Admin Actions")
            with st.expander("➕ Add New Supplier"):
                with st.form("add_supplier_form"):
                    supp_name = st.text_input("Supplier Name")
                    supp_contact = st.text_input("Contact Email / Phone")
                    if st.form_submit_button("Register Supplier", use_container_width=True):
                        if supp_name:
                            success, msg = add_new_supplier(supp_name, supp_contact)
                            if success:
                                st.success(msg)
                                time.sleep(1)
                                st.rerun()
                            else:
                                st.error(msg)
                        else:
                            st.warning("Supplier Name is required.")
        else:
            st.warning("🔒 **Read-Only Mode:** Your account level restricts you from adding new suppliers.")

    # --- PAGE 4: USER MANAGEMENT ---
    elif selection == "👤 User Management":
        st.subheader("System Access Control")
        st.info("Register new employees and assign system permissions.")
        
        with st.form("add_user_form", clear_on_submit=True):
            new_user = st.text_input("New Username")
            new_pass = st.text_input("New Password", type="password")
            new_role = st.selectbox("Assign Role", ["Admin", "Inventory Manager", "Sales"])
            
            if st.form_submit_button("Create Account", use_container_width=True):
                if new_user and new_pass:
                    success, message = add_new_user(new_user, new_pass, new_role)
                    if success == True: 
                        st.toast(message, icon="✅")
                        st.success(f"Account for {new_user} is now active!")
                    else:
                        st.error(f"Failed: {message}")
                else:
                    st.warning("Please fill in all account details.")

# 5. Application Routing
if not st.session_state['logged_in']:
    login_page()
else:
    main_app()