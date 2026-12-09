from datetime import date
import os
from dotenv import load_dotenv              # [1] function that reads .env
import snowflake.connector

load_dotenv()

FILE = "data/raw_weather_mabalacat.json"

conn = snowflake.connector.connect(          # [2] how you log in to Snowflake
    account=os.getenv("SNOWFLAKE_ACCOUNT"),
    user=os.getenv("SNOWFLAKE_USER"),               # [3] name of the env variable for the user
    private_key_file=os.getenv("SNOWFLAKE_PRIVATE_KEY_PATH"),
    role="PIPELINE_ROLE",                          # [4] least-privilege role, NOT accountadmin
    warehouse="WEATHER_WH",
    database="WEATHER_DB",
    schema="PRACTICE2",                        # [5] practice schema
)
cur = conn.cursor()

# 1. PUT: laptop -> stage
today = date.today().isoformat()
full_path = os.path.abspath(FILE)
cur.execute(f"PUT file://{full_path} @PRACTICE_STAGE/{today}/ AUTO_COMPRESS=FALSE")  # [6] stage name
print(cur.fetchall())      # dati: print("Uploaded:", FILE)

# 2. COPY INTO: stage -> table
cur.execute("""
    COPY INTO PRACTICE_RAW (raw, file_name)       -- [7] target table
    FROM (
        SELECT $1, METADATA$FILENAME                   -- [8] hidden column with the file name
        FROM @practice_stage
    )
""")

for row in cur.fetchall():                    # [9] get ALL the results of COPY
    print(row)

conn.close()