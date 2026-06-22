# context_manager.py
import json
from datetime import datetime


class ContextManager:
    def __init__(self):
        self.contexts = {}

    def get_context(self, user_id):
        if user_id not in self.contexts:
            self.contexts[user_id] = {
                'topic': None,
                'history': [],
                'intent_history': [],
                'user_info': {},
                'last_question': None
            }
        return self.contexts[user_id]

    def update_context(self, user_id, intent, text):
        context = self.get_context(user_id)
        context['history'].append({
            'text': text,
            'intent': intent,
            'time': datetime.now().isoformat()
        })

        if len(context['history']) > 20:
            context['history'] = context['history'][-20:]

        if intent in ['diagnostics', 'hdd_replacement', 'os_install']:
            context['topic'] = 'computer_problem'
        elif intent in ['hello', 'bye']:
            context['topic'] = 'greeting'
        elif intent in ['small_talk']:
            context['topic'] = 'casual'

    def get_conversation_history(self, user_id):
        context = self.get_context(user_id)
        return context['history']

    def get_topic(self, user_id):
        context = self.get_context(user_id)
        return context['topic']