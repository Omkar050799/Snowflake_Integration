from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from utility.response import ApiResponse
from utility.utils import MultipleFieldPKModelMixin, CreateRetrieveUpdateViewSet, get_serielizer_error, get_pagination_resp, transform_list
from django.db import transaction


''' services '''
from ..services.slack_authorization_service import SlackAuthorizationService
from ..services.slack_command_service import SlackCommandService
from ..services.snowflake_service import SnowflakeService

''' models '''
from ..models import SlackCommandLog
from ..serializers.slack_command_log_serializer import SlackCommandLogSerializer
# from ..serializers.student_serializer import StudentSerializer

class SlackSnowflakeView(MultipleFieldPKModelMixin, CreateRetrieveUpdateViewSet, ApiResponse):
    """
    API View to handle Slack slash commands for Snowflake operations.
    """
    serializer_class = SlackCommandLogSerializer

    def create(self, request, *args, **kwargs):
        """
        Handle POST request from Slack (mapped to create action).
        """
        sp1 = transaction.savepoint()

        # Data from Slack comes in request.data
        slack_user_id = request.data.get('user_id')
        slack_username = request.data.get('user_name')
        text = request.data.get('text')
        
        print("slack_user_id", slack_user_id)
        print("slack_username", slack_username)
        print("text", text)
        # 1. Authorization
        if not SlackAuthorizationService.is_authorized(slack_user_id):
            return Response({
                "response_type": "ephemeral",
                "text": "Unauthorized: You do not have permission to execute this command."
            })

        try:
            # 2. Parse Command
            parsed_command = SlackCommandService.parse_command(text)
            operation = parsed_command.get('operation')
            username = parsed_command.get('username')
            
            result = {}
            
            # 3. Execute Operation
            if operation == 'onboard_user':
                role = parsed_command.get('role')
                # Execute Create User
                result = SnowflakeService.create_user(username, role)
                
            elif operation == 'reset_password':
                # Execute Reset Password
                result = SnowflakeService.reset_password(username)
            
            # 4. Log Result
            log_status = 'SUCCESS' if result.get('success') else 'FAILED'
            
            # Log Sanitization: Ensure strictly clean message is logged.
            # result['message'] is guaranteed clean (no password) from SnowflakeService.
            # result['temporary_password'] is explicitly excluded from logs.
            log_message = result.get('message') if result.get('success') else result.get('error')
            
            # Create log entry using serializer (optional but good practice in DRF)
            log_data = {
                'slack_user_id': slack_user_id,
                'slack_username': slack_username,
                'command': text,
                'operation': operation,
                'status': log_status,
                'message': log_message
            }
            # We can use the model directly or serializer. wrapping in serializer for consistency if needed, 
            # but for logging, direct create is often simpler. 
            # However, to satisfy the ViewSet "create" expectation, usually we validate input. 
            # Since Slack input format != Model format 1:1, we'll just do manual creation.
            
            SlackCommandLog.objects.create(**log_data)
            
            # 5. Return Response
            if result.get('success'):
                response_text = result.get('message')
                if 'temporary_password' in result:
                    response_text += f" Temporary password: {result['temporary_password']}"
                
                # Default to in_channel, but use ephemeral for sensitive operations
                response_type = "in_channel"
                if operation in ['onboard_user', 'reset_password']:
                    response_type = "ephemeral"

                return Response({
                    "response_type": response_type,
                    "text": response_text
                })
            else:
                return Response({
                    "response_type": "ephemeral",
                    "text": f"Operation failed: {result.get('error')}"
                })

        except ValueError as e:
             return Response({
                "response_type": "ephemeral",
                "text": f"Invalid command format: {str(e)}"
            })
        except Exception as e:
            return Response({
                "response_type": "ephemeral",
                "text": f"An unexpected error occurred: {str(e)}"
            })
