import streamlit as st
import psycopg2
import pandas as pd


if not st.session_state.get("logged_in", False):
    st.error("Please login first")
    st.stop()

st.set_page_config(
    page_title="Super Admin",
    layout="wide"
)

st.title("👑 Super Admin Dashboard")

connection = psycopg2.connect(

    host="localhost",

    database="my_sales_mg",

    user="postgres",
    
    password="1234",

    port="5432"
)

cursor = connection.cursor()

st.sidebar.markdown(
"""
# 👑 Sales Hub
### Super Admin Panel
"""
)


st.sidebar.title("📌 Navigation")

menu = st.sidebar.radio(
    "Go To",
    [
        "Customer Sales Data",
        "Live SQL Business Analytics Engine",
        "Branch Performance",
        "Company Monthly Sales Trend",
        "Download Company Report",
        "Add Sales For Any Branch",
        "Update Sales Record",
        "Delete Sales Record",
        "Payment Split Details"
    ]
)

#Total sales

cursor.execute("""
SELECT SUM(gross_sales)
FROM customer_sales
"""
)

total_sales = cursor.fetchone()[0]

# Total Orders

cursor.execute("""
SELECT COUNT(*)
FROM customer_sales
""")

total_orders = cursor.fetchone()[0]

# Pending Amount

cursor.execute("""
SELECT SUM(pending_amount)
FROM customer_sales
""")

pending_amount = cursor.fetchone()[0]

# Branch Count

cursor.execute("""
SELECT COUNT(*)
FROM branches
""")

branch_count = cursor.fetchone()[0]

col1,col2,col3,col4 = st.columns(4)

col1.metric(
"💰 Total Sales",
total_sales
)

col2.metric(
"📦 Orders",
total_orders
)

col3.metric(
"⌛ Pending",
pending_amount
)

col4.metric(
"🏢 Branches",
branch_count
)

