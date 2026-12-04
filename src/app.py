import streamlit as st
import pandas as pd
import plotly.express as px

# ==========================================
# PostgreSQL Connection
# ==========================================

import plotly.express as px
from dotenv import load_dotenv
import os
load_dotenv()

from utils import run_query as get_data

# ==========================================
# Streamlit Configuration
# ==========================================

st.set_page_config(
    page_title="E-Commerce Performance Decoder",
    page_icon="🛒",
    layout="wide"
)
st.markdown(
    """
    <style>
    /* pull content up so the title sits at the top-left */
    .block-container {
        padding-top: 2rem;
        padding-left: 2rem;
        padding-right: 2rem;
    }

    /* keep every page title on one line, left-aligned */
    h1 {
        font-size: 1.9rem !important;
        text-align: left !important;
        white-space: nowrap;
        padding-top: 0;
        margin-bottom: 0.25rem;
    }
    </style>
    """,
    unsafe_allow_html=True
)
st.sidebar.title("Choose a Page")

page = st.sidebar.selectbox(
    "Go to",
    [
        "Business Overview",
        "Sales Analysis",
        "Customer Analysis",
        "Seller & Product Analysis",
        "Delivery Analysis",
        "Customer Experience",
        #"Advanced Scenarios",
        "Business Insights"
    ]
)

# ==========================================
# PAGE 2: BUSINESS OVERVIEW
# ==========================================

if page == "Business Overview":
    st.title("📈 Business Overview")

    overview = get_data("""
        SELECT
            (SELECT COUNT(DISTINCT order_id)
             FROM order_features
             WHERE order_status = 'delivered') AS total_orders,

            (SELECT COUNT(DISTINCT customer_unique_id)
             FROM order_features
             WHERE order_status = 'delivered') AS total_customers,

            (SELECT COUNT(DISTINCT seller_id)
             FROM order_items) AS total_sellers,

            (SELECT ROUND(SUM(total_order_value)::NUMERIC, 2)
             FROM order_features
             WHERE order_status = 'delivered') AS total_revenue,

            (SELECT ROUND(AVG(total_order_value)::NUMERIC, 2)
             FROM order_features
             WHERE order_status = 'delivered') AS average_order_value,

            (SELECT ROUND(AVG(avg_review_score)::NUMERIC, 2)
             FROM order_features
             WHERE order_status = 'delivered') AS average_review_score
    """)

    st.caption(
        "High-level view of marketplace performance: revenue, orders, customers, "
        "sellers, average order value and customer satisfaction. Totals use "
        "delivered orders unless stated otherwise."
    )

    # ---------- KPI cards ----------
    st.markdown(
        """
        <style>
        .kpi-card {
            background: linear-gradient(135deg, #1f3c88 0%, #2a5298 100%);
            padding: 18px 20px;
            border-radius: 14px;
            color: white;
            box-shadow: 0 4px 10px rgba(0,0,0,0.15);
        }
        .kpi-title { font-size: 0.85rem; opacity: 0.85; margin-bottom: 4px; }
        .kpi-value { font-size: 1.8rem; font-weight: 700; }
        .kpi-green  { background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%); }
        .kpi-orange { background: linear-gradient(135deg, #f7971e 0%, #ffb347 100%); }
        .kpi-purple { background: linear-gradient(135deg, #6a3093 0%, #a044ff 100%); }
        .kpi-red    { background: linear-gradient(135deg, #cb2d3e 0%, #ef473a 100%); }
        </style>
        """,
        unsafe_allow_html=True
    )

    def kpi_card(title, value, style=""):
        return (
            f'<div class="kpi-card {style}">'
            f'<div class="kpi-title">{title}</div>'
            f'<div class="kpi-value">{value}</div>'
            f'</div>'
        )

    col1, col2, col3 = st.columns(3)
    col4, col5, col6 = st.columns(3)

    col1.markdown(
        kpi_card("💰 Total Revenue", f"₹{overview['total_revenue'][0]:,.0f}"),
        unsafe_allow_html=True
    )
    col2.markdown(
        kpi_card("🛒 Total Orders", f"{overview['total_orders'][0]:,.0f}", "kpi-green"),
        unsafe_allow_html=True
    )
    col3.markdown(
        kpi_card("👥 Total Customers", f"{overview['total_customers'][0]:,.0f}", "kpi-orange"),
        unsafe_allow_html=True
    )
    col4.markdown(
        kpi_card("🏪 Total Sellers", f"{overview['total_sellers'][0]:,.0f}", "kpi-purple"),
        unsafe_allow_html=True
    )
    col5.markdown(
        kpi_card("🧾 Average Order Value", f"₹{overview['average_order_value'][0]:,.2f}", "kpi-red"),
        unsafe_allow_html=True
    )
    col6.markdown(
        kpi_card("⭐ Average Review Score", f"{overview['average_review_score'][0]:.2f} / 5"),
        unsafe_allow_html=True
    )

    st.markdown("<br>", unsafe_allow_html=True)

    # ---------- Order status donut ----------
    status_df = get_data("""
        SELECT
            order_status,
            COUNT(*) AS total_orders
        FROM order_features
        GROUP BY order_status
        ORDER BY total_orders DESC
    """)

    st.subheader("Order Status Distribution")

    fig = px.histogram(
        status_df,
        x="order_status",
        y="total_orders",
        title="Orders by Status",
        color="total_orders"
    )
    
    st.plotly_chart(fig, use_container_width=True)

    st.info(
        "**Observation:** The business has generated revenue from delivered "
        "orders across multiple customers and sellers.\n\n"
        "**Interpretation:** Revenue, order volume, customer base, and seller "
        "participation provide a high-level view of business performance.\n\n"
        "**Business Impact:** Management can monitor overall growth, identify "
        "changes in demand, and assess marketplace health."
    )
