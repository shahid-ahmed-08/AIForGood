import snowflake.connector
import os
import sys

def execute_sql_file(cur, file_path):
    print(f"Executing {file_path}...")
    with open(file_path, 'r') as f:
        content = f.read()
        # Basic split by semicolon for multiple commands
        commands = [cmd.strip() for cmd in content.split(';') if cmd.strip()]
        for cmd in commands:
            try:
                cur.execute(cmd)
            except Exception as e:
                print(f"  Warning: {e}")

def get_connection():
    return snowflake.connector.connect(
        user=os.environ.get('SNOWFLAKE_USER'),
        password=os.environ.get('SNOWFLAKE_PASSWORD'),
        account=os.environ.get('SNOWFLAKE_ACCOUNT'),
        warehouse=os.environ.get('SNOWFLAKE_WAREHOUSE'),
        database=os.environ.get('SNOWFLAKE_DATABASE'),
        role=os.environ.get('SNOWFLAKE_ROLE')
    )

def deploy():
    try:
        conn = get_connection()
        cur = conn.cursor()

        # 1. Deploy Schemas (DDL)
        print("\n--- 1. Deploying Schemas ---")
        execute_sql_file(cur, 'snowflake/ddl/bank_schema.sql')
        execute_sql_file(cur, 'snowflake/ddl/government_schema.sql')
        execute_sql_file(cur, 'snowflake/ddl/cleanroom_schema.sql')

        # 2. Create Stages & Formats (seeds/load_data.sql PARTIAL)
        # We need to run the CREATE STAGE commands from load_data.sql first
        # For simplicity, we'll just run explicit SQL here to ensure they exist before PUT
        print("\n--- 2. Creating Stages ---")
        cur.execute("CREATE SCHEMA IF NOT EXISTS BANK_SCHEMA")
        cur.execute("CREATE SCHEMA IF NOT EXISTS GOVERNMENT_SCHEMA")
        cur.execute("CREATE OR REPLACE FILE FORMAT PUBLIC.SHARED_CSV_FORMAT TYPE = 'CSV' SKIP_HEADER = 1 FIELD_OPTIONALLY_ENCLOSED_BY = '\"'")
        cur.execute("CREATE STAGE IF NOT EXISTS BANK_SCHEMA.BANK_UPLOAD_STAGE FILE_FORMAT = PUBLIC.SHARED_CSV_FORMAT")
        cur.execute("CREATE STAGE IF NOT EXISTS GOVERNMENT_SCHEMA.GOV_UPLOAD_STAGE FILE_FORMAT = PUBLIC.SHARED_CSV_FORMAT")

        # 3. Upload Data (PUT)
        print("\n--- 3. Uploading Data (PUT) ---")
        # Bank Data
        bank_csv = os.path.abspath('data/bank/bank_loans_summary.csv').replace('\\', '/')
        print(f"Uploading {bank_csv}...")
        cur.execute(f"PUT file://{bank_csv} @BANK_SCHEMA.BANK_UPLOAD_STAGE AUTO_COMPRESS=FALSE OVERWRITE=TRUE")
        
        # Gov Data
        gov_csv = os.path.abspath('data/government/subsidy_summary.csv').replace('\\', '/')
        print(f"Uploading {gov_csv}...")
        cur.execute(f"PUT file://{gov_csv} @GOVERNMENT_SCHEMA.GOV_UPLOAD_STAGE AUTO_COMPRESS=FALSE OVERWRITE=TRUE")

        # 4. Load Data (COPY INTO)
        print("\n--- 4. Loading Data (COPY INTO) ---")
        cur.execute("""
            COPY INTO BANK_SCHEMA.BANK_LOANS_SUMMARY 
            FROM @BANK_SCHEMA.BANK_UPLOAD_STAGE/bank_loans_summary.csv 
            FILE_FORMAT = (FORMAT_NAME = PUBLIC.SHARED_CSV_FORMAT) 
            ON_ERROR = 'CONTINUE'
        """)
        cur.execute("""
            COPY INTO GOVERNMENT_SCHEMA.SUBSIDY_SUMMARY 
            FROM @GOVERNMENT_SCHEMA.GOV_UPLOAD_STAGE/subsidy_summary.csv 
            FILE_FORMAT = (FORMAT_NAME = PUBLIC.SHARED_CSV_FORMAT) 
            ON_ERROR = 'CONTINUE'
        """)

        # 5. Setup Clean Room (Secure Views/Shares)
        print("\n--- 5. Configuring Clean Room ---")
        execute_sql_file(cur, 'snowflake/clean_room_setup.sql')
        
        # 6. Create Audit Log Table (Required for App)
        print("\n--- 6. Creating Audit Table ---")
        cur.execute("""
            CREATE TABLE IF NOT EXISTS CLEANROOM_SCHEMA.AUDIT_LOGS (
                VIEW_NAME STRING,
                STATUS STRING,
                REASON STRING,
                QUERY_TIMESTAMP TIMESTAMP_NTZ
            )
        """)

        print("\n✅ Deployment Complete!")
        cur.close()
        conn.close()

    except Exception as e:
        print(f"\n❌ Deployment Failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    deploy()
