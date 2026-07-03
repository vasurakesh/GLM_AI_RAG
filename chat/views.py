# chat/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views import View
from django.http import HttpResponse
from ai_agent.services.agent_service import AgentService
from .models import Conversation, ChatMessage

class ChatListView(LoginRequiredMixin, View):
    """Renders the main 3-column chat interface."""
    def get(self, request):
        conversations = Conversation.objects.filter(user=request.user, is_deleted=False).order_by('-updated_at')
        return render(request, 'chat/chat_window.html', {
            'conversations': conversations,
            'active_conversation': None
        })

class ChatConversationView(LoginRequiredMixin, View):
    """Loads a specific conversation into the 3-column interface."""
    def get(self, request, pk):
        # Ensure the user owns this conversation
        conv = get_object_or_404(Conversation, pk=pk, user=request.user, is_deleted=False)
        conversations = Conversation.objects.filter(user=request.user, is_deleted=False).order_by('-updated_at')
        messages = conv.messages.filter(is_deleted=False).order_by('created_at')
        
        return render(request, 'chat/chat_window.html', {
            'conversations': conversations,
            'active_conversation': conv,
            'messages': messages
        })

class CreateConversationView(LoginRequiredMixin, View):
    """Creates a new chat and redirects to it."""
    def get(self, request):
        conv = Conversation.objects.create(title="New Chat", user=request.user)
        return redirect('chat_conversation', pk=conv.id)

class SendMessageView(LoginRequiredMixin, View):
    """HTMX Endpoint: Processes user message and returns the AI response as HTML."""
    def post(self, request, pk):
        conv = get_object_or_404(Conversation, pk=pk, user=request.user)
        user_text = request.POST.get('message', '').strip()
        
        if not user_text:
            return HttpResponse("")
            
        # Update conversation title based on first message
        if conv.title == "New Chat":
            conv.title = user_text[:50] + ("..." if len(user_text) > 50 else "")
            conv.save()

        # 1. Run the Agent (RAG + LLM)
        agent = AgentService()
        result = agent.process_user_message(
            conversation_id=str(conv.id),
            user_text=user_text,
            user=request.user
        )

        # 2. Get the newly created AI message from DB to render
        ai_message = conv.messages.filter(
            role=ChatMessage.MessageRole.ASSISTANT, 
            is_deleted=False
        ).last()
        
        # Format timings for display
        timings = result.get('timings', {})
        timing_str = f"Vector: {timings.get('vector_search_time_ms', 0)}ms | LLM: {timings.get('llm_generation_time_ms', 0)}ms"
        
        return render(request, 'chat/partials/chat_message.html', {
            'msg': ai_message,
            'sources': result.get('sources', {}),
            'timings': timing_str,
            'model': result.get('model_used', 'Unknown')
        })