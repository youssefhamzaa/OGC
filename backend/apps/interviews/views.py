"""
Views for interview simulation module.
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.utils import timezone
from apps.core.permissions import HasModuleAccess
from .models import (
    InterviewTemplate, InterviewSession, Question,
    SessionQuestion, InterviewFeedback, ConversationMessage
)
from .serializers import (
    InterviewTemplateSerializer, InterviewSessionSerializer,
    StartSessionSerializer, CandidateResponseSerializer,
    EndSessionSerializer, ConversationMessageSerializer
)
from .realtime_service import RealTimeInterviewService
from .interview_engine_service import InterviewEngineService


class InterviewSimulatorViewSet(viewsets.ModelViewSet):
    """Real-time Interview Simulation API"""
    permission_classes = [IsAuthenticated, HasModuleAccess]
    module_code = 'interview_simulator'
    serializer_class = InterviewSessionSerializer
    
    def get_queryset(self):
        return InterviewSession.objects.filter(
            tenant=self.request.user.tenant,
            user=self.request.user
        ).order_by('-created_at')
    
    @action(detail=False, methods=['post'], url_path='start')
    def start_session(self, request):
        """
        Start a new interview simulation session
        POST /api/interviews/simulator/start/
        {
            "title": "Software Engineer Interview Practice",
            "job_role": "Senior Software Engineer",
            "company_name": "TechCorp",
            "mode": "simulation"
        }
        """
        serializer = StartSessionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Create session
        session = InterviewSession.objects.create(
            tenant=request.user.tenant,
            user=request.user,
            title=serializer.validated_data['title'],
            job_role=serializer.validated_data.get('job_role', ''),
            company_name=serializer.validated_data.get('company_name', ''),
            mode=serializer.validated_data.get('mode', 'practice'),
            language=serializer.validated_data.get('language', 'en'),
            num_questions=serializer.validated_data.get('num_questions', 10),
            status='pending'
        )
        
        # Use Interview Engine Service (Llama 3.2:3b)
        service = InterviewEngineService(session)
        result = service.start_session()
        
        return Response({
            'session_id': str(session.id),
            'status': 'started',
            'opening_message': result['question'],
            'progress': result.get('progress', '1/10'),
            'session': InterviewSessionSerializer(session).data
        }, status=status.HTTP_201_CREATED)
    
    @action(detail=True, methods=['post'], url_path='respond')
    def respond(self, request, pk=None):
        """
        Submit candidate response and get next question
        POST /api/interviews/simulator/{session_id}/respond/
        {
            "response_text": "I have 5 years of experience...",
            "audio_url": "https://...",
            "timestamp": 45.5
        }
        """
        session = self.get_object()
        
        if session.status != 'in_progress':
            return Response(
                {'error': 'Session is not active'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        serializer = CandidateResponseSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Process response using Interview Engine Service
        service = InterviewEngineService(session)
        result = service.process_answer(
            answer=serializer.validated_data['response_text'],
            audio_url=serializer.validated_data.get('audio_url', ''),
            timestamp=serializer.validated_data.get('timestamp', 0)
        )
        
        # Check if interview is complete
        if result.get('done'):
            return Response({
                'done': True,
                'message': result.get('message', 'Interview completed'),
                'progress': result.get('progress', '10/10')
            })
        
        return Response({
            'next_question': result['next_question'],
            'progress': result.get('progress', '1/10'),
            'done': False
        })
    
    @action(detail=True, methods=['post'], url_path='end')
    def end_session(self, request, pk=None):
        """
        End the interview session and get feedback
        POST /api/interviews/simulator/{session_id}/end/
        """
        session = self.get_object()
        
        if session.status == 'completed':
            return Response(
                {'error': 'Session already completed'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # End session and generate comprehensive report
        service = InterviewEngineService(session)
        result = service.generate_report()
        
        # Refresh session from DB
        session.refresh_from_db()
        
        return Response({
            'session': InterviewSessionSerializer(session).data,
            'report': result.get('report', ''),
            'scores': result.get('scores', {}),
            'strengths': result.get('strengths', []),
            'improvements': result.get('improvements', []),
            'recommendations': result.get('recommendations', [])
        })
    
    @action(detail=True, methods=['get'], url_path='transcript')
    def get_transcript(self, request, pk=None):
        """
        Get full conversation transcript
        GET /api/interviews/simulator/{session_id}/transcript/
        """
        session = self.get_object()
        service = InterviewEngineService(session)
        transcript = service.get_transcript()
        
        return Response({
            'session_id': str(session.id),
            'transcript': transcript,
            'message_count': len(transcript)
        })
    
    @action(detail=True, methods=['get'], url_path='messages')
    def get_messages(self, request, pk=None):
        """
        Get all conversation messages for a session
        GET /api/interviews/simulator/{session_id}/messages/
        """
        session = self.get_object()
        messages = ConversationMessage.objects.filter(
            session=session
        ).order_by('timestamp_seconds')
        
        serializer = ConversationMessageSerializer(messages, many=True)
        return Response({
            'session_id': str(session.id),
            'messages': serializer.data
        })
    
    @action(detail=True, methods=['get'], url_path='summary')
    def get_summary(self, request, pk=None):
        """
        Get interview evaluation summary/report
        GET /api/interviews/simulator/{session_id}/summary/
        Equivalent to backend_app's /summary endpoint
        """
        session = self.get_object()
        service = InterviewEngineService(session)
        result = service.generate_report()
        
        return Response({
            'session_id': str(session.id),
            'report': result.get('report', ''),
            'scores': result.get('scores', {}),
            'status': session.status
        })
    
    @action(detail=False, methods=['get'], url_path='history')
    def get_history(self, request):
        """
        Get user's interview history
        GET /api/interviews/simulator/history/
        """
        sessions = self.get_queryset()
        serializer = self.get_serializer(sessions, many=True)
        
        return Response({
            'count': sessions.count(),
            'sessions': serializer.data
        })
    
    @action(detail=False, methods=['get'], url_path='templates')
    def get_templates(self, request):
        """
        Get available interview templates
        GET /api/interviews/simulator/templates/
        """
        templates = InterviewTemplate.objects.filter(
            is_active=True,
            is_public=True
        )
        
        serializer = InterviewTemplateSerializer(templates, many=True)
        return Response({
            'templates': serializer.data
        })


class InterviewViewSet(viewsets.ReadOnlyModelViewSet):
    """Interview template and session management (legacy)"""
    permission_classes = [IsAuthenticated, HasModuleAccess]
    module_code = 'interviews'  # Require Interview module
    
    def get_queryset(self):
        return InterviewTemplate.objects.filter(tenant=self.request.user.tenant)
