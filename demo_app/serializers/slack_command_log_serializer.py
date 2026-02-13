from rest_framework import serializers
from ..models import SlackCommandLog

class SlackCommandLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = SlackCommandLog
        fields = ['slack_user_id', 'slack_username', 'command', 'operation', 'status', 'message']
        read_only_fields = ['operation', 'status', 'message'] # These are determined by the logic, not directly input
