import streamlit as st
import psycopg2
import pandas as pd

if not st.session_state.get("logged_in", False):
    st.error("Please login first")
    st.stop()

st.set_page_config(
 page_title ="Admin Dashboard",
    layout ="wide"
)

st.title("🛡️ Admin Dashboard")

connection = psycopg2.connect(
     host="localhost",
    database="my_sales_mg",
    user="postgres",
    password="1234",
    port="5432"
)

cursor = connection.cursor()

if "branch_id" not in st.session_state:
    st.switch_page("main.py")

branch_id = st.session_state["branch_id"]

total_sales_query = f"""
SELECT SUM(gross_sales)
FROM customer_sales
WHERE branch_id = {branch_id}
"""

total_orders_query = f"""
SELECT COUNT(*)
FROM customer_sales
WHERE branch_id = {branch_id}
"""

pending_query = f"""
SELECT SUM(pending_amount)
FROM customer_sales
WHERE branch_id = {branch_id}
"""

# =====================================================
# Execute KPI Queries
# =====================================================

cursor.execute(total_sales_query)
total_sales = cursor.fetchone()[0]

cursor.execute(total_orders_query)
total_orders = cursor.fetchone()[0]

cursor.execute(pending_query)
pending_amount = cursor.fetchone()[0]

# =====================================================
# Customer Sales Query
# =====================================================

query = f"""
SELECT *
FROM customer_sales
WHERE branch_id = {branch_id}
"""
df = pd.read_sql(query, connection)

st.write("Logged Branch ID:", branch_id)
st.write("Total Rows Returned:", len(df))

# =====================================================
# Chart Query
# =====================================================

chart_query = f"""
SELECT product_name,
SUM(gross_sales) AS total_sales
FROM customer_sales
WHERE branch_id = {branch_id}
GROUP BY product_name
"""

chart_df = pd.read_sql(chart_query, connection)

monthly_query = f"""
SELECT 
    TO_CHAR(date,'Mon') AS month,
    SUM(gross_sales) AS total_sales
FROM customer_sales
WHERE branch_id = {branch_id}
GROUP BY 
    TO_CHAR(date,'Mon'),
    DATE_PART('month', date)
ORDER BY DATE_PART('month', date)
"""

monthly_df = pd.read_sql(monthly_query, connection)

# =====================================================
# Status Chart Query
# =====================================================

status_query = f"""
SELECT 
    status,
    COUNT(*) AS total_count
FROM customer_sales
WHERE branch_id = {branch_id}
GROUP BY status
"""

status_df = pd.read_sql(status_query, connection)

top_product_query = f"""
SELECT
    product_name,
    SUM(gross_sales) AS total_sales
FROM customer_sales
WHERE branch_id = {branch_id}
GROUP BY product_name
ORDER BY total_sales DESC
LIMIT 5
"""

top_product_df = pd.read_sql(top_product_query, connection)

# =====================================================
# Sidebar Navigation
# =====================================================

st.sidebar.markdown(
"""
# 🏢 Sales Hub
### Admin Panel
"""
)

st.sidebar.title("📌 Navigation")

menu = st.sidebar.radio(

    "Go To",
    [
    "Dashboard",
    "Sales Data",
    "Charts",
    "Add Sales",
    "Add Payment Split",
    "Search Customer",
    "Date Filter",
    "Payment Split Report",
    "Download Report",
    "Update Sales",
    "Delete Sales"
]
)

# =====================================================
# Dashboard Section
# =====================================================

if menu == "Dashboard":

    st.subheader("📊 Dashboard Summary")

    col1, col2, col3 = st.columns(3)

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
         "💰 Total Sales",
        f"₹ {total_sales:,.2f}"
    )

with col2:
    st.metric(
        "📦 Total Orders",
         total_orders
    )

with col3:
    st.metric(
        "⌛ Pending Amount",
         f"₹ {pending_amount:,.2f}"
    )

# =====================================================
# Sales Data Section
# =====================================================

if menu == "Sales Data":

    st.subheader("📋 Customer Sales Data")

    st.dataframe(df, hide_index=True)

# =====================================================
# Charts Section
# =====================================================

monthly_df = pd.read_sql(monthly_query, connection)

