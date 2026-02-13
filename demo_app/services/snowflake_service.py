import secrets
import logging
from snowflake.connector.errors import ProgrammingError, DatabaseError
from utility.snowflake_helper import execute_query

# Configure logger
logger = logging.getLogger(__name__)

class SnowflakeService:
    @staticmethod
    def create_user(username: str, role: str) -> dict:
        """
        Creates a new user in Snowflake and grants a role.
        """
        try:
            temp_password = secrets.token_urlsafe(10)
            
            # Create User (transaction-like step 1)
            create_user_query = f"CREATE USER {username} PASSWORD='{temp_password}' MUST_CHANGE_PASSWORD=TRUE"
            
            # We don't log the query here as it contains the password
            logger.info(f"Attempting to create Snowflake user: {username}")
            
            # Execute CREATE USER separately
            execute_query(create_user_query, raise_exception=True)

        except ProgrammingError as e:
            error_msg = str(e)
            logger.error(f"Snowflake ProgrammingError during user creation for {username}: {error_msg}")
            
            print(error_msg, "error_msg")
            if "already exists" in error_msg:
                return {"success": False, "error": "User already exists."}
            else:
                 # Re-raise other creation errors to act as a hard failure
                raise e
        except Exception as e:
            logger.exception(f"Unexpected error creating user {username}")
            return {
                "success": False,
                "error": "An unexpected error occurred during user creation."
            }

        # Only if CREATE USER succeeds, execute GRANT ROLE (transaction-like step 2)
        try:
            # Grant Role
            grant_role_query = f"GRANT ROLE {role} TO USER {username}"
            logger.info(f"Attempting to grant role {role} to user {username}")
            execute_query(grant_role_query, raise_exception=True)
            
            return {
                "success": True,
                "temporary_password": temp_password,
                "message": f"User {username} created successfully."
            }

        except ProgrammingError as e:
            error_msg = str(e)
            logger.error(f"Snowflake ProgrammingError during role grant for {username}: {error_msg}")
            
            # Provide specific context that user was created but role failed
            if "does not exist" in error_msg:
                 return {"success": False, "error": f"User created, but role '{role}' does not exist."}
            else:
                 return {"success": False, "error": f"User created, but failed to grant role: {error_msg.splitlines()[0]}"}

        except Exception as e:
            logger.exception(f"Unexpected error during role grant for {username}")
            return {
                "success": False,
                "error": "User created, but an unexpected error occurred during role assignment."
            }

    @staticmethod
    def reset_password(username: str) -> dict:
        """
        Resets the password for a Snowflake user.
        """
        try:
            temp_password = secrets.token_urlsafe(10)
            
            # Reset Password
            alter_user_query = f"ALTER USER {username} SET PASSWORD='{temp_password}' MUST_CHANGE_PASSWORD=TRUE"
            
            logger.info(f"Attempting to reset password for Snowflake user: {username}")
            execute_query(alter_user_query, raise_exception=True)
            
            return {
                "success": True,
                "temporary_password": temp_password,
                "message": f"Password for {username} reset successfully."
            }

        except ProgrammingError as e:
            error_msg = str(e)
            logger.error(f"Snowflake ProgrammingError during password reset for {username}: {error_msg}")
            
            if "does not exist" in error_msg:
                return {"success": False, "error": f"User '{username}' does not exist."}
            else:
                return {"success": False, "error": "Snowflake error: " + error_msg.split('\n')[0]}

        except Exception as e:
            logger.exception(f"Unexpected error resetting password for {username}")
            return {
                "success": False,
                "error": "An unexpected error occurred."
            }
