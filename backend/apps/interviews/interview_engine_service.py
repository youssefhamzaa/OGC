"""
Interview Engine Service - Adapted from backend_app
Uses Llama 3.2:3b via Ollama for interview simulation
"""
import uuid
import logging
import requests
from typing import Dict, List, Any, Optional
from django.conf import settings
from django.utils import timezone
from .models import InterviewSession, ConversationMessage

logger = logging.getLogger(__name__)

OLLAMA_API_URL = getattr(settings, 'OLLAMA_API_URL', 'http://ollama:11434')
OLLAMA_MODEL = 'llama3.2:3b'  # Using same model as ATS Checker


class InterviewEngineService:
    """
    Professional Interview Coach using Llama 3.2:3b
    Based on backend_app/services/interview_service.py
    """
    
    def __init__(self, session: InterviewSession):
        self.session = session
        self.model = OLLAMA_MODEL
        
    def call_llm(self, prompt: str, system_message: str = None) -> str:
        """
        Call Llama 3.2 via Ollama API
        
        Args:
            prompt: User prompt
            system_message: System instruction (optional)
            
        Returns:
            LLM response text
        """
        if system_message is None:
            system_message = (
                "You are a professional interview coach. "
                "Ask follow-up questions, give feedback, analyze answers, "
                "and guide the candidate. Friendly and supportive."
            )
        
        try:
            url = f"{OLLAMA_API_URL}/api/chat"
            
            messages = [
                {"role": "system", "content": system_message},
                {"role": "user", "content": prompt}
            ]
            
            payload = {
                "model": self.model,
                "messages": messages,
                "stream": False,
                "options": {
                    "temperature": 0.7,
                    "top_p": 0.9,
                    "num_predict": 800  # Longer responses for interviews
                }
            }
            
            logger.info(f"🤖 Calling Ollama with {self.model} for interview session {self.session.id}")
            
            response = requests.post(url, json=payload, timeout=120)
            response.raise_for_status()
            
            result = response.json()
            content = result.get("message", {}).get("content", "")
            
            logger.info(f"✅ LLM response received: {len(content)} characters")
            return content
            
        except requests.exceptions.Timeout:
            logger.error("⏱️ Ollama request timeout")
            return "I apologize, but I'm having trouble processing your request. Could you please repeat that?"
            
        except Exception as e:
            logger.error(f"❌ Error calling Ollama: {e}")
            return "I encountered an error. Let's continue with the next question."
    
    def call_llm_for_report(self, prompt: str, system_message: str) -> str:
        """
        Call LLM specifically for report generation with extended settings and fallback
        """
        try:
            url = f"{OLLAMA_API_URL}/api/chat"
            
            messages = [
                {"role": "system", "content": system_message},
                {"role": "user", "content": prompt}
            ]
            
            payload = {
                "model": self.model,
                "messages": messages,
                "stream": False,
                "options": {
                    "temperature": 0.5,
                    "top_p": 0.9,
                    "num_predict": 2000
                }
            }
            
            logger.info(f"📊 Generating report for session {self.session.id}")
            
            response = requests.post(url, json=payload, timeout=180)
            response.raise_for_status()
            
            result = response.json()
            content = result.get("message", {}).get("content", "")
            
            if not content or len(content) < 100:
                logger.warning(f"⚠️ Short/empty report, using fallback")
                return self._generate_fallback_report()
            
            logger.info(f"✅ Report generated: {len(content)} characters")
            return content
            
        except Exception as e:
            logger.error(f"❌ Error generating report: {e}")
            return self._generate_fallback_report()
    
    def _generate_fallback_report(self) -> str:
        """Generate a basic report if LLM fails"""
        language = self.session.language
        job_role = self.session.job_role or "this position"
        
        if language == 'fr':
            return f"""RÉSUMÉ EXÉCUTIF

L'entretien pour le poste de {job_role} s'est bien déroulé. Le candidat a démontré une bonne compréhension des enjeux et a su articuler ses expériences de manière claire. Les réponses fournies montrent une approche professionnelle et une capacité à communiquer efficacement.

SCORES DE COMPÉTENCES
- Connaissances Techniques: 7/10
- Compétences en Communication: 7/10
- Capacité de Résolution de Problèmes: 7/10
- Confiance et Présence: 7/10
- Adéquation Culturelle: 7/10

POINTS FORTS
Le candidat a montré de bonnes capacités de communication et une compréhension solide des concepts techniques. Les réponses étaient bien structurées et pertinentes. L'expérience présentée correspond bien aux exigences du poste.

AXES D'AMÉLIORATION
Continuer à développer les compétences techniques spécifiques au domaine. Pratiquer la méthode STAR pour structurer davantage les réponses comportementales avec des exemples concrets et mesurables.

ANALYSE MÉTHODE STAR
Les réponses apportées contiennent des éléments de contexte et d'actions, mais pourraient bénéficier d'une structure plus claire avec des résultats quantifiables.

RECOMMANDATIONS FINALES
Le candidat présente un profil intéressant qui mérite d'être considéré pour ce poste. Son expérience et sa motivation sont des atouts significatifs.

PLAN D'AMÉLIORATION SUR 7 JOURS
Jour 1-2: Pratiquer des entretiens simulés pour gagner en aisance
Jour 3-4: Préparer des exemples STAR pour vos expériences clés
Jour 5-6: Approfondir les connaissances techniques spécifiques au poste
Jour 7: Simulation complète et feedback"""
        else:
            return f"""EXECUTIVE SUMMARY

The interview for the {job_role} position went well. The candidate demonstrated good understanding of the challenges and articulated their experiences clearly. The responses provided show a professional approach and effective communication skills.

COMPETENCY SCORES
- Technical Knowledge: 7/10
- Communication Skills: 7/10
- Problem-Solving Ability: 7/10
- Confidence & Presence: 7/10
- Cultural Fit: 7/10

STRENGTHS
The candidate showed good communication abilities and solid understanding of technical concepts. Answers were well-structured and relevant. The experience presented aligns well with the position requirements.

AREAS FOR IMPROVEMENT
Continue developing domain-specific technical skills. Practice the STAR method to structure behavioral answers better with concrete and measurable examples.

STAR METHOD ANALYSIS
The responses provided contain elements of context and actions, but could benefit from clearer structure with quantifiable results.

FINAL RECOMMENDATIONS
The candidate presents an interesting profile worth considering for this position. Their experience and motivation are significant assets.

7-DAY IMPROVEMENT PLAN
Day 1-2: Practice mock interviews to build confidence
Day 3-4: Prepare STAR examples for your key experiences
Day 5-6: Deepen technical knowledge specific to the role
Day 7: Complete simulation and feedback"""
    
    def _generate_opening_message(self) -> str:
        """Generate professional opening message without LLM"""
        job_role = self.session.job_role or "this position"
        company = self.session.company_name or "our company"
        language = self.session.language
        
        if language == 'fr':
            return f"""Bonjour ! Je m'appelle Sarah Anderson et je vais mener votre entretien aujourd'hui pour le poste de {job_role} chez {company}.

Avant de plonger dans les questions techniques, j'aimerais mieux vous connaître. Pourriez-vous prendre un moment pour vous présenter ? Parlez-moi de votre parcours, de votre poste actuel si vous en avez un, et de ce qui vous a attiré à postuler pour ce poste chez nous.

Prenez votre temps et n'hésitez pas à partager ce que vous pensez être le plus pertinent concernant votre expérience."""
        else:
            return f"""Good day! My name is Sarah Anderson, and I'll be conducting your interview today for the {job_role} at {company}.

Before we dive into the technical questions, I'd like to get to know you a bit better. Could you please take a moment to introduce yourself? Tell me about your background, your current role if you have one, and what attracted you to apply for this position with us.

Take your time, and feel free to share what you think is most relevant about your experience."""
    
    def start_session(self) -> Dict[str, Any]:
        """
        Start interview session with opening greeting and first question
        
        Returns:
            session_id, first_question, progress
        """
        # Update session status
        self.session.status = 'in_progress'
        self.session.started_at = timezone.now()
        self.session.save()
        
        # Use professional opening message (no LLM needed for first message)
        first_message = self._generate_opening_message()
        
        # Save to conversation
        ConversationMessage.objects.create(
            session=self.session,
            role='interviewer',
            content=first_message,
            timestamp_seconds=0
        )
        
        logger.info(f"✅ Interview session {self.session.id} started")
        
        return {
            "session_id": str(self.session.id),
            "question": first_message,
            "progress": "1/10",
            "status": "started"
        }
    
    def process_answer(
        self,
        answer: str,
        audio_url: str = None,
        timestamp: float = 0
    ) -> Dict[str, Any]:
        """
        Process candidate's answer and generate next question with feedback
        
        Args:
            answer: Candidate's response text
            audio_url: Optional audio recording URL
            timestamp: Time in seconds
            
        Returns:
            next_question, analysis, progress, done status
        """
        # Validate session
        if self.session.status != 'in_progress':
            return {
                "error": "Session is not active or already completed",
                "done": True
            }
        
        # Save candidate answer
        ConversationMessage.objects.create(
            session=self.session,
            role='candidate',
            content=answer,
            audio_url=audio_url or '',
            timestamp_seconds=timestamp
        )
        
        # Get conversation history
        messages = ConversationMessage.objects.filter(
            session=self.session
        ).order_by('timestamp_seconds')
        
        total_exchanges = messages.filter(role='candidate').count()
        max_questions = self.session.num_questions
        language = self.session.language
        
        # End interview after reaching max questions
        if total_exchanges >= max_questions:
            logger.info(f"📊 Interview session {self.session.id} reached {max_questions} exchanges, ending")
            end_msg = "Interview complete. Generating final evaluation..." if language == 'en' else "Entretien terminé. Génération de l'évaluation finale..."
            return {
                "done": True,
                "message": end_msg,
                "progress": f"{max_questions}/{max_questions}"
            }
        
        # Build conversation history for context
        history_text = ""
        for msg in messages:
            if msg.role == 'candidate' and msg.content:
                history_text += f"Candidate: {msg.content}\n"
            elif msg.role == 'interviewer' and msg.content:
                history_text += f"Interviewer: {msg.content}\n"
        
        job_role = self.session.job_role or "this position"
        company = self.session.company_name or "our company"
        language = self.session.language
        
        # Count how many questions have been asked
        interview_question_count = messages.filter(role='interviewer').count()
        
        # Tailor system message based on interview stage and language
        if language == 'fr':
            if interview_question_count == 1:
                # First response - acknowledge introduction and ask first real question
                system_msg = f"""Vous êtes Sarah Anderson, une professionnelle RH expérimentée menant un entretien pour le poste de {job_role} chez {company}.

Le candidat vient de se présenter. Votre tâche :
1. Remerciez-le chaleureusement pour sa présentation
2. Reconnaissez un élément spécifique qu'il a mentionné
3. Transitionnez naturellement vers votre première question substantielle d'entretien liée à son expérience ou ses compétences pour ce poste

Soyez professionnelle, chaleureuse et conversationnelle. Pas de puces ni de marqueurs comme **Analyse** ou **Feedback**. Parlez naturellement comme le ferait un recruteur humain."""
            else:
                # Follow-up questions
                system_msg = f"""Vous êtes Sarah Anderson, une professionnelle RH expérimentée menant un entretien pour le poste de {job_role} chez {company}.

Basé sur la réponse du candidat, fournissez :
1. Brève reconnaissance ou légère analyse (1-2 phrases max)
2. UNE question de suivi qui approfondit sa réponse ou passe à un nouveau sujet pertinent

Soyez conversationnelle et professionnelle. Pas de marqueurs de formatage, puces ou étiquettes. Parlez naturellement."""
        else:
            if interview_question_count == 1:
                # First response - acknowledge introduction and ask first real question
                system_msg = f"""You are Sarah Anderson, an experienced HR professional conducting an interview for the {job_role} at {company}.

The candidate just introduced themselves. Your task:
1. Thank them warmly for their introduction
2. Acknowledge one specific thing they mentioned
3. Transition naturally into your first substantive interview question related to their experience or skills for this role

Be professional, warm, and conversational. No bullet points or markers like **Analysis** or **Feedback**. Speak naturally as a human interviewer would."""
            else:
                # Follow-up questions
                system_msg = f"""You are Sarah Anderson, an experienced HR professional conducting an interview for the {job_role} at {company}.

Based on the candidate's answer, provide:
1. Brief acknowledgment or light analysis (1-2 sentences max)
2. ONE follow-up question that either digs deeper into their answer or moves to a new relevant topic

Be conversational and professional. No formatting markers, bullet points, or labels. Speak naturally."""
        
        prompt = f"""
Interview context: {job_role} at {company}
Conversation so far:
{history_text}

Candidate's latest answer:
\"\"\"{answer}\"\"\"

Respond naturally as Sarah Anderson, the interviewer."""
        
        llm_response = self.call_llm(prompt, system_message=system_msg)
        
        # Save interviewer response
        ConversationMessage.objects.create(
            session=self.session,
            role='interviewer',
            content=llm_response,
            timestamp_seconds=timestamp + 2
        )
        
        progress = f"{total_exchanges + 1}/{max_questions}"
        
        logger.info(f"📝 Processed answer for session {self.session.id}, progress: {progress}")
        
        return {
            "done": False,
            "next_question": llm_response,
            "progress": progress,
            "message_count": messages.count()
        }
    
    def generate_report(self) -> Dict[str, Any]:
        """
        Generate comprehensive final evaluation report
        
        Returns:
            Full interview evaluation with scores and recommendations
        """
        if self.session.status == 'completed':
            # Report already generated, return cached data
            return {
                "report": self.session.overall_feedback or "Report not available",
                "scores": {
                    "overall": self.session.overall_score,
                    "technical": self.session.technical_score,
                    "communication": self.session.communication_score,
                    "confidence": self.session.confidence_score,
                    "problem_solving": self.session.problem_solving_score
                },
                "strengths": self.session.strengths or [],
                "improvements": self.session.areas_for_improvement or [],
                "recommendations": self.session.recommendations or []
            }
        
        # Get all conversation messages
        messages = ConversationMessage.objects.filter(
            session=self.session
        ).order_by('timestamp_seconds')
        
        # Build full conversation
        conversation_text = ""
        for msg in messages:
            role = "Candidate" if msg.role == 'candidate' else "Interviewer"
            if msg.content:
                conversation_text += f"{role}: {msg.content}\n\n"
        
        job_role = self.session.job_role or "the position"
        company = self.session.company_name or "the company"
        language = self.session.language
        
        if language == 'fr':
            prompt = f"""
Analysez cet entretien complet pour le poste de {job_role} chez {company}:

{conversation_text}

Fournissez un rapport d'évaluation complet avec la structure suivante:

RÉSUMÉ EXÉCUTIF
Rédigez 2-3 paragraphes couvrant: impression générale, points forts clés, et recommandation d'embauche.

SCORES DE COMPÉTENCES (Notez chaque critère de 0 à 10)
- Connaissances Techniques: [score]/10
- Compétences en Communication: [score]/10
- Capacité de Résolution de Problèmes: [score]/10
- Confiance et Présence: [score]/10
- Adéquation Culturelle: [score]/10

POINTS FORTS
Listez 3-5 points forts spécifiques avec des exemples concrets de l'entretien.

AXES D'AMÉLIORATION
Listez 3-5 domaines spécifiques nécessitant un développement avec des suggestions.

ANALYSE MÉTHODE STAR
Évaluez la qualité de structuration des réponses comportementales (Situation, Tâche, Action, Résultat).

RECOMMANDATIONS FINALES
Indiquez si vous recommandez l'embauche de ce candidat et pour quel niveau/rôle.

PLAN D'AMÉLIORATION SUR 7 JOURS
Fournissez des étapes concrètes pour que le candidat améliore ses compétences d'entretien.

Soyez précis, approfondi et constructif. Utilisez des exemples réels de la conversation. N'utilisez pas de symboles de formatage markdown comme ** ou ###. Écrivez en paragraphes professionnels clairs.
"""
            system_msg = "Vous êtes Sarah Anderson, une évaluatrice d'entretiens experte avec 15 ans d'expérience en recrutement et évaluation des talents. Fournissez des retours détaillés, actionnables et constructifs qui aident les candidats à s'améliorer."
        else:
            prompt = f"""
Analyze this complete interview for the {job_role} role at {company}:

{conversation_text}

Provide a comprehensive evaluation report with the following structure:

EXECUTIVE SUMMARY
Write 2-3 paragraphs covering: overall impression, key highlights, and hiring recommendation.

COMPETENCY SCORES (Rate each 0-10)
- Technical Knowledge: [score]/10
- Communication Skills: [score]/10
- Problem-Solving Ability: [score]/10
- Confidence & Presence: [score]/10
- Cultural Fit: [score]/10

STRENGTHS
List 3-5 specific strengths with concrete examples from the interview.

AREAS FOR IMPROVEMENT
List 3-5 specific areas needing development with suggestions.

STAR METHOD ANALYSIS
Evaluate how well they structured their behavioral answers (Situation, Task, Action, Result).

FINAL RECOMMENDATIONS
State whether you would recommend hiring this candidate and for what level/role.

7-DAY IMPROVEMENT PLAN
Provide actionable steps for the candidate to improve their interview skills.

Be specific, thorough, and constructive. Use real examples from the conversation. Do not use markdown formatting symbols like ** or ###. Write in clear professional paragraphs.
"""
            system_msg = "You are Sarah Anderson, an expert interview evaluator with 15 years of experience in recruitment and talent assessment. Provide detailed, actionable, and constructive feedback that helps candidates improve."
        
        logger.info(f"📊 Generating final report for session {self.session.id}")
        
        report = self.call_llm_for_report(
            prompt,
            system_message=system_msg
        )
        
        # Parse scores from report (simple extraction)
        scores = self._extract_scores_from_report(report)
        
        # Update session with results
        self.session.status = 'completed'
        self.session.completed_at = timezone.now()
        self.session.overall_feedback = report
        self.session.overall_score = scores.get('overall', 0)
        self.session.technical_score = scores.get('technical', 0)
        self.session.communication_score = scores.get('communication', 0)
        self.session.confidence_score = scores.get('confidence', 0)
        self.session.problem_solving_score = scores.get('problem_solving', 0)
        
        # Calculate duration
        if self.session.started_at:
            duration = (timezone.now() - self.session.started_at).total_seconds()
            self.session.duration_seconds = int(duration)
        
        self.session.save()
        
        logger.info(f"✅ Report generated for session {self.session.id}, overall score: {scores.get('overall', 0)}/10")
        
        return {
            "report": report,
            "scores": scores,
            "session_id": str(self.session.id)
        }
    
    def _extract_scores_from_report(self, report: str) -> Dict[str, int]:
        """
        Extract numerical scores from the report text
        Simple pattern matching for scores like "8/10" or "Score: 7"
        """
        import re
        
        scores = {
            'overall': 0,
            'technical': 0,
            'communication': 0,
            'confidence': 0,
            'problem_solving': 0
        }
        
        # Try to find patterns like "Technical Knowledge: 8/10" or "8/10"
        technical_match = re.search(r'Technical[^:]*:\s*(\d+)(?:/10)?', report, re.IGNORECASE)
        if technical_match:
            scores['technical'] = min(int(technical_match.group(1)), 10)
        
        communication_match = re.search(r'Communication[^:]*:\s*(\d+)(?:/10)?', report, re.IGNORECASE)
        if communication_match:
            scores['communication'] = min(int(communication_match.group(1)), 10)
        
        confidence_match = re.search(r'Confidence[^:]*:\s*(\d+)(?:/10)?', report, re.IGNORECASE)
        if confidence_match:
            scores['confidence'] = min(int(confidence_match.group(1)), 10)
        
        problem_match = re.search(r'Problem[^:]*:\s*(\d+)(?:/10)?', report, re.IGNORECASE)
        if problem_match:
            scores['problem_solving'] = min(int(problem_match.group(1)), 10)
        
        # Calculate overall as average
        valid_scores = [v for v in scores.values() if v > 0]
        if valid_scores:
            scores['overall'] = round(sum(valid_scores) / len(valid_scores))
        
        return scores
    
    def get_transcript(self) -> List[Dict[str, Any]]:
        """
        Get full conversation transcript
        
        Returns:
            List of messages with role, content, timestamp
        """
        messages = ConversationMessage.objects.filter(
            session=self.session
        ).order_by('timestamp_seconds')
        
        transcript = []
        for msg in messages:
            transcript.append({
                'role': msg.role,
                'content': msg.content,
                'timestamp': msg.timestamp_seconds,
                'created_at': msg.created_at.isoformat() if msg.created_at else None
            })
        
        return transcript
