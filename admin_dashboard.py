import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# Set Page Config
st.set_page_config(
    page_title="Craftify - Premium Admin Dashboard",
    page_icon="🎨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling (Warm Amber & Blush Rose Theme)
st.markdown("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,700;1,400&family=Inter:wght@400;500;600;700&display=swap');
        
        /* Font styles */
        h1, h2, h3, .title-text {
            font-family: 'Playfair Display', serif !important;
            color: #1C1917 !important;
            font-weight: 700 !important;
        }
        
        body, p, span, div, label {
            font-family: 'Inter', sans-serif !important;
        }
        
        /* Main background */
        .stApp {
            background-color: #FBFBFA;
            background-image: 
                radial-gradient(rgba(180, 83, 9, 0.015) 1px, transparent 0),
                radial-gradient(rgba(180, 83, 9, 0.01) 1px, transparent 0);
            background-size: 30px 30px;
            background-position: 0 0, 15px 15px;
        }
        
        /* Metric card container */
        div[data-testid="metric-container"] {
            background: rgba(255, 255, 255, 0.85);
            backdrop-filter: blur(8px);
            -webkit-backdrop-filter: blur(8px);
            border: 1px solid rgba(180, 83, 9, 0.15);
            padding: 1.25rem;
            border-radius: 12px;
            box-shadow: 0 4px 12px rgba(120, 113, 108, 0.03);
            text-align: center;
            transition: all 0.3s ease;
        }
        
        div[data-testid="metric-container"]:hover {
            transform: translateY(-3px);
            border-color: rgba(180, 83, 9, 0.4);
            box-shadow: 0 8px 20px rgba(180, 83, 9, 0.08);
        }
        
        div[data-testid="stMetricValue"] {
            color: #B45309 !important;
            font-size: 2rem !important;
            font-weight: 700 !important;
        }
        
        /* Button styles */
        div.stButton > button {
            background-color: #B45309 !important;
            color: #FFFFFF !important;
            border-radius: 8px !important;
            border: 1px solid transparent !important;
            padding: 0.5rem 1.5rem !important;
            font-weight: 600 !important;
            transition: all 0.2s ease !important;
        }
        
        div.stButton > button:hover {
            background-color: #D97706 !important;
            box-shadow: 0 4px 12px rgba(180, 83, 9, 0.2) !important;
            transform: translateY(-1px) !important;
        }
        
        /* Sidebar styling */
        section[data-testid="stSidebar"] {
            background-color: #FAFAF9 !important;
            border-right: 1px solid #E7E5E4 !important;
        }
    </style>
""", unsafe_allow_html=True)

# Helper function to get SQLite connection
def get_db_connection():
    conn = sqlite3.connect('db.sqlite3')
    conn.row_factory = sqlite3.Row
    return conn

# Database helper functions
def load_categories():
    conn = get_db_connection()
    df = pd.read_sql_query("SELECT * FROM shop_category", conn)
    conn.close()
    return df

def load_products():
    conn = get_db_connection()
    df = pd.read_sql_query("""
        SELECT p.*, c.name as category_name 
        FROM shop_product p 
        JOIN shop_category c ON p.category_id = c.id
    """, conn)
    conn.close()
    return df

def load_orders():
    conn = get_db_connection()
    df = pd.read_sql_query("SELECT * FROM shop_order ORDER BY created_at DESC", conn)
    conn.close()
    if not df.empty:
        df['created_at'] = pd.to_datetime(df['created_at'])
    return df

def load_order_items(order_id):
    conn = get_db_connection()
    df = pd.read_sql_query(f"""
        SELECT oi.*, p.name as product_name
        FROM shop_orderitem oi
        JOIN shop_product p ON oi.product_id = p.id
        WHERE oi.order_id = {order_id}
    """, conn)
    conn.close()
    return df

# Main Title
st.markdown("<h1 style='text-align: center; margin-bottom: 2rem;'>🎨 Craftify Premium Admin</h1>", unsafe_allow_html=True)

# Sidebar Navigation
st.sidebar.markdown("<h2 style='text-align: center; margin-bottom: 1.5rem;'>Dashboard Menu</h2>", unsafe_allow_html=True)
menu = st.sidebar.radio(
    "Go To",
    ["📈 Sales & Analytics", "📦 Catalog Manager", "📋 Orders Ledger"]
)

st.sidebar.markdown("---")
st.sidebar.info("Connected to Django Database (`db.sqlite3`)")

# 1. SALES & ANALYTICS VIEW

if menu == "📈 Sales & Analytics":
    st.markdown("<h2>Sales Performance & Analytics</h2>", unsafe_allow_html=True)
    orders_df = load_orders()
    products_df = load_products()
    
    if orders_df.empty:
        st.warning("No orders placed yet. Run some transactions in the storefront to view analytics!")
        
        # Display baseline store stats
        st.markdown("### Catalog Baseline Metrics")
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Total Seeded Products", len(products_df))
        with col2:
            st.metric("Total Categories", len(load_categories()))
    else:
        # Metrics Calculations
        total_revenue = orders_df['total_price'].sum()
        total_orders = len(orders_df)
        avg_order_value = total_revenue / total_orders if total_orders > 0 else 0.0
        
        # Show top level KPI metrics
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Revenue", f"₹{total_revenue:,.0f}")
        with col2:
            st.metric("Total Orders", f"{total_orders}")
        with col3:
            st.metric("Avg Order Value (AOV)", f"₹{avg_order_value:,.2f}")
            
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Visual Charts
        col_chart1, col_chart2 = st.columns(2)
        
        with col_chart1:
            st.markdown("### Payment Methods Breakdown")
            payment_counts = orders_df['payment_method'].value_counts().reset_index()
            payment_counts.columns = ['Payment Method', 'Count']
            
            fig_pie = px.pie(
                payment_counts, 
                values='Count', 
                names='Payment Method',
                color_discrete_sequence=['#B45309', '#059669', '#3B82F6', '#D97706'],
                hole=0.4
            )
            fig_pie.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                margin=dict(t=10, b=10, l=10, r=10)
            )
            st.plotly_chart(fig_pie, use_container_width=True)
            
        with col_chart2:
            st.markdown("### Orders Over Time")
            # Group orders by day
            orders_df['date'] = orders_df['created_at'].dt.date
            sales_by_date = orders_df.groupby('date').size().reset_index(name='Orders')
            
            fig_line = px.line(
                sales_by_date,
                x='date',
                y='Orders',
                markers=True,
                color_discrete_sequence=['#B45309']
            )
            fig_line.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                xaxis_title="Date",
                yaxis_title="Number of Orders",
                margin=dict(t=10, b=10, l=10, r=10)
            )
            st.plotly_chart(fig_line, use_container_width=True)
            
        # Top Selling Products section
        st.markdown("### Top Seeded Catalog Overview")
        st.dataframe(
            products_df[['name', 'category_name', 'price', 'description']],
            use_container_width=True
        )

# 2. CATALOG MANAGER (CRUD)

elif menu == "📦 Catalog Manager":
    st.markdown("<h2>Product Catalog Manager</h2>", unsafe_allow_html=True)
    
    products_df = load_products()
    categories_df = load_categories()
    
    # Category mapping helper
    cat_mapping = dict(zip(categories_df['name'], categories_df['id']))
    
    tab1, tab2, tab3 = st.tabs(["🔍 View Catalog", "➕ Add New Product", "⚙️ Edit / Delete Product"])
    
    # TAB 1: View Catalog Table
    with tab1:
        st.markdown("### Active Products List")
        
        # Filter products by Category
        category_filter = st.selectbox("Filter by Category", ["All"] + list(categories_df['name']))
        
        filtered_df = products_df
        if category_filter != "All":
            filtered_df = products_df[products_df['category_name'] == category_filter]
            
        st.dataframe(
            filtered_df[['id', 'name', 'category_name', 'price', 'image_url', 'description']],
            use_container_width=True
        )
        
    # TAB 2: Add Product
    with tab2:
        st.markdown("### Add a Premium Product")
        with st.form("add_product_form", clear_on_submit=True):
            p_name = st.text_input("Product Name", placeholder="e.g. Amber Geode Resin Clock")
            p_category = st.selectbox("Category", categories_df['name'])
            p_price = st.number_input("Price (INR)", min_value=0.0, step=50.0, value=999.0)
            p_image_url = st.text_input("Image Asset Path", value="/static/images/")
            p_description = st.text_area("Product Description")
            
            submit_btn = st.form_submit_button("Seed Product to Store")
            
            if submit_btn:
                if not p_name or not p_description:
                    st.error("Please fill in the Name and Description fields.")
                else:
                    from django.utils.text import slugify
                    slug = slugify(p_name)
                    
                    conn = get_db_connection()
                    cursor = conn.cursor()
                    try:
                        cursor.execute("""
                            INSERT INTO shop_product (category_id, name, slug, description, price, image_url)
                            VALUES (?, ?, ?, ?, ?, ?)
                        """, (cat_mapping[p_category], p_name, slug, p_description, p_price, p_image_url))
                        conn.commit()
                        st.success(f"Product '{p_name}' successfully added and seeded to storefront!")
                        st.balloons()
                    except sqlite3.IntegrityError:
                        st.error("A product with a similar name already exists (slug conflict).")
                    finally:
                        conn.close()
                        
    # TAB 3: Edit / Delete Product
    with tab3:
        st.markdown("### Edit or Delete Existing Product")
        product_to_edit = st.selectbox("Select Product to Modify", products_df['name'])
        
        if product_to_edit:
            selected_row = products_df[products_df['name'] == product_to_edit].iloc[0]
            
            # Sub-forms
            action = st.radio("Choose Action", ["Update Details", "Delete Product"], horizontal=True)
            
            if action == "Update Details":
                with st.form("edit_product_form"):
                    edit_name = st.text_input("Product Name", value=selected_row['name'])
                    edit_category = st.selectbox("Category", categories_df['name'], index=list(categories_df['name']).index(selected_row['category_name']))
                    edit_price = st.number_input("Price (INR)", min_value=0.0, step=50.0, value=float(selected_row['price']))
                    edit_image_url = st.text_input("Image Asset Path", value=selected_row['image_url'])
                    edit_description = st.text_area("Product Description", value=selected_row['description'])
                    
                    save_btn = st.form_submit_button("Apply Changes")
                    
                    if save_btn:
                        from django.utils.text import slugify
                        slug = slugify(edit_name)
                        
                        conn = get_db_connection()
                        cursor = conn.cursor()
                        cursor.execute("""
                            UPDATE shop_product 
                            SET name = ?, slug = ?, category_id = ?, price = ?, image_url = ?, description = ?
                            WHERE id = ?
                        """, (edit_name, slug, cat_mapping[edit_category], edit_price, edit_image_url, edit_description, int(selected_row['id'])))
                        conn.commit()
                        conn.close()
                        st.success(f"Product '{edit_name}' successfully updated!")
            
            elif action == "Delete Product":
                st.warning(f"Are you sure you want to permanently delete '{selected_row['name']}'?")
                confirm_del = st.button("Confirm Deletion", type="primary")
                
                if confirm_del:
                    conn = get_db_connection()
                    cursor = conn.cursor()
                    cursor.execute("DELETE FROM shop_product WHERE id = ?", (int(selected_row['id']),))
                    conn.commit()
                    conn.close()
                    st.error(f"Product '{selected_row['name']}' has been removed from the catalog.")
                    st.rerun()

# 3. ORDERS LEDGER

elif menu == "📋 Orders Ledger":
    st.markdown("<h2>Customer Orders Ledger</h2>", unsafe_allow_html=True)
    orders_df = load_orders()
    
    if orders_df.empty:
        st.warning("No orders placed yet in the database.")
    else:
        st.markdown("### Customer Purchase Logs")
        
        # Display Summary Table
        st.dataframe(
            orders_df[['id', 'first_name', 'last_name', 'email', 'payment_method', 'total_price', 'is_paid', 'created_at']],
            use_container_width=True
        )
        
        st.markdown("---")
        st.markdown("### Order Details Inspector")
        order_ids = orders_df['id'].tolist()
        inspect_id = st.selectbox("Select Order ID to Inspect", order_ids)
        
        if inspect_id:
            order_row = orders_df[orders_df['id'] == inspect_id].iloc[0]
            items_df = load_order_items(inspect_id)
            
            col_cust, col_ship = st.columns(2)
            with col_cust:
                st.markdown("**Customer Information**")
                st.write(f"**Name**: {order_row['first_name']} {order_row['last_name']}")
                st.write(f"**Email**: {order_row['email']}")
                st.write(f"**Payment Method**: {order_row['payment_method']}")
                status_color = "green" if order_row['is_paid'] else "red"
                status_label = "Paid" if order_row['is_paid'] else "Unpaid (COD)"
                st.markdown(f"**Status**: <span style='color:{status_color};font-weight:bold;'>{status_label}</span>", unsafe_allow_html=True)
                
            with col_ship:
                st.markdown("**Shipping Address**")
                st.write(f"**Address**: {order_row['address']}")
                st.write(f"**City**: {order_row['city']}")
                st.write(f"**Zip Code**: {order_row['zip_code']}")
                st.write(f"**Placed At**: {order_row['created_at']}")
                
            st.markdown("<br>**Ordered Products List**", unsafe_allow_html=True)
            st.table(items_df[['product_name', 'quantity', 'price']])
            st.markdown(f"<h4 style='text-align: right;'>Grand Total: ₹{order_row['total_price']:,.2f}</h4>", unsafe_allow_html=True)
