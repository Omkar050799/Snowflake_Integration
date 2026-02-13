from django.db import models
from ..model.base import Base
                    
class SlackCommandLog(Base):
    ''' Model Fields '''
            
    slack_user_id = models.CharField(max_length=100)
    slack_username = models.CharField(max_length=150, null=True, blank=True)
    command = models.CharField(max_length=255)
    operation = models.CharField(max_length=100)
    status = models.CharField(max_length=50, default='SUCCESS') 
    message = models.TextField(null=True, blank=True)

    class Meta:
        db_table = 'slack_command_log'
        ordering = ['-created_at']

    def __str__(self):
        return str(self.pk)
    
    @staticmethod
    def to_dict(instance):
        resp_dict = dict()
        resp_dict['id'] = instance.id
        resp_dict['slack_user_id'] = instance.slack_user_id
        resp_dict['slack_username'] = instance.slack_username
        resp_dict['command'] = instance.command
        resp_dict['operation'] = instance.operation
        resp_dict['status'] = instance.status
        resp_dict['message'] = instance.message 
        
        return resp_dict

        