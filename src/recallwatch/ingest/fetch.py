import httpx
import time
from recallwatch.settings import Settings

FDA_ENFORCEMENT_URL = "https://api.fda.gov/food/enforcement.json" #api endpoint

settings = Settings() #env variables 

def fetch_recalls(limit: int = 200, retries: int = settings.fda_retries, retry_delay : float = settings.fda_retry_delay, timeout = settings.fda_timeout) -> dict:
    for attempt in range(retries): #retry loop for connection errors
        try: 
            response = httpx.get(FDA_ENFORCEMENT_URL, params = {"limit" : limit}, timeout = timeout) #fetching api data
            response.raise_for_status() #raises error response

            return response.json()
        
        except httpx.RequestError: #for network error
            if attempt == retries - 1:
                raise
            time.sleep(retry_delay)
        except httpx.HTTPStatusError as exc: # for specific HTTPStatusError
            status_code = exc.response.status_code

            if status_code != 429 and status_code < 500:
                raise

            if attempt == retries - 1:
                raise

            time.sleep(retry_delay) #Retry delay