status_query = f"""
SELECT 
    status AS sales_status,
    COUNT(*) AS total_count
FROM customer_sales
WHERE branch_id = {branch_id}
GROUP BY status
"""

status_df = pd.read_sql(status_query, connection)

if menu == "Charts":
    st.subheader("📊 Product Wise Sales")

    st.bar_chart(
    chart_df.set_index("product_name")
    )

    st.subheader("📈 Monthly Sales Trend")

    st.line_chart(
     monthly_df.set_index("month")
    )

    st.subheader("🥧 Sales Status Distribution")

    st.bar_chart(
    status_df.set_index("sales_status")
    )
    st.subheader("🏆 Top Selling Products")

    st.bar_chart(
    top_product_df.set_index("product_name")
    )

# =====================================================
# Add Sales Section
# =====================================================

if menu == "Add Sales":

    st.subheader("➕ Add New Sale")

    customer_name = st.text_input("Customer Name")

    mobile_number = st.text_input("Mobile Number")

    product_name = st.text_input("Product Name")

    gross_sales = st.number_input("Gross Sales", min_value=0.0)

    received_amount = st.number_input("Received Amount", min_value=0.0)

    status = st.selectbox(
     "Status",
        ["Open", "Close"],
        key="add_sale_status"
   )

    if st.button("Add Sale"):

        insert_query = """
        INSERT INTO customer_sales
        (
            branch_id,
            date,
            name,
            mobile_number,
            product_name,
            gross_sales,
            received_amount,
            status
        )
        VALUES
        (%s, CURRENT_DATE, %s, %s, %s, %s, %s, %s)
        """

        cursor.execute(
            insert_query,   
                (
                branch_id,
                customer_name,
                mobile_number,
                product_name,
                gross_sales,
                received_amount,
                status
            )
        )
        connection.commit()

        st.success("✅ Sale Added Successfully")

if menu == "Add Payment Split":

    st.subheader("💳 Add Payment Split")

    sale_id = st.number_input(
        "Sale ID",
        min_value=1,
        step=1
    )

    amount_paid = st.number_input(
    "Amount Paid",
        min_value=0.0
    )

    payment_method = st.selectbox(
        "Payment Method",
        ["Cash", "UPI", "Card"]
    )

    if st.button("Add Payment"):

        insert_query = """
         INSERT INTO payment_splits
        (
        sale_id,
        payment_date,
        amount_paid,
        payment_method
        )
        VALUES
        (%s,CURRENT_DATE,%s,%s)
        """

        cursor.execute(
            insert_query,
            (
                sale_id,
                amount_paid,
                payment_method
            )
        )

        connection.commit()

        st.success("✅ Payment Split Added Successfully")

# =====================================================
# Search Customer Section
# =====================================================

if menu == "Search Customer":

    st.subheader("🔍 Search Customer")

    search_mobile = st.text_input("Enter Mobile Number")

    if st.button("Search"):

        search_query = f"""
        SELECT *
        FROM customer_sales
        WHERE branch_id = {branch_id}
        AND mobile_number = '{search_mobile}'
        """

        search_df = pd.read_sql(search_query, connection)

        if not search_df.empty:

            st.success("✅ Customer Found")
            st.dataframe(search_df, hide_index=True)

        else:

            st.error("❌ Customer Not Found")

# =====================================================
# Date Filter Section
# =====================================================

if menu == "Date Filter":

    st.subheader("📅 Filter Sales by Date")

    start_date = st.date_input("Start Date")

    end_date = st.date_input("End Date")

    if st.button("Filter Data"):

        filter_query = f"""
        SELECT *
        FROM customer_sales
        WHERE branch_id = {branch_id}
        AND date BETWEEN '{start_date}' AND '{end_date}'
        """
        filter_df = pd.read_sql(filter_query, connection)

        st.dataframe(filter_df, hide_index=True)

# =====================================================
# Payment Split Report
# =====================================================

