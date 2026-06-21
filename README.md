# Multi-Cloud Data Engineering Pipeline: YouTube Trending Analytics

**Live Dashboard:** [Click here to view the interactive Looker Studio Dashboard](https://lookerstudio.google.com/reporting/a546d218-cd6c-42d1-8bdd-98f582155b43)

## 📌 Project Overview

This project builds a scalable, automated data pipeline to analyze YouTube trending video metrics. It extracts raw semi-structured data, transforms it using PySpark, loads it into a cloud data warehouse, and serves the aggregated metrics to a Business Intelligence dashboard.

**📊 Dataset:**

- Source: [Kaggle - Trending YouTube Video Statistics (youtube-new)](https://www.kaggle.com/datasets/datasnaek/youtube-new)

## 🏗️ Architecture

![Project Architecture](architecture.jpeg)

## 📂 Repository Structure

```text
youtube-trending-data-engineering/
│
├── architecture.jpeg                # Visual diagram of the cloud pipeline
├── README.md                        # Project documentation
│
├── aws_scripts/
│   ├── Glue_jobs/
│   │   ├── youtube_csv_cleanser.py          # PySpark script for AWS Glue to clean and normalize raw CSV data
│   │   └── youtube-analytics-builder.py     # PySpark script for AWS Glue to join data and build final reporting tables
│   │
│   └── Lambda_Functions/
│       ├── lambda_function_cleansed_data.py # AWS Lambda trigger to automate processing when new cleansed data arrives
│       └── lambda_function_json2parquet.py  # AWS Lambda function to automatically convert raw JSON reference data into Parquet format
│
├── snowflake_sql/
│   ├── 01_storage_integration.sql   # The IAM bridge and External Stage creation
│   ├── 02_create_databases.sql      # Database and schema initialization
│   └── 03_create_views.sql          # Final views, CTEs, and data aggregations
│
└── streamlit_dashboard/
    ├── app.py                       # Streamlit Python app to query Snowflake and render interactive BI visualizations
    └── requirements.txt             # Python dependencies required to run the Streamlit dashboard
```

## 🛠️ Technology Stack

- **Cloud Provider:** Amazon Web Services (AWS)
- **Data Lake:** AWS S3 (Raw & Clean zones)
- **Data Transformation:** AWS Glue / PySpark / AWS Lambda
- **Data Warehouse:** Snowflake
- **Business Intelligence:** Looker Studio & Streamlit
- **Languages:** Python, SQL

## ⚙️ Step-by-Step Implementation

### 1. Data Ingestion & Storage (AWS S3)

- Ingested raw YouTube trending data (CSV and JSON) into an S3 raw bucket.
- Partitioned data by region for optimized query performance.

### 2. Data Transformation (AWS Glue & PySpark)

- Developed an ETL job using PySpark to clean the raw data.
- Handled schema evolution and converted JSON categorical files into structured data.
- Joined datasets and wrote the final output back to a designated S3 bucket in **Parquet** format to optimize downstream warehousing.

### 3. Data Warehousing (Snowflake)

- Established a secure `STORAGE INTEGRATION` between AWS IAM and Snowflake.
- Created an `EXTERNAL STAGE` to query the S3 Parquet files directly without duplicating storage.
- Developed optimized SQL `VIEWS` using Common Table Expressions (CTEs) and aggregations to bypass BI row limits and map regional partition codes to full country names.

### 4. Data Visualization (Looker Studio & Streamlit)

- Connected Snowflake directly to Looker Studio.
- Built an interactive Looker Studio dashboard featuring global KPIs, regional distribution maps, and categorical bar charts to allow end-users to slice data by country and video category.
- Developed an alternative interactive frontend using Streamlit for programmatic data exploration.

## 💻 How to Run the Streamlit Dashboard Locally

To run the Streamlit application on your local machine, follow these steps:

1. Navigate to the `streamlit_dashboard` directory.
2. Install the required Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Launch the application:
   ```bash
   streamlit run app.py
   ```

## 📚 References & Acknowledgments

This project's architecture and workflow were inspired by the following tutorials:

- [YouTube Data Analysis | END-TO-END DATA ENGINEERING PROJECT (Part 1)](https://youtu.be/yZKJFKu49Dk?si=aLjA5dYxRZbiclDZ)
- [YouTube Data Analysis | END TO END DATA ENGINEERING PROJECT | Part 2](https://youtu.be/qFaaKme5eDE?si=TVHnZbcGSAcI0z5w)
