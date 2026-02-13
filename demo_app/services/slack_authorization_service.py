import os
from django.conf import settings

class SlackAuthorizationService:
    @staticmethod
    def is_authorized(slack_user_id: str) -> bool:
        """
        Checks if the given Slack user ID is authorized to execute commands.
        Allowed users are defined in the ALLOWED_SLACK_USERS environment variable/setting.
        """
        allowed_users_str = os.getenv('ALLOWED_SLACK_USERS', '')
        
        print(allowed_users_str, "allowed_users_str")
        # If no allowed users are defined, deny everyone by default for security
        if not allowed_users_str:
            return False
            
        allowed_users = [user_id.strip() for user_id in allowed_users_str.split(',') if user_id.strip()]
        
        return slack_user_id in allowed_users
