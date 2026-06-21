import streamlit as st
import awswrangler as wr
import pandas as pd
import plotly.express as px
import boto3

# Tell AWS exactly which region your data is in
boto3.setup_default_session(region_name="eu-north-1")

# 1. Page Configuration
st.set_page_config(page_title="YouTube Analytics", page_icon="📺", layout="wide")
st.title("📺 YouTube Trending Videos Dashboard")
st.markdown("An end-to-end Data Engineering pipeline built on AWS (S3, Glue, Lambda, Athena).")

# 2. Fetch Data from AWS Athena
# We use @st.cache_data so the app doesn't query AWS (and cost you money) every time you click a button!
@st.cache_data
def load_data():
    query = """
        SELECT
            category_title,
            partition_0,
            SUM(views) AS total_views,
            SUM(likes) AS total_likes
        FROM db_youtube_analytics.reporting
        GROUP BY category_title, partition_0
        ORDER BY total_views DESC
    """
    
    # awswrangler handles the Athena connection and returns a Pandas DataFrame
    df = wr.athena.read_sql_query(
        sql=query,
        database="db_youtube_analytics",
        ctas_approach=False
    )
    return df

# Load the data
with st.spinner("Fetching data from AWS Athena..."):
    try:
        df = load_data()
        
        # THE FIX: Replace any missing region values (<NA>) with "Unknown"
        # df['region'] = df['region'].fillna("Unknown")
        
    except Exception as e:
        st.error(f"Error connecting to AWS: {e}")
        st.stop()

# 3. Build the Sidebar Filters
st.sidebar.header("Dashboard Filters")
region_list = df['partition_0'].unique().tolist()
selected_region = st.sidebar.selectbox("Select a Region:", ["All"] + region_list)

# Apply the filter
if selected_region != "All":
    filtered_df = df[df['partition_0'] == selected_region]
else:
    # If "All" is selected, group by category across all regions
    filtered_df = df.groupby('category_title', as_index=False).sum()

# 4. Build the Visualizations
col1, col2 = st.columns(2)

with col1:
    st.subheader(f"Top Categories by Views ({selected_region})")
    # Sort the dataframe so the chart looks clean
    chart_df = filtered_df.sort_values(by="total_views", ascending=True).tail(10)
    fig_views = px.bar(
        chart_df,
        x="total_views",
        y="category_title",
        orientation='h',
        color="total_views",
        color_continuous_scale="Reds"
    )
    st.plotly_chart(fig_views, use_container_width=True)

with col2:
    st.subheader(f"Total Likes by Category ({selected_region})")
    fig_likes = px.pie(
        filtered_df,
        values='total_likes',
        names='category_title',
        hole=0.4
    )
    st.plotly_chart(fig_likes, use_container_width=True)


# 5. Show the Raw Data
st.divider()
st.subheader("Raw Analytics Data")
st.dataframe(filtered_df)