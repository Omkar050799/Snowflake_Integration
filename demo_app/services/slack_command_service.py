class SlackCommandService:
    @staticmethod
    def parse_command(text: str) -> dict:
        """
        Parses the Slack command text into a structured dictionary.
        
        Supported commands:
        - onboard_user <username> <role>
        - reset_password <username>
        
        Raises ValueError if the command format is invalid.
        """
        import re
        
        if not text:
             raise ValueError("Empty command")

        parts = text.strip().split()
        if not parts:
            raise ValueError("Empty command")

        command = parts[0].lower()

        # Validation regex: Only letters, numbers, and underscores
        validation_regex = r'^[a-zA-Z0-9_]+$'

        if command == "onboard_user":
            if len(parts) != 3:
                raise ValueError("Invalid format for onboard_user. Expected: onboard_user <username> <role>")
            
            username = parts[1]
            role = parts[2]
            
            if not re.match(validation_regex, username):
                 raise ValueError("Invalid username format. Only letters, numbers, and underscores are allowed.")
            
            if not re.match(validation_regex, role):
                 raise ValueError("Invalid role format. Only letters, numbers, and underscores are allowed.")

            return {
                "operation": "onboard_user",
                "username": username,
                "role": role
            }

        elif command == "reset_password":
            if len(parts) != 2:
                raise ValueError("Invalid format for reset_password. Expected: reset_password <username>")
            
            username = parts[1]
            
            if not re.match(validation_regex, username):
                 raise ValueError("Invalid username format. Only letters, numbers, and underscores are allowed.")

            return {
                "operation": "reset_password",
                "username": username
            }

        else:
            raise ValueError(f"Unknown command: {command}")
