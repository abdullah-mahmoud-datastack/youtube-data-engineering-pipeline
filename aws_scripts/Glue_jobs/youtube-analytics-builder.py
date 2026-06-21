import sys
from awsglue.transforms import *
from awsglue.utils import getResolvedOptions
from awsglue.context import GlueContext
from awsglue.job import Job
from awsglue.dynamicframe import DynamicFrame
from pyspark.context import SparkContext
from pyspark.sql.functions import col
from pyspark.sql.types import LongType

# Initialize Glue Context
args = getResolvedOptions(sys.argv, ['JOB_NAME'])
sc = SparkContext.getOrCreate()
glueContext = GlueContext(sc)
spark = glueContext.spark_session
job = Job(glueContext)
job.init(args['JOB_NAME'], args)

# 1. Read the Cleansed CSV Data directly using Spark SQL (preserves partition columns)
video_df = spark.sql("SELECT * FROM db_youtube_cleansed.cleansed_statistics")

# 2. Read the Cleansed JSON Data directly using Spark SQL
category_df = spark.sql("SELECT * FROM db_youtube_cleansed.cleansed_statistics_reference_data")

# 3. Clean and Cast the Category ID for a Safe Join
category_df = category_df.withColumn("id", col("id").cast(LongType()))

# 4. Perform the Inner Join
joined_df = video_df.join(
    category_df,
    video_df.category_id == category_df.id,
    "inner"
)

# 5. Clean up the final DataFrame
final_df = joined_df.drop("id").withColumnRenamed("snippet_title", "category_title")

# 6. Convert back to DynamicFrame and Load to Analytics Bucket
final_dyf = DynamicFrame.fromDF(final_df, glueContext, "final_dyf")

TARGET_PATH = "s3://<BUCKET_NAME>/youtube/reporting/" # Write Your Amazon s3 Bucket in <BUCKET_NAME>

glueContext.write_dynamic_frame.from_options(
    frame=final_dyf,
    connection_type="s3",
    connection_options={
        "path": TARGET_PATH,
        # Partitioning by both region and category makes dashboard filters lightning fast
        "partitionKeys": ["category_id"]
    },
    format="glueparquet"
)


job.commit()