if menu == "Live SQL Business Analytics Engine":

    st.subheader("💻 Live SQL Business Analytics Engine")

    query_option = st.selectbox(
    "Choose Target Predefined Operational Query",
    [
        "1. Retrieve all records from customer_sales",
        "2. Retrieve all records from branches",
        "3. Retrieve all records from payment_splits",
        "4. Display all sales with status = 'Open'",
        "5. Retrieve all sales belonging to Chennai branch",

        "6. Calculate total gross sales",
        "7. Calculate total received amount",
        "8. Calculate total pending amount",
        "9. Count sales per branch",
        "10. Average gross sales",

        "11. Sales details with branch name",
        "12. Sales with total payment received",
        "13. Branch-wise total sales",
        "14. Sales with payment method",
        "15. Sales with branch admin name",

        "16. Pending amount > 5000",
        "17. Top 3 highest gross sales",
        "18. Branch with highest sales",
        "19. Monthly sales summary",
        "20. Payment method-wise collection"
    ]
)

    if query_option == "1. Retrieve all records from customer_sales":

        query = """
        SELECT *
        FROM customer_sales
        """

        result = pd.read_sql(query, connection)
        st.dataframe(result)

    elif query_option == "2. Retrieve all records from branches":

        query = """
        SELECT *
        FROM branches
        """

        result = pd.read_sql(query, connection)
        st.dataframe(result)

    elif query_option == "3. Retrieve all records from payment_splits":

        query = """
        SELECT *
        FROM payment_splits
        """

        result = pd.read_sql(query, connection)
        st.dataframe(result)

    elif query_option == "4. Display all sales with status = 'Open'":

        query = """
        SELECT *
        FROM customer_sales
        WHERE status = 'Open'
        """

        result = pd.read_sql(query, connection)

        st.dataframe(
        result,
        hide_index=True
    )

    elif query_option == "5. Retrieve all sales belonging to Chennai branch":

        query = """
        SELECT cs.*
        FROM customer_sales cs
        JOIN branches b
        ON cs.branch_id = b.branch_id
        WHERE b.branch_name = 'Chennai'
        """

        result = pd.read_sql(query, connection)

        st.dataframe(result)

    elif query_option == "6. Calculate total gross sales":

        query = """
        SELECT
        SUM(gross_sales) AS total_gross_sales
        FROM customer_sales
        """

        result = pd.read_sql(query, connection)
        st.dataframe(result)

    elif query_option == "7. Calculate total received amount":

        query = """
        SELECT
        SUM(received_amount) AS total_received_amount   
        FROM customer_sales
        """

        result = pd.read_sql(query, connection)
        st.dataframe(result)

    elif query_option == "8. Calculate total pending amount":

        query = """
        SELECT
        SUM(pending_amount) AS total_pending_amount
        FROM customer_sales
        """

        result = pd.read_sql(query, connection)
        st.dataframe(result)


    elif query_option == "9. Count sales per branch":


        query = """
        SELECT
        branches.branch_name,
        COUNT(customer_sales.sale_id) AS total_sales
        FROM customer_sales
        JOIN branches
        ON customer_sales.branch_id = branches.branch_id
        GROUP BY branches.branch_name;
        """

        result = pd.read_sql(query, connection)
        st.dataframe(result)

    elif query_option  == "10. Average gross sales":

        query = """
        SELECT
        AVG(gross_sales) AS average_sales
        FROM customer_sales
        """

        result = pd.read_sql(query,connection)
        st.dataframe(result)

    elif query_option == "11. Sales details with branch name":

        query = """
        SELECT
        customer_sales.sale_id,
        customer_sales.name,
        customer_sales.product_name,
        customer_sales.gross_sales,
        branches.branch_name
        FROM customer_sales
        JOIN branches
        ON customer_sales.branch_id = branches.branch_id
        """

        result = pd.read_sql(query,connection)
        st.dataframe(result)

    elif query_option == "12. Sales with total payment received":

        query ="""
        SELECT
        customer_sales.sale_id,
        customer_sales.name,
        customer_sales.gross_sales,
        payment_splits.amount_paid,
        payment_splits.payment_method
        FROM customer_sales
        JOIN payment_splits
        ON customer_sales.sale_id = payment_splits.sale_id
        """

        result = pd.read_sql(query,connection)
        st.dataframe(result)

    elif query_option == "13. Branch-wise total sales":

        query ="""
        SELECT
        branches.branch_name,
        SUM(customer_sales.gross_sales) 
        AS total_branch_sales   
        FROM customer_sales
        JOIN branches
        ON customer_sales.branch_id = branches.branch_id
        GROUP BY branches.branch_name;
        """

        result = pd.read_sql(query,connection)
        st.dataframe(result)

    elif query_option == "14. Sales with payment method":

        query = """
        SELECT
        customer_sales.name,
        payment_splits.payment_method,
        payment_splits.amount_paid
        FROM customer_sales
        JOIN payment_splits
        ON customer_sales.sale_id = payment_splits.sale_id
        """

        result = pd.read_sql(query,connection)
        st.dataframe(result)

    elif query_option == "15. Sales with branch admin name":

        query ="""
        SELECT
        customer_sales.name,
        branches.branch_name,
        branches.branch_admin_name
        FROM customer_sales
        JOIN branches
        ON customer_sales.branch_id = branches.branch_id
        """

        result = pd.read_sql(query,connection)
        st.dataframe(result)

    elif query_option == "16. Pending amount > 5000":

        query ="""
        SELECT
            sale_id,
            name,
            gross_sales,
            received_amount,
            pending_amount
        FROM customer_sales
        WHERE pending_amount > 5000
        """
        result = pd.read_sql(query,connection)
        st.dataframe(result)
    
    elif query_option == "17. Top 3 highest gross sales":
        
        query ="""
         SELECT
            sale_id,
            name,
            gross_sales
        FROM customer_sales
        ORDER BY gross_sales DESC
        LIMIT 3;
        """

        result = pd.read_sql(query, connection)

        st.dataframe(
            result,
            hide_index=True
        )

    elif query_option == "18. Branch with highest sales":

        query ="""
        SELECT
        branches.branch_name,
        SUM(customer_sales.gross_sales)
        AS total_sales
        FROM customer_sales
        JOIN branches
        ON customer_sales.branch_id = branches.branch_id
        GROUP BY branches.branch_name
        ORDER BY total_sales DESC
        LIMIT 1;
        """

        result = pd.read_sql(query,connection)
        st.dataframe(result)

    elif query_option == "19. Monthly sales summary":

            query ="""
            SELECT
            EXTRACT(YEAR FROM date) AS sales_year,
            EXTRACT(MONTH FROM date) AS sales_month,
            SUM(gross_sales) AS monthly_sales
            FROM customer_sales
            GROUP BY sales_year, sales_month
            ORDER BY sales_year, sales_month;
            """

            result = pd.read_sql(query,connection)
            st.dataframe(result)
    
    elif query_option == "20. Payment method-wise collection":

            query ="""
                SELECT
                payment_method,
                SUM(amount_paid)    
                AS total_collection
                FROM payment_splits
                GROUP BY payment_method
                """

            result = pd.read_sql(query,connection)
            st.dataframe(result)

if menu == "Customer Sales Data":
   
    st.subheader("📊 Customer Sales Data")

    search_text = st.text_input(
        "🔍 Search Customer Name or Mobile Number"
    )

    query = """
    SELECT *
    FROM customer_sales
    """

    df = pd.read_sql(
        query,
        connection
    )
    if search_text:

        df = df[
            (df["name"].str.lower() == search_text.lower())
            |
            (df["mobile_number"].astype(str).str.contains(
                search_text,
                na=False
        )   )
    ]      

    st.dataframe(
        df,
        hide_index=True
    )

# =====================================================
# Branch Performance Chart
# =====================================================

