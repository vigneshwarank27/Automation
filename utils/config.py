import os
from dotenv import load_dotenv

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), "..", ".env"), override=True)

class Config:
    BASE_URL      = os.getenv("BASE_URL", "https://uat2.runloyal.com/suitepaws/V1_154_20260610_01.html#!/login")
    USERNAME      = os.getenv("USERNAME", "gowtham+test3234@runloyal.com")
    PASSWORD      = os.getenv("PASSWORD", "a12345678")
    BROWSER       = os.getenv("BROWSER", "chromium")
    HEADLESS      = os.getenv("HEADLESS", "false").lower() == "true"
    SLOW_MO       = int(os.getenv("SLOW_MO", "300"))
    TIMEOUT       = 30_000   # ms
    SEARCH_NAME   = "gowtham"
    PET_NAME      = "Buddy"

config = Config()