# ==========================================
# PAGE 3: SALES ANALYSIS
# ==========================================

elif page == "Sales Analysis":
    st.title("💰 Sales Analysis")

    st.caption(
    "Tracks how revenue changes over time and where it comes from: "
    "product categories, top-selling products and customer locations."
)

    monthly_revenue = get_data("""
        SELECT
            TO_CHAR(order_purchase_timestamp, 'YYYY-MM') AS order_month,
            COUNT(DISTINCT order_id) AS total_orders,
            ROUND(SUM(total_order_value)::NUMERIC, 2) AS total_revenue
        FROM order_features
        WHERE order_status = 'delivered'
        GROUP BY order_month
        ORDER BY order_month
    """)

    st.subheader("Monthly Revenue Trend")

    fig = px.line(
        monthly_revenue,
        x="order_month",
        y="total_revenue",
        markers=True,
        title="Monthly Revenue Trend"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Revenue by Product Category")

    category_revenue = get_data("""
        SELECT
            product_category,
            category_order_count,
            category_revenue,
            category_average_order_value
        FROM category_features
        ORDER BY category_revenue DESC
        LIMIT 20
    """)

    category_revenue["category_revenue"] = pd.to_numeric(
        category_revenue["category_revenue"],
        errors="coerce"
    )

    fig = px.bar(
        category_revenue,
        x="category_revenue",
        y="product_category",
        orientation="h",
        title="Top 20 Categories by Revenue",
        color="category_revenue"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Top Selling Products")

    top_products = get_data("""
        SELECT
            product_id,
            product_category,
            product_units_sold,
            product_revenue,
            product_average_rating
        FROM product_features
        WHERE product_revenue IS NOT NULL
        ORDER BY product_revenue DESC
        LIMIT 20
    """)

    st.dataframe(top_products, use_container_width=True)

    st.subheader("Sales by Customer Location")

    sales_by_location = get_data("""
        SELECT
            customer_state,
            COUNT(DISTINCT order_id) AS total_orders,
            ROUND(SUM(total_order_value)::NUMERIC, 2) AS total_revenue
        FROM order_features
        WHERE order_status = 'delivered'
        GROUP BY customer_state
        ORDER BY total_revenue DESC
        LIMIT 20
    """)

    fig = px.bar(
        sales_by_location,
        x="customer_state",
        y="total_revenue",
        title="Revenue by Customer State",
        color="total_revenue"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.info(
        "**Observation:** Revenue varies across months, categories, products, "
        "and locations.\n\n"
        "**Interpretation:** Certain categories, products, and locations "
        "contribute more strongly to total revenue.\n\n"
        "**Business Impact:** Focus on high-revenue categories and locations, "
        "improve inventory planning, and design targeted marketing campaigns."
    )


# ==========================================
# PAGE 4: CUSTOMER ANALYSIS
# ==========================================

elif page == "Customer Analysis":
    st.title("👥 Customer Analysis")

    st.caption(
    "Shows where customers are located, how much they spend, who the top "
    "customers are, and how many are new versus repeat buyers."
)
    
    st.subheader("Customer Distribution by State")

    customer_distribution = get_data("""
        SELECT
            customer_state,
            COUNT(DISTINCT customer_unique_id) AS total_customers,
            ROUND(SUM(total_order_value)::NUMERIC, 2) AS total_revenue
        FROM order_features
        WHERE order_status = 'delivered'
        GROUP BY customer_state
        ORDER BY total_customers DESC
        LIMIT 20
    """)

    fig = px.bar(
        customer_distribution,
        x="customer_state",
        y="total_customers",
        title="Customer Distribution by State",
        color="total_customers"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Repeat vs New Customers")

    customer_type = get_data("""
        SELECT
            customer_type,
            COUNT(*) AS customer_count,
            ROUND(SUM(customer_total_spending)::NUMERIC, 2) AS total_spending
        FROM customer_features
        GROUP BY customer_type
    """)

    fig = px.pie(
        customer_type,
        names="customer_type",
        values="customer_count",
        title="Repeat vs New Customers",
        hole=0.4
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Top 20 Customers by Spending")

    top_customers = get_data("""
        WITH customer_sales AS (
            SELECT
                customer_unique_id,
                customer_order_count,
                customer_total_spending,
                customer_average_order_value,
                customer_type,
                DENSE_RANK() OVER (
                    ORDER BY customer_total_spending DESC
                ) AS spending_rank
            FROM customer_features
        )
        SELECT *
        FROM customer_sales
        ORDER BY customer_total_spending DESC
        LIMIT 20
    """)

    st.dataframe(top_customers, use_container_width=True)

    st.subheader("Customer Spending Distribution")

    customer_spending = get_data("""
        SELECT
            customer_total_spending
        FROM customer_features
    """)

    customer_spending["customer_total_spending"] = pd.to_numeric(
        customer_spending["customer_total_spending"],
        errors="coerce"
    )

    fig = px.histogram(
        customer_spending,
        x="customer_total_spending",
        nbins=200,
        title="Customer Total Spending Distribution"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.info(
        "**Observation:** Most customers may place only one order, while a "
        "smaller group places multiple orders.\n\n"
        "**Interpretation:** Repeat purchasing may be limited, indicating an "
        "opportunity to improve customer retention and lifetime value.\n\n"
        "**Business Impact:** Increasing repeat purchases can grow revenue "
        "without relying only on new-customer acquisition."
    )


# ==========================================
# PAGE 5: SELLER AND PRODUCT ANALYSIS
# ==========================================

elif page == "Seller & Product Analysis":
    st.title("🏪 Seller & Product Analysis")

    st.caption(
    "Compares seller and category performance by revenue, order volume and "
    "ratings to identify strong and weak contributors."
)

    st.subheader("Top 20 Sellers by Revenue")

    top_sellers = get_data("""
        SELECT
            seller_id,
            seller_city,
            seller_state,
            seller_order_count,
            seller_revenue,
            seller_average_rating,
            DENSE_RANK() OVER (
                ORDER BY seller_revenue DESC
            ) AS revenue_rank
        FROM seller_features
        ORDER BY seller_revenue DESC
        LIMIT 20
    """)

    st.dataframe(top_sellers, use_container_width=True)

    st.subheader("Seller Revenue Distribution")

    seller_revenue = get_data("""
        SELECT
            seller_id,
            seller_revenue
        FROM seller_features
        WHERE seller_revenue IS NOT NULL
    """)

    seller_revenue["seller_revenue"] = pd.to_numeric(
        seller_revenue["seller_revenue"],
        errors="coerce"
    )

    fig = px.histogram(
        seller_revenue,
        x="seller_revenue",
        nbins=50,
        title="Seller Revenue Distribution"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Product Category Performance")

    category_performance = get_data("""
        SELECT
            product_category,
            category_order_count,
            category_units_sold,
            category_revenue,
            category_average_order_value,
            category_average_rating
        FROM category_features
        ORDER BY category_revenue DESC
        LIMIT 20
    """)

    for column in [
        "category_revenue",
        "category_average_order_value",
        "category_average_rating"
    ]:
        category_performance[column] = pd.to_numeric(
            category_performance[column],
            errors="coerce"
        )

    st.dataframe(category_performance, use_container_width=True)

    st.subheader("Category Rating vs Average Order Value")

    fig = px.scatter(
        category_performance,
        x="category_average_order_value",
        y="category_average_rating",
        size="category_revenue",
        hover_name="product_category",
        title="Category Rating vs Average Order Value"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.info(
        "**Observation:** Seller revenue and category performance are "
        "unevenly distributed.\n\n"
        "**Interpretation:** A small group of sellers and categories may "
        "contribute a large share of total revenue.\n\n"
        "**Business Impact:** Support top sellers, diversify the seller base, "
        "and monitor quality and delivery performance."
    )


# ==========================================
# PAGE 6: DELIVERY ANALYSIS
# ==========================================

elif page == "Delivery Analysis":
    st.title("🚚 Delivery Analysis")

    st.caption(
    "Measures delivery speed and reliability: on-time versus delayed orders, "
    "performance by state, and how delays relate to review scores. "
    "Delay is delivery date minus estimated date, so negative means early."
)

    st.subheader("Delivery Performance Summary")

    delivery_summary = get_data("""
        SELECT
            delivery_status,
            COUNT(*) AS total_orders,
            ROUND(AVG(delivery_days)::NUMERIC, 2) AS average_delivery_days,
            ROUND(AVG(delivery_delay_days)::NUMERIC, 2) AS average_delay_days,
            ROUND(AVG(avg_review_score)::NUMERIC, 2) AS average_review_score
        FROM order_features
        WHERE order_status = 'delivered'
        GROUP BY delivery_status
    """)

    st.dataframe(delivery_summary, use_container_width=True)

    st.subheader("On-Time vs Delayed Orders")

    delivery_status_df = get_data("""
        SELECT
            delivery_status,
            COUNT(*) AS total_orders
        FROM order_features
        WHERE order_status = 'delivered'
        GROUP BY delivery_status
    """)

    fig = px.pie(
        delivery_status_df,
        names="delivery_status",
        values="total_orders",
        title="On-Time vs Delayed Orders",
        hole=0.4
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Review Score by Delivery Status")

    review_by_delivery = get_data("""
        SELECT
            delivery_status,
            avg_review_score
        FROM order_features
        WHERE order_status = 'delivered'
          AND avg_review_score IS NOT NULL
    """)

    review_by_delivery["avg_review_score"] = pd.to_numeric(
        review_by_delivery["avg_review_score"],
        errors="coerce"
    )

    fig = px.box(
        review_by_delivery,
        x="delivery_status",
        y="avg_review_score",
        title="Review Score by Delivery Status"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Delivery Performance by Location")

    delivery_by_location = get_data("""
        SELECT
            customer_state,
            COUNT(*) AS delivered_orders,
            ROUND(AVG(delivery_days)::NUMERIC, 2) AS average_delivery_days,
            ROUND(
                AVG(
                    CASE
                        WHEN delivery_status = 'delayed' THEN 1
                        ELSE 0
                    END
                ) * 100,
                2
            ) AS delayed_percentage,
            ROUND(AVG(avg_review_score)::NUMERIC, 2) AS average_review_score
        FROM order_features
        WHERE order_status = 'delivered'
        GROUP BY customer_state
        ORDER BY delayed_percentage DESC
        LIMIT 20
    """)

    st.dataframe(delivery_by_location, use_container_width=True)

    st.subheader("Delivery Delay vs Review Score")

    delay_review = get_data("""
        SELECT
            delivery_delay_days,
            avg_review_score
        FROM order_features
        WHERE order_status = 'delivered'
          AND avg_review_score IS NOT NULL
          AND delivery_delay_days IS NOT NULL
    """)

    delay_review["delivery_delay_days"] = pd.to_numeric(
        delay_review["delivery_delay_days"],
        errors="coerce"
    )

    delay_review["avg_review_score"] = pd.to_numeric(
        delay_review["avg_review_score"],
        errors="coerce"
    )

    fig = px.scatter(
        delay_review,
        x="delivery_delay_days",
        y="avg_review_score",
        trendline="ols",
        title="Delivery Delay vs Review Score"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.info(
        "**Observation:** Delayed orders tend to receive lower review scores "
        "than on-time orders.\n\n"
        "**Interpretation:** Customers may associate late delivery with a "
        "poorer shopping experience.\n\n"
        "**Business Impact:** Reducing delivery delays can improve customer "
        "satisfaction, protect seller reputation, and reduce negative reviews."
    )


# ==========================================
# PAGE 7: CUSTOMER EXPERIENCE
# ==========================================

elif page == "Customer Experience":
    st.title("⭐ Customer Experience")

    st.caption(
    "Summarises customer satisfaction through review score distribution, "
    "category ratings and the link between ratings and delivery performance."
    )

    st.subheader("Review Score Distribution")

    review_distribution = get_data("""
        SELECT
            avg_review_score AS review_score,
            COUNT(*) AS order_count
        FROM order_features
        WHERE avg_review_score IS NOT NULL
        GROUP BY avg_review_score
        ORDER BY review_score
    """)

    fig = px.bar(
        review_distribution,
        x="review_score",
        y="order_count",
        title="Review Score Distribution"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Reviews by Product Category")

    reviews_by_category = get_data("""
        SELECT
            product_category,
            category_average_rating,
            category_order_count
        FROM category_features
        WHERE category_order_count >= 100
        ORDER BY category_average_rating DESC
        LIMIT 20
    """)

    fig = px.bar(
        reviews_by_category,
        x="category_average_rating",
        y="product_category",
        orientation="h",
        title="Top 20 Categories by Average Review Score"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Rating vs Delivery Performance")

    rating_delivery = get_data("""
        SELECT
            delivery_status,
            ROUND(AVG(avg_review_score)::NUMERIC, 2) AS average_review_score,
            COUNT(*) AS total_orders
        FROM order_features
        WHERE order_status = 'delivered'
          AND avg_review_score IS NOT NULL
        GROUP BY delivery_status
    """)

    fig = px.bar(
        rating_delivery,
        x="delivery_status",
        y="average_review_score",
        title="Average Review Score by Delivery Performance",
        color="average_review_score"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.info(
        "**Observation:** Review scores differ across delivery performance "
        "and product categories.\n\n"
        "**Interpretation:** Customer experience is influenced by delivery "
        "reliability and product-category experience.\n\n"
        "**Business Impact:** Improving delivery performance and monitoring "
        "low-rated categories can increase customer satisfaction."
    )
# ==========================================
# ADVANCED BUSINESS SCENARIOS
# ==========================================

elif page == "Advanced Scenarios":
    st.title("🔬 Advanced Business Scenarios")

    st.caption(
        "Hypotheses to explore. Findings are associations from observational "
        "data, not proof of cause."
    )

    st.subheader("Review Score by Delivery Delay Bucket")

    st.caption(
        "Look for the delay at which average scores and the share of 1-2 star reviews change sharply."
    )

    delay_bucket = get_data("""
        SELECT
            CASE
                WHEN delivery_delay_days < 0  THEN '1. Early'
                WHEN delivery_delay_days = 0  THEN '2. On the day'
                WHEN delivery_delay_days <= 3 THEN '3. 1-3 days late'
                WHEN delivery_delay_days <= 7 THEN '4. 4-7 days late'
                ELSE '5. 8+ days late'
            END AS delay_bucket,
            COUNT(*) AS orders,
            ROUND(AVG(avg_review_score)::NUMERIC, 2) AS avg_review_score,
            ROUND(AVG((avg_review_score <= 2)::INT) * 100, 1) AS pct_low_reviews
        FROM order_features
        WHERE order_status = 'delivered'
          AND avg_review_score IS NOT NULL
          AND delivery_delay_days IS NOT NULL
        GROUP BY 1
        ORDER BY 1
    """)

    delay_bucket["avg_review_score"] = pd.to_numeric(
        delay_bucket["avg_review_score"],
        errors="coerce"
    )

    delay_bucket["pct_low_reviews"] = pd.to_numeric(
        delay_bucket["pct_low_reviews"],
        errors="coerce"
    )

    fig = px.bar(
        delay_bucket,
        x="delay_bucket",
        y="avg_review_score",
        title="Average Review Score by Delay Bucket",
        color="avg_review_score"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(delay_bucket, use_container_width=True)

    st.subheader("Delivery Estimate Accuracy by State")

    st.caption(
        "Negative values mean orders arrive earlier than promised on average; very large negatives suggest over-generous estimates."
    )

    estimate_accuracy = get_data("""
        SELECT
            customer_state,
            COUNT(*) AS orders,
            ROUND(AVG(order_estimated_delivery_date::DATE
                      - order_purchase_timestamp::DATE)::NUMERIC, 1) AS avg_estimated_days,
            ROUND(AVG(delivery_days)::NUMERIC, 1) AS avg_actual_days,
            ROUND(AVG(delivery_delay_days)::NUMERIC, 1) AS avg_days_vs_estimate
        FROM order_features
        WHERE order_status = 'delivered'
          AND delivery_days IS NOT NULL
        GROUP BY customer_state
        HAVING COUNT(*) >= 100
        ORDER BY avg_days_vs_estimate
    """)

    estimate_accuracy["avg_estimated_days"] = pd.to_numeric(
        estimate_accuracy["avg_estimated_days"],
        errors="coerce"
    )

    estimate_accuracy["avg_actual_days"] = pd.to_numeric(
        estimate_accuracy["avg_actual_days"],
        errors="coerce"
    )

    estimate_accuracy["avg_days_vs_estimate"] = pd.to_numeric(
        estimate_accuracy["avg_days_vs_estimate"],
        errors="coerce"
    )

    fig = px.bar(
        estimate_accuracy,
        x="customer_state",
        y="avg_days_vs_estimate",
        title="Average Days vs Estimated Date by State",
        color="avg_days_vs_estimate"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Same-State vs Cross-State Shipping")

    st.caption(
        "Compare delivery time, delayed share and rating when seller and customer are in different states."
    )

    cross_state = get_data("""
        SELECT
            CASE WHEN c.customer_state = s.seller_state
                 THEN 'Same state' ELSE 'Different state' END AS shipping_type,
            COUNT(*) AS orders,
            ROUND(AVG(o.delivery_days)::NUMERIC, 1) AS avg_delivery_days,
            ROUND(AVG((o.delivery_status = 'delayed')::INT) * 100, 1) AS delayed_pct,
            ROUND(AVG(o.avg_review_score)::NUMERIC, 2) AS avg_review_score
        FROM order_features o
        JOIN (SELECT DISTINCT order_id, seller_id FROM order_items) oi
            ON oi.order_id = o.order_id
        JOIN sellers s ON s.seller_id = oi.seller_id
        JOIN customers c ON c.customer_id = o.customer_id
        WHERE o.order_status = 'delivered'
        GROUP BY 1
    """)

    cross_state["avg_delivery_days"] = pd.to_numeric(
        cross_state["avg_delivery_days"],
        errors="coerce"
    )

    cross_state["delayed_pct"] = pd.to_numeric(
        cross_state["delayed_pct"],
        errors="coerce"
    )

    cross_state["avg_review_score"] = pd.to_numeric(
        cross_state["avg_review_score"],
        errors="coerce"
    )

    st.dataframe(cross_state, use_container_width=True)

    st.subheader("Single-Seller vs Multi-Seller Orders")

    st.caption(
        "Check whether orders fulfilled by several sellers are slower or rated lower."
    )

    multi_seller = get_data("""
        SELECT
            CASE WHEN unique_sellers > 1 THEN 'Multi-seller order'
                 ELSE 'Single-seller order' END AS order_type,
            COUNT(*) AS orders,
            ROUND(AVG(delivery_days)::NUMERIC, 1) AS avg_delivery_days,
            ROUND(AVG((delivery_status = 'delayed')::INT) * 100, 1) AS delayed_pct,
            ROUND(AVG(avg_review_score)::NUMERIC, 2) AS avg_review_score
        FROM order_features
        WHERE order_status = 'delivered'
          AND unique_sellers >= 1
        GROUP BY 1
    """)

    multi_seller["avg_delivery_days"] = pd.to_numeric(
        multi_seller["avg_delivery_days"],
        errors="coerce"
    )

    multi_seller["delayed_pct"] = pd.to_numeric(
        multi_seller["delayed_pct"],
        errors="coerce"
    )

    multi_seller["avg_review_score"] = pd.to_numeric(
        multi_seller["avg_review_score"],
        errors="coerce"
    )

    st.dataframe(multi_seller, use_container_width=True)

    st.subheader("Seller Scorecard (30+ Orders)")

    st.caption(
        "Sellers with a high delayed share and a low rating are candidates for performance review."
    )

    seller_scorecard = get_data("""
        SELECT
            oi.seller_id,
            COUNT(*) AS orders,
            ROUND(AVG((o.delivery_status = 'delayed')::INT) * 100, 1) AS delayed_pct,
            ROUND(AVG(o.avg_review_score)::NUMERIC, 2) AS avg_review_score
        FROM order_features o
        JOIN (SELECT DISTINCT order_id, seller_id FROM order_items) oi
            ON oi.order_id = o.order_id
        WHERE o.order_status = 'delivered'
          AND o.avg_review_score IS NOT NULL
        GROUP BY oi.seller_id
        HAVING COUNT(*) >= 30
        ORDER BY delayed_pct DESC
        LIMIT 50
    """)

    seller_scorecard["delayed_pct"] = pd.to_numeric(
        seller_scorecard["delayed_pct"],
        errors="coerce"
    )

    seller_scorecard["avg_review_score"] = pd.to_numeric(
        seller_scorecard["avg_review_score"],
        errors="coerce"
    )

    fig = px.scatter(
        seller_scorecard,
        x="delayed_pct",
        y="avg_review_score",
        size="orders",
        hover_name="seller_id",
        title="Seller Delay Rate vs Average Review Score"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Seller Revenue Concentration")

    st.caption(
        "A curve rising steeply on the left means a small share of sellers drives most revenue."
    )

    seller_concentration = get_data("""
        WITH seller_rev AS (
            SELECT oi.seller_id, SUM(oi.price) AS revenue
            FROM order_items oi
            JOIN orders o ON o.order_id = oi.order_id
            WHERE o.order_status = 'delivered'
            GROUP BY oi.seller_id
        ),
        ranked AS (
            SELECT
                seller_id,
                revenue,
                ROW_NUMBER() OVER (ORDER BY revenue DESC) AS seller_rank,
                COUNT(*) OVER () AS total_sellers,
                SUM(revenue) OVER () AS total_revenue,
                SUM(revenue) OVER (ORDER BY revenue DESC
                                   ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)
                    AS cumulative_revenue
            FROM seller_rev
        )
        SELECT
            seller_rank,
            ROUND((seller_rank * 100.0 / total_sellers)::NUMERIC, 2) AS seller_percentile,
            ROUND((cumulative_revenue * 100.0 / total_revenue)::NUMERIC, 2) AS cumulative_revenue_pct
        FROM ranked
        ORDER BY seller_rank
    """)

    seller_concentration["seller_percentile"] = pd.to_numeric(
        seller_concentration["seller_percentile"],
        errors="coerce"
    )

    seller_concentration["cumulative_revenue_pct"] = pd.to_numeric(
        seller_concentration["cumulative_revenue_pct"],
        errors="coerce"
    )

    fig = px.line(
        seller_concentration,
        x="seller_percentile",
        y="cumulative_revenue_pct",
        title="Cumulative Revenue % by Seller Percentile"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Cancellation / Unavailability Rate by State")

    st.caption(
        "States or categories with unusually high rates may point to inventory or fulfilment issues."
    )

    cancellation_by_state = get_data("""
        SELECT
            customer_state,
            COUNT(*) AS orders,
            ROUND(AVG((order_status IN ('canceled', 'unavailable'))::INT) * 100, 2)
                AS cancel_or_unavailable_pct
        FROM order_features
        GROUP BY customer_state
        HAVING COUNT(*) >= 100
        ORDER BY cancel_or_unavailable_pct DESC
    """)

    cancellation_by_state["cancel_or_unavailable_pct"] = pd.to_numeric(
        cancellation_by_state["cancel_or_unavailable_pct"],
        errors="coerce"
    )

    fig = px.bar(
        cancellation_by_state,
        x="customer_state",
        y="cancel_or_unavailable_pct",
        title="Cancelled or Unavailable Orders % by State",
        color="cancel_or_unavailable_pct"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Top 20 Categories by Cancellation / Unavailability Rate")

    st.caption(
        "Categories with high rates may have stock or seller reliability problems."
    )

    cancellation_by_category = get_data("""
        SELECT
            COALESCE(ct.product_category_name_english, p.product_category_name)
                AS product_category,
            COUNT(DISTINCT o.order_id) AS orders,
            ROUND(COUNT(DISTINCT CASE WHEN o.order_status IN ('canceled', 'unavailable')
                                      THEN o.order_id END) * 100.0
                  / COUNT(DISTINCT o.order_id), 2) AS cancel_or_unavailable_pct
        FROM orders o
        JOIN order_items oi ON oi.order_id = o.order_id
        JOIN products p ON p.product_id = oi.product_id
        LEFT JOIN product_category_translation ct
            ON ct.product_category_name = p.product_category_name
        GROUP BY 1
        HAVING COUNT(DISTINCT o.order_id) >= 100
        ORDER BY cancel_or_unavailable_pct DESC
        LIMIT 20
    """)

    cancellation_by_category["cancel_or_unavailable_pct"] = pd.to_numeric(
        cancellation_by_category["cancel_or_unavailable_pct"],
        errors="coerce"
    )

    fig = px.bar(
        cancellation_by_category,
        x="cancel_or_unavailable_pct",
        y="product_category",
        orientation="h",
        title="Cancelled or Unavailable Orders % by Category"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Repeat vs New Customers: Share and Spend")

    st.caption(
        "Compare how many customers return and how much more they spend."
    )

    repeat_spend = get_data("""
        SELECT
            customer_type,
            COUNT(*) AS customers,
            ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS pct_customers,
            ROUND(AVG(customer_total_spending)::NUMERIC, 2) AS avg_spend
        FROM customer_features
        GROUP BY customer_type
    """)

    repeat_spend["pct_customers"] = pd.to_numeric(
        repeat_spend["pct_customers"],
        errors="coerce"
    )

    repeat_spend["avg_spend"] = pd.to_numeric(
        repeat_spend["avg_spend"],
        errors="coerce"
    )

    fig = px.bar(
        repeat_spend,
        x="customer_type",
        y="avg_spend",
        title="Average Total Spend by Customer Type"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("RFM Customer Segments")

    st.caption(
        "Recency and monetary use quartiles; frequency is repeat (2+ orders) vs one-time because most customers order once."
    )

    rfm_segments = get_data("""
        WITH base AS (
            SELECT
                customer_unique_id,
                MAX(order_purchase_timestamp) AS last_purchase,
                COUNT(DISTINCT order_id) AS frequency,
                SUM(total_order_value) AS monetary
            FROM order_features
            WHERE order_status = 'delivered'
            GROUP BY customer_unique_id
        ),
        scored AS (
            SELECT *,
                NTILE(4) OVER (ORDER BY last_purchase) AS r,
                NTILE(4) OVER (ORDER BY monetary) AS m,
                CASE WHEN frequency > 1 THEN 2 ELSE 1 END AS f
            FROM base
        )
        SELECT
            CASE
                WHEN r >= 3 AND m >= 3 AND f = 2 THEN 'Champions'
                WHEN r >= 3 AND m >= 3 THEN 'Recent high-value'
                WHEN r <= 2 AND m >= 3 THEN 'At-risk high-value'
                WHEN f = 2 THEN 'Repeat regular'
                ELSE 'One-time regular'
            END AS segment,
            COUNT(*) AS customers,
            ROUND(AVG(monetary)::NUMERIC, 2) AS avg_spend
        FROM scored
        GROUP BY 1
        ORDER BY customers DESC
    """)

    rfm_segments["avg_spend"] = pd.to_numeric(
        rfm_segments["avg_spend"],
        errors="coerce"
    )

    fig = px.bar(
        rfm_segments,
        x="segment",
        y="customers",
        title="Customers by RFM Segment",
        color="avg_spend"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Payment Behaviour")

    st.caption(
        "Compare order volume, average payment value and instalments across payment types."
    )

    payment_behaviour = get_data("""
        SELECT
            payment_type,
            COUNT(DISTINCT order_id) AS orders,
            ROUND(AVG(payment_value)::NUMERIC, 2) AS avg_payment_value,
            ROUND(AVG(payment_installments)::NUMERIC, 2) AS avg_installments
        FROM order_payments
        GROUP BY payment_type
        ORDER BY orders DESC
    """)

    payment_behaviour["avg_payment_value"] = pd.to_numeric(
        payment_behaviour["avg_payment_value"],
        errors="coerce"
    )

    payment_behaviour["avg_installments"] = pd.to_numeric(
        payment_behaviour["avg_installments"],
        errors="coerce"
    )

    fig = px.bar(
        payment_behaviour,
        x="payment_type",
        y="avg_payment_value",
        title="Average Payment Value by Payment Type",
        color="avg_installments"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Freight Burden vs Review Score")

    st.caption(
        "Does a high freight share of the order value go with lower ratings?"
    )

    freight_share = get_data("""
        SELECT
            CASE
                WHEN total_freight_value / NULLIF(total_order_value, 0) < 0.1 THEN '1. Under 10%'
                WHEN total_freight_value / NULLIF(total_order_value, 0) < 0.3 THEN '2. 10-30%'
                ELSE '3. 30% or more'
            END AS freight_share,
            COUNT(*) AS orders,
            ROUND(AVG(avg_review_score)::NUMERIC, 2) AS avg_review_score,
            ROUND(AVG(total_order_value)::NUMERIC, 2) AS avg_order_value
        FROM order_features
        WHERE order_status = 'delivered'
          AND avg_review_score IS NOT NULL
          AND total_order_value > 0
        GROUP BY 1
        ORDER BY 1
    """)

    freight_share["avg_review_score"] = pd.to_numeric(
        freight_share["avg_review_score"],
        errors="coerce"
    )

    freight_share["avg_order_value"] = pd.to_numeric(
        freight_share["avg_order_value"],
        errors="coerce"
    )

    fig = px.bar(
        freight_share,
        x="freight_share",
        y="avg_review_score",
        title="Average Review Score by Freight Share of Order Value",
        color="avg_review_score"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Category Revenue vs Rating vs Delay (100+ Orders)")

    st.caption(
        "High revenue with a low rating or high delay share marks a category worth investigating."
    )

    category_risk = get_data("""
        SELECT
            COALESCE(ct.product_category_name_english, p.product_category_name)
                AS product_category,
            COUNT(DISTINCT o.order_id) AS orders,
            ROUND(SUM(oi.price)::NUMERIC, 2) AS revenue,
            ROUND(AVG(o.avg_review_score)::NUMERIC, 2) AS avg_review_score,
            ROUND(AVG((o.delivery_status = 'delayed')::INT) * 100, 1) AS delayed_pct
        FROM order_features o
        JOIN order_items oi ON oi.order_id = o.order_id
        JOIN products p ON p.product_id = oi.product_id
        LEFT JOIN product_category_translation ct
            ON ct.product_category_name = p.product_category_name
        WHERE o.order_status = 'delivered'
          AND o.avg_review_score IS NOT NULL
        GROUP BY 1
        HAVING COUNT(DISTINCT o.order_id) >= 100
        ORDER BY revenue DESC
        LIMIT 30
    """)

    category_risk["revenue"] = pd.to_numeric(
        category_risk["revenue"],
        errors="coerce"
    )

    category_risk["avg_review_score"] = pd.to_numeric(
        category_risk["avg_review_score"],
        errors="coerce"
    )

    category_risk["delayed_pct"] = pd.to_numeric(
        category_risk["delayed_pct"],
        errors="coerce"
    )

    fig = px.scatter(
        category_risk,
        x="delayed_pct",
        y="avg_review_score",
        size="revenue",
        hover_name="product_category",
        title="Category Delay Rate vs Review Score"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Monthly Delay Rate and Review Score")

    st.caption(
        "Check whether peak-volume months show more late orders and lower ratings."
    )

    monthly_delay_review = get_data("""
        SELECT
            TO_CHAR(order_purchase_timestamp, 'YYYY-MM') AS order_month,
            COUNT(*) AS orders,
            ROUND(AVG((delivery_status = 'delayed')::INT) * 100, 1) AS delayed_pct,
            ROUND(AVG(avg_review_score)::NUMERIC, 2) AS avg_review_score
        FROM order_features
        WHERE order_status = 'delivered'
          AND avg_review_score IS NOT NULL
        GROUP BY 1
        ORDER BY 1
    """)

    monthly_delay_review["delayed_pct"] = pd.to_numeric(
        monthly_delay_review["delayed_pct"],
        errors="coerce"
    )

    monthly_delay_review["avg_review_score"] = pd.to_numeric(
        monthly_delay_review["avg_review_score"],
        errors="coerce"
    )

    fig = px.line(
        monthly_delay_review,
        x="order_month",
        y="avg_review_score",
        markers=True,
        title="Average Review Score by Month"
    )

    st.plotly_chart(fig, use_container_width=True)

# ==========================================
# PAGE 9: BUSINESS INSIGHTS
# ==========================================

elif page == "Business Insights":
    st.title("💡 Business Insights and Recommendations")

    st.caption(
    "Key findings written as Observation, Interpretation and Business "
    "Impact, with recommended actions for each."
    )

    st.markdown("""
    ## 1. Delivery Delay and Customer Satisfaction

    ### `Observation`
    ```
    - Delayed orders tend to receive lower review scores than on-time orders.
    ```
    ### `Interpretation`
    ```
    - Customers associate late delivery with a poorer shopping experience.
    - Delivery reliability may directly influence customer satisfaction.
    ```

    ### `Business Impact`
    ```
    - Reducing delivery delays can improve customer satisfaction, protect
    - seller reputation, and reduce negative reviews.
    ```

    ### `Recommendation`
    ```
    - Monitor delayed orders by seller, category, and customer location.
    - Send proactive delivery-delay notifications.
    - Improve logistics in locations with high delay percentages.
    - Review sellers with repeated late deliveries.
    """)

    st.markdown("""
    ## 2. Product Category and Spending

    ### `Observation`
    ```
    - Average order value differs across product categories.
    ```
    ### `Interpretation`
    ```
    - Some categories naturally generate higher-value purchases than others.
    ```
    ### `Business Impact`
    ```
    - A single pricing or promotion strategy may not work for every category.
    ```
    ### `Recommendation`
    ```
    - Create bundles for high-value categories.
    - Use cross-selling for low-value categories.
    - Maintain stronger inventory planning for high-revenue categories.
    - Investigate low-rating but high-revenue categories.
    """)

    st.markdown("""
    ## 3. Payment Method and Order Status

    ### `Observation`
    ```
    - Payment method is associated with order status.
    ```
    ### `Interpretation`
    ```
    - Some payment methods may be linked to higher cancellation, unavailability, or delivery completion rates.
    ```
    ### `Business Impact`
    ```
    - Payment experience can affect conversion, order completion, and customer retention.
    ```
    ### `Recommendation`
    ```
    - Investigate payment methods with high cancellation rates.
    - Improve checkout reliability and payment-failure messaging.
    - Promote reliable payment methods.
    - Monitor payment failures by location and order value.
    """)

    st.markdown("""
    ## 4. Customer Retention

    ### `Observation`
    ```
    - Most customers place only one order, while fewer customers place
    multiple orders.
    ```
    ### `Interpretation`
    ```
    - Repeat purchasing may be limited, indicating an opportunity to improve
    retention and customer lifetime value.
    ```
    ### `Business Impact`
    ```
    - Increasing repeat purchases can grow revenue without relying only on
    new-customer acquisition.
    ```
    ### Recommendation
    ```
    - Send personalized post-purchase recommendations.
    - Launch loyalty or referral programs.
    - Target high-spending one-time customers.
    - Analyze repeat-customer product preferences.
    """)

    st.markdown("""
    ## 5. Seller Performance

    ### `Observation`
    ```
    - Seller revenue and order counts are unevenly distributed.
    ```
    ### `Interpretation`
    ```
    - A small group of sellers may contribute a large share of total revenue.
    ```
    ### `Business Impact`
    ```
    - Seller concentration creates both revenue opportunity and operational risk.
    ```
    ### `Recommendation`
    ```
    - Support and retain top-performing sellers.
    - Diversify sellers in high-demand categories.
    - Track seller delivery performance and ratings.
    - Set performance thresholds for delivery delays and low ratings.
    """)
    
    st.markdown("""
    ## 6. Location-Based Performance

    ### `Observation`
    ```
    - Revenue, delivery performance, and customer satisfaction differ across
    customer states.
    ```
    ### `Interpretation`
    ```
    - Location may influence demand, delivery time, and customer experience.
    ```
    ### `Business Impact`
    ```
    - A location-specific strategy can improve operational efficiency and
    customer satisfaction.
    ```
    ### `Recommendation`
    ```
    - Identify states with high revenue and high delay percentages.
    - Improve logistics in poorly performing locations.
    - Use regional promotions in high-potential locations.
    - Monitor customer satisfaction by state.
    """)