if menu == "Payment Split Report":

    st.subheader("💳 Payment Split Report")

    payment_query = f"""
    SELECT
        ps.payment_id,
        ps.sale_id,
        ps.payment_date,
        ps.amount_paid,
        ps.payment_method
    FROM payment_splits ps
    JOIN customer_sales cs
    ON ps.sale_id = cs.sale_id
    WHERE cs.branch_id = {branch_id}
    ORDER BY ps.payment_date DESC
    """

    payment_df = pd.read_sql(
        payment_query,
        connection
    )

    st.dataframe(
     payment_df,
        hide_index=True
    )

    payment_summary_query = f"""
    SELECT
        payment_method,
        SUM(amount_paid) AS total_amount
    FROM payment_splits ps
    JOIN customer_sales cs
    ON ps.sale_id = cs.sale_id
    WHERE cs.branch_id = {branch_id}
    GROUP BY payment_method
    """

    payment_summary_df = pd.read_sql(
        payment_summary_query,
        connection
    )

    st.subheader("💰 Payment Method Summary")

    st.bar_chart(
    payment_summary_df.set_index("payment_method")
    )   
# =====================================================
# Download Report Section
# =====================================================

# =====================================================
# Download Report Section
# =====================================================

if menu == "Download Report":

    st.subheader("📥 Download Sales Report")

    download_query = f"""
    SELECT *
    FROM customer_sales
    WHERE branch_id = {branch_id}
    """

    download_df = pd.read_sql(download_query, connection)


    csv = download_df.to_csv(index=False).encode("utf-8")

    st.download_button(

        label="📥 Download CSV",

        data=csv,

        file_name="sales_report.csv",

         mime="text/csv"
    )

# =====================================================
# Update Sales Section
# =====================================================

if menu == "Update Sales":

    st.subheader("✏️ Update Sales Record")

    if "record_loaded" not in st.session_state:
        st.session_state.record_loaded = False

    sale_id = st.number_input(
        "Enter Sale ID",
        min_value=1,
        step=1
    )

    if st.button("Load Record"):

        query = f"""
        SELECT *
        FROM customer_sales
        WHERE sale_id = {sale_id}
        AND branch_id = {branch_id}
        """

        record_df = pd.read_sql(query, connection)

        if not record_df.empty:

            st.session_state.record_df = record_df
            st.session_state.record_loaded = True

        else:

            st.error("❌ Record Not Found")

    if st.session_state.get("record_loaded", False):

        record_df = st.session_state.record_df

        product_name = st.text_input(
            "Product Name",
            value=record_df.iloc[0]["product_name"]
        )

        gross_sales = st.number_input(
            "Gross Sales",
            value=float(record_df.iloc[0]["gross_sales"])
        )

        received_amount = st.number_input(
            "Received Amount",
            value=float(record_df.iloc[0]["received_amount"])
        )

        current_status = record_df.iloc[0]["status"]

        status = st.selectbox(
            "Status",
            ["Open", "Close"],
            index=0 if current_status == "Open" else 1,
            key="update_sale_status"
        )

        if st.button("Update Record"):

            update_query = """
            UPDATE customer_sales
            SET
                product_name = %s,
                gross_sales = %s,
                received_amount = %s,
                status = %s
            WHERE sale_id = %s
            AND branch_id = %s
            """

            cursor.execute(
                update_query,
                (
                    product_name,
                    gross_sales,
                    received_amount,
                    status,
                    sale_id,
                    branch_id
                )
            )

            connection.commit()

            st.success("✅ Record Updated Successfully")

            st.session_state.record_loaded = False

if menu == "Delete Sales":
 
    st.subheader("🗑️ Delete Sales Record")

    sale_id = st.number_input(
        "Enter Sale ID to Delete",
         min_value=1,
        step=1,
         key="delete_sale_id"
        )

    if st.button("Delete Record"):

        check_query = """
        SELECT COUNT(*)
        FROM payment_splits
        WHERE sale_id = %s
        """

        cursor.execute(
            check_query,
            (sale_id,)
        )

        payment_count = cursor.fetchone()[0]

        if payment_count > 0:

            st.error(
                "❌ Cannot delete this sale because payment records exist."
            )

        else:

            cursor.execute(
                """
                DELETE FROM customer_sales
                WHERE sale_id = %s
                """,
                (sale_id,)
            )

            connection.commit()

            st.success(
                "✅ Sale Deleted Successfully"
            )

# =====================================================
# Logout Button
# =====================================================

st.sidebar.markdown("---")

if st.sidebar.button("Logout"):

    st.session_state.clear()

    st.rerun()
    