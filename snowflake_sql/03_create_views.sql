CREATE OR REPLACE VIEW reporting_view AS
-- STEP 1: Pull the raw data and clean the broken partition column
WITH cleaned_data AS (
  SELECT 
    $1:video_id::VARCHAR AS video_id,
    $1:title::VARCHAR AS title,
    $1:channel_title::VARCHAR AS channel_title,
    $1:category_title::VARCHAR AS category_title,
    
    -- THE MAGIC FIX: Take 'region==gb', remove the 'region==' text, and make it uppercase ('GB')
    UPPER(REPLACE(REPLACE($1:partition_0::VARCHAR, 'region==', ''), 'region=', '')) AS clean_region_code,
    
    $1:views::NUMBER AS views,
    $1:likes::NUMBER AS likes,
    $1:dislikes::NUMBER AS dislikes,
    $1:comment_count::NUMBER AS comment_count
  FROM @my_s3_stage
)

-- STEP 2: Translate the clean code and aggregate the numbers
SELECT 
  video_id,
  title,
  channel_title,
  category_title,
  
  -- The Region Translator
  CASE clean_region_code
    WHEN 'US' THEN 'United States'
    WHEN 'GB' THEN 'United Kingdom'
    WHEN 'CA' THEN 'Canada'
    WHEN 'DE' THEN 'Germany'
    WHEN 'FR' THEN 'France'
    WHEN 'RU' THEN 'Russia'
    WHEN 'BR' THEN 'Brazil'
    WHEN 'MX' THEN 'Mexico'
    WHEN 'KR' THEN 'South Korea'
    WHEN 'JP' THEN 'Japan'
    WHEN 'IN' THEN 'India'
    ELSE clean_region_code 
  END AS country_name,

  MAX(views) AS views,
  MAX(likes) AS likes,
  MAX(dislikes) AS dislikes,
  MAX(comment_count) AS comment_count
FROM cleaned_data
GROUP BY 
  video_id,
  title,
  channel_title,
  category_title,
  clean_region_code;


SELECT * FROM YOUTUBE_ANALYTICS.PUBLIC.reporting_view;