if menu == "Branch Performance":

            branch_query = """
            SELECT 
                branches.branch_name,
                SUM(customer_sales.gross_sales) AS total_sales
            FROM customer_sales
            JOIN branches
            ON customer_sales.branch_id = branches.branch_id
            GROUP BY branches.branch_name
            ORDER BY total_sales DESC
            """

            branch_df = pd.read_sql(
            branch_query,
            connection
        )

            st.subheader("🏢 Branch Performance")

            st.bar_chart(
             branch_df.set_index("branch_name")
)

# =====================================================
# Company Monthly Sales Trend
# =====================================================

if menu == "Company Monthly Sales Trend":
        
        monthly_query = """
            SELECT

                TO_CHAR(date,'Mon') AS month,
                SUM(gross_sales) AS total_sales
            FROM customer_sales
            GROUP BY
            TO_CHAR(date,'Mon'),
            DATE_PART('month', date)
            ORDER BY DATE_PART('month', date)
            """
        monthly_df = pd.read_sql(monthly_query, 
                         connection
)



        st.subheader("📈 Company Monthly Sales Trend")

        st.line_chart(
            monthly_df.set_index("month")
    )
# =====================================================
# Download Company Report
# =====================================================

if menu == "Download Company Report":
        st.subheader("Download Compary Report")

        download_query = """
        SELECT * 
        FROM customer_sales
        """

        download_df = pd.read_sql(download_query,
                          connection
        )
        csv = download_df.to_csv(
        index=False
        ).encode("utf-8")


        st.download_button(
            label = "📥Download CSV",
            data = csv,
            file_name = "company_sales_report.csv",
            mime="text/csv"
        )
        
   
        st.markdown("---")

if menu == "Add Sales For Any Branch":
        
        st.subheader("➕ Add Sales For Any Branch")

        branch_query = """
            SELECT branch_id, branch_name
                FROM branches
                ORDER BY branch_name
                """

        branch_df = pd.read_sql(branch_query, connection)

        selected_branch = st.selectbox(
                "Select Branch",
                branch_df["branch_name"]
        )

        customer_name = st.text_input("Customer Name")

        mobile_number = st.text_input("Mobile Number")

        product_name = st.text_input("Product Name")

        gross_sales = st.number_input(
        "Gross Sales",
            min_value=0.0
        )

        received_amount = st.number_input(
            "Received Amount",
            min_value=0.0
        )

        status = st.selectbox(
                "Status",
                ["Open", "Close"],
                key="super_admin_status"
            )

        if st.button("Add Sale"):

            branch_id = branch_df[
                branch_df["branch_name"] == selected_branch
            ]["branch_id"].iloc[0]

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
            (%s,CURRENT_DATE,%s,%s,%s,%s,%s,%s)
            """

            cursor.execute(
                insert_query,
                (
                    int(branch_id),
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


#-----------------------------

#Upate Sales Record
#---------------------------------

if menu == "Update Sales Record":

    st.subheader("✏️ Update Sales Record")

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
        """

        record_df = pd.read_sql(
            query,
            connection
        )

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

        status = st.selectbox(
            "Status",
            ["Open", "Close"]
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
            """

            cursor.execute(
                update_query,
                (
                    product_name,
                    gross_sales,
                    received_amount,
                    status,
                    sale_id
                )
            )

            connection.commit()

            st.success("✅ Record Updated Successfully")

            st.session_state.record_loaded = False
    # =====================================================
# DELETE SECTION (NEW)
# =====================================================
        st.markdown("---")

if menu == "Delete Sales Record":
        st.subheader("🗑️ Delete Sales Record")

        delete_df = pd.read_sql("""
        SELECT sale_id, name, branch_id, gross_sales
        FROM customer_sales
        ORDER BY sale_id DESC
        """
                    , connection)

        selected_sale = st.selectbox(
            "Select Sale ID to Delete",
            delete_df["sale_id"]
        )

        record = delete_df[delete_df["sale_id"] == selected_sale]

        st.write("Selected Record:")
        st.dataframe(record, hide_index=True)

        if st.button("Delete Record"):

            cursor.execute(
                """
                DELETE FROM customer_sales
                WHERE sale_id = %s
                """,
                (selected_sale,)
            )

            connection.commit()

            st.success("✅ Record Deleted Successfully")


        st.markdown("---")
if menu == "Payment Split Details":
        st.subheader("💳 Payment Split Details")

        payment_query = """
        SELECT *
        FROM payment_splits
        ORDER BY payment_date DESC
        """

        payment_df = pd.read_sql(
            payment_query,
            connection
        )

        st.dataframe(
        payment_df,
         hide_index=True
        )


        payment_summary_query = """
        SELECT
            payment_method,
            SUM(amount_paid) AS total_amount
        FROM payment_splits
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
# Logout Button
# =====================================================

st.sidebar.markdown("---")

if st.sidebar.button("Logout"):

    st.session_state.clear()

    st.rerun()

