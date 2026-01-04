import snowflake.connector
import os
import sys

def run_setup_sql():
    # Read the SQL file
    sql_file_path = 'snowflake/setup_infrastructure.sql'
    if not os.path.exists(sql_file_path):
        print(f"Error: Could not find {sql_file_path}")
        sys.exit(1)

    with open(sql_file_path, 'r') as f:
        sql_content = f.read()

    # Split into statements (Naive split by semicolon, sufficient for this specific file)
    # Filter out empty lines
    commands = [cmd.strip() for cmd in sql_content.split(';') if cmd.strip()]

    print(f"Connecting to Snowflake as {os.environ.get('SNOWFLAKE_USER')} (Role: {os.environ.get('SNOWFLAKE_ROLE')})...")
    
    try:
        conn = snowflake.connector.connect(
            user=os.environ.get('SNOWFLAKE_USER'),
            password=os.environ.get('SNOWFLAKE_PASSWORD'),
            account=os.environ.get('SNOWFLAKE_ACCOUNT'),
            role=os.environ.get('SNOWFLAKE_ROLE'),  # Must be ACCOUNTADMIN or SECURITYADMIN to start
            warehouse=os.environ.get('SNOWFLAKE_WAREHOUSE') # Optional/Ignored if creating WH
        )
        
        cur = conn.cursor()
        
        print(f"Executing {len(commands)} commands from {sql_file_path}...")
        
        for i, cmd in enumerate(commands):
            print(f"Running command {i+1}...")
            # print(f"DEBUG: {cmd[:50]}...") 
            try:
                cur.execute(cmd)
            except Exception as e:
                print(f"Warning/Error on command {i+1}: {e}")
                # We continue because some 'GRANT's might fail if already exists, etc.
                # But for 'USE ROLE', if it fails, subsequent commands might fail.
                
        print("\nSetup script execution finished.")
        cur.close()
        conn.close()

    except Exception as e:
        print(f"Fatal Connection Error: {e}")
        print("Tip: Ensure you are connecting as ACCOUNTADMIN or SECURITYADMIN to run the setup script.")

if __name__ == "__main__":
    run_setup_sql()
