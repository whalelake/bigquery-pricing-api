import os

key_file_name = os.environ.get('GCP_CREDENTIALS_FILE', '')
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = os.environ.get("GCP_CREDENTIALS_PATH", key_file_name)

import json
import logging 
import logging.handlers
from datetime import datetime
import pytz

from datetime import datetime 

from fastapi import FastAPI, HTTPException
from google.cloud import bigquery
from pydantic import BaseModel
from typing import List, Dict

from google.cloud import bigquery

app = FastAPI()
bigquery_client = bigquery.Client()

# Configure logging
log_filename = 'api/logs/query_bigquery.log'
os.makedirs(os.path.dirname(log_filename), exist_ok=True)
logger = logging.getLogger('query_bigquery')
logger.setLevel(logging.INFO)
handler = logging.handlers.TimedRotatingFileHandler(log_filename, when='midnight', backupCount=7)
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)


@app.get("/query_bigquery", response_model=Dict[str, List[Dict]])
async def query_bigquery() -> Dict[str, List[Dict]]:
    query = """
        SELECT 
          search_date as searchDate,
          search_time_x as searchTime,
          start_date as startDate,
          end_date as endDate,
          entrpsNm,
          clientId as compCode,
          vhcleNm,
          vhcleNmOrigin as carCode,
          discountPrice,
          flexibleAmount,
          yf as yearFuel,
          prepaid_partner as prepaidPartner,
          TRUNC(revised_flexibleAmount, 0) AS revisedFlexibleAmount
        FROM
          `YOUR_GCP_PROJECT.forecasting.DP_5P_mmq_v3`
        WHERE over25_30 = 1
          AND search_date = CAST(EXTRACT(DATE FROM CURRENT_DATETIME("Asia/Seoul")) AS STRING)
          AND search_time_x = (
            CASE
              WHEN EXTRACT(HOUR FROM CURRENT_DATETIME("Asia/Seoul")) BETWEEN 9 AND 12 THEN '08'
              WHEN EXTRACT(HOUR FROM CURRENT_DATETIME("Asia/Seoul")) BETWEEN 13 AND 16 THEN '12'
              WHEN EXTRACT(HOUR FROM CURRENT_DATETIME("Asia/Seoul")) BETWEEN 17 AND 20 THEN '16'
              WHEN EXTRACT(HOUR FROM CURRENT_DATETIME("Asia/Seoul")) BETWEEN 21 AND 23 THEN '20'
              WHEN EXTRACT(HOUR FROM CURRENT_DATETIME("Asia/Seoul")) BETWEEN 0 AND 8 THEN '23'
              ELSE NULL
            END
          )
        ORDER BY start_date
    """
    
    try:
        # Print the received query
        #print(f"Executing query: {query}")
        logger.info(f"Executing query: {query}")

        # Execute the query
        query_job = bigquery_client.query(query)
        results = query_job.result()
        
        # Convert results to a list of dictionaries
        data = [dict(row.items()) for row in results]

        # Return the result as a dictionary with a "data" key
        return {"data": data}
    
    except Exception as e:
        #print(f"Exception details: {e}")
        logger.error(f"Exception details: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Set the timezone for the logger to Seoul
logging.Formatter.converter = lambda *args: datetime.now(pytz.timezone('Asia/Seoul')).timetuple()