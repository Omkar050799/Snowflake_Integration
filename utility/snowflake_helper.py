import snowflake.connector
from django.conf import settings

def get_snowflake_connection():
    """
    Establishes a connection to Snowflake using settings.
    """
    config = settings.SNOWFLAKE_CONFIG
    # validate config
    if not all(config.values()):
        return None
    
    print("config", config)
    ctx = snowflake.connector.connect(
        user=config['user'],
        password=config['password'],
        account=config['account'],
        warehouse=config['warehouse'],
        database=config['database'],
        schema=config['schema']
    )
    return ctx

def execute_query(query, params=None, raise_exception=False):
    """
    Executes a query on Snowflake and returns the result.
    """
    conn = get_snowflake_connection()
    if not conn:
        if raise_exception:
            raise Exception("Failed to connect to Snowflake")
        return None
    
    try:
        cs = conn.cursor()
        if params:
            cs.execute(query, params)
        else:
            cs.execute(query)
        
        result = cs.fetchall()
        return result
    except Exception as e:
        print(f"Snowflake Error: {str(e)}")
        if raise_exception:
            raise e
        return None
    finally:
        if conn:
            conn.close()
