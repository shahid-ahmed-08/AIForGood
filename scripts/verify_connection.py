import snowflake.connector
import os
import sys

def verify_connection():
    # Check for missing environment variables first
    required_vars = {
        'SNOWFLAKE_USER': os.environ.get('SNOWFLAKE_USER'),
        'SNOWFLAKE_PASSWORD': os.environ.get('SNOWFLAKE_PASSWORD'),
        'SNOWFLAKE_ACCOUNT': os.environ.get('SNOWFLAKE_ACCOUNT'),
        'SNOWFLAKE_WAREHOUSE': os.environ.get('SNOWFLAKE_WAREHOUSE'),
        'SNOWFLAKE_DATABASE': os.environ.get('SNOWFLAKE_DATABASE'),
        'SNOWFLAKE_ROLE': os.environ.get('SNOWFLAKE_ROLE')
    }

    missing = [key for key, val in required_vars.items() if not val]

    if missing:
        print("Error: The following environment variables are missing or empty:")
        for m in missing:
            print(f"  - {m}")
        print("\nPlease set them in your terminal before running this script.")
        print("Example (PowerShell): $env:SNOWFLAKE_ACCOUNT = 'your_account_identifier'")
        sys.exit(1)

    try:
        print(f"Attempting to connect with User: {required_vars['SNOWFLAKE_USER']} Account: {required_vars['SNOWFLAKE_ACCOUNT']}...")
        
        # Connect using environment variables
        conn = snowflake.connector.connect(
            user=required_vars['SNOWFLAKE_USER'],
            password=required_vars['SNOWFLAKE_PASSWORD'],
            account=required_vars['SNOWFLAKE_ACCOUNT'],
            warehouse=required_vars['SNOWFLAKE_WAREHOUSE'],
            database=required_vars['SNOWFLAKE_DATABASE'],
            role=required_vars['SNOWFLAKE_ROLE']
        )
        
        # Test query
        cur = conn.cursor()
        cur.execute("SELECT 1")
        one = cur.fetchone()[0]
        
        if one == 1:
            print("Connected successfully")
        else:
            print("Connection test failed: Unexpected result")
            
        cur.close()
        conn.close()
        
    except Exception as e:
        print(f"Connection failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    verify_connection()
