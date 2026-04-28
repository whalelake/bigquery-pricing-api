import os

key_file_name = os.environ.get('GCP_CREDENTIALS_FILE', '')
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = os.environ.get("GCP_CREDENTIALS_PATH", key_file_name)

import json 
import logging 
import logging.handlers
from datetime import datetime
import pytz

from datetime import datetime 

from fastapi import FastAPI, HTTPException, Request
from google.cloud import bigquery
from pydantic import BaseModel
from typing import List, Dict

from google.cloud import bigquery

app = FastAPI()
bigquery_client = bigquery.Client()

# Configure logging
log_filename = 'logs/dp_mmq4_5p_query.log'
os.makedirs(os.path.dirname(log_filename), exist_ok=True)
logger = logging.getLogger('dp_mmq4_5p_query')
logger.setLevel(logging.INFO)
handler = logging.handlers.TimedRotatingFileHandler(log_filename, when='midnight', backupCount=20)
formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
handler.setFormatter(formatter)
logger.addHandler(handler)


@app.get("/dp_mmq4_5p_query", response_model=Dict[str, List[Dict]])
async def dp_mmq4_5p_query(request: Request) -> Dict[str, List[Dict]]:
    client_ip = request.client.host
    logger.info(f"Received request from IP: {client_ip}")
    query = """
      WITH MaxSearchDate AS (
        SELECT 
          MAX(search_date) AS maxSearchDate
        FROM
          `YOUR_GCP_PROJECT.forecasting.DP_5P_mmq_v4_wn`
        WHERE over25_30 = 1
      ), MaxSearchTimeX AS (
        SELECT
          MAX(search_time_x) AS maxSearchTimeX
        FROM
          `YOUR_GCP_PROJECT.forecasting.DP_5P_mmq_v4_wn`
        CROSS JOIN MaxSearchDate
        WHERE over25_30 = 1
          AND search_date = MaxSearchDate.maxSearchDate
      )

      SELECT DISTINCT
        search_date AS searchDate,
        search_time_x AS searchTime,
        start_date AS startDate,
        end_date AS endDate,
        entrpsNm,
        clientId AS compCode,
        vhcleNm,
        code AS carCode,
        discountPrice,
        flexibleAmount,
        yf AS yearFuel,
        partner_type AS partnerType,
        TRUNC(revised_flexibleAmount_cho, 0) AS revisedFlexibleAmountCho,
        TRUNC(revised_flexibleAmount_hal, 0) AS revisedFlexibleAmountHal,
        TRUNC(revised_flexibleAmount_jeong, 0) AS revisedFlexibleAmountJeong
      FROM
        `YOUR_GCP_PROJECT.forecasting.DP_5P_mmq_v4_wn`, MaxSearchDate, MaxSearchTimeX
      WHERE over25_30 = 1
        AND search_date = MaxSearchDate.maxSearchDate
        AND search_time_x = MaxSearchTimex.maxSearchTimeX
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
        
        # Prepare the response data
        response_data = {"data" : data}
        
        # Log the response status and data
        logger.info(f"Response status :200 OK,{response_data}")
        
        print('success!')
        return response_data
      
    except Exception as e:
        #print(f"Exception details: {e}")
        logger.error(f"Exception details: {e}")
        
        #prepare the error response
        error_response = {"detail":str(e)}
        
        # log the error response status and data
        logger.error(f"Response status: 500, data: {error_response}")
        
        # Raise the error as an HTTPExeption
        raise HTTPException(status_code=500, detail=str(e))

# Set the timezone for the logger to Seoul
logging.Formatter.converter = lambda *args: datetime.now(pytz.timezone('Asia/Seoul')).timetuple()  

## 컨테이너 stop / rm 명령어
#docker ps
#docker stop <container id>
#docker rm <container id>

## 컨테이너 이미지 rm 명령어
#docker images
#docker rmi <image_id>

## 컨테이너 이미지 build / run 명령어
#docker build -t dp_mmq4_5p:<date_time> .
#docker run -d -v "$(pwd)/logs:/app_mmq4_5p/logs" -p 8001:81 --restart=always dp_mmq4_5p:<date_time>