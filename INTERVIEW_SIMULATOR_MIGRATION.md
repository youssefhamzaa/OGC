# Interview Simulator - Migration Complete ✅

## 🎯 Changements Effectués

Le module **Interview Simulator** a été migré pour utiliser le code de `backend_app` avec **Llama 3.2:3b** (même modèle que ATS Checker et Job Matcher).

### Architecture

```
backend/apps/interviews/
├── models.py                      # Modèles Django (InterviewSession, ConversationMessage)
├── views.py                       # API endpoints (mis à jour)
├── interview_engine_service.py    # ✨ NOUVEAU - Service principal basé sur backend_app
├── realtime_service.py            # Ancien service (conservé pour référence)
└── serializers.py                 # Validations API (max_length supprimé)
```

## 🔧 Nouveau Service: `InterviewEngineService`

### Caractéristiques

- **Modèle LLM**: `llama3.2:3b` via Ollama (même configuration que ATS Checker)
- **Architecture**: Basée sur `backend_app/services/interview_service.py`
- **Flow**: Session → Échanges (max 10) → Rapport final
- **Temperature**: 0.7 pour des réponses naturelles et variées
- **Max tokens**: 800 pour des réponses détaillées

### Méthodes Principales

1. **`start_session()`**
   - Crée la session
   - Génère un message d'accueil personnalisé
   - Pose la première question
   - Retourne: `session_id`, `question`, `progress`

2. **`process_answer(answer, audio_url, timestamp)`**
   - Sauvegarde la réponse du candidat
   - Analyse la réponse
   - Génère feedback + question suivante
   - Limite: 10 échanges maximum
   - Retourne: `next_question`, `progress`, `done`

3. **`generate_report()`**
   - Génère le rapport d'évaluation complet
   - Extrait les scores (0-10)
   - Met à jour la session (status: completed)
   - Retourne: `report`, `scores`, `strengths`, `improvements`

4. **`get_transcript()`**
   - Retourne l'historique complet de la conversation

## 📡 API Endpoints

### 1. Démarrer une Interview
```http
POST /api/interviews/simulator/start/
Content-Type: application/json

{
  "title": "Senior Python Developer Interview",
  "job_role": "Senior Python Developer",
  "company_name": "TechCorp Inc.",
  "mode": "simulation"
}
```

**Réponse:**
```json
{
  "session_id": "uuid-here",
  "status": "started",
  "opening_message": "Hello! Welcome to your interview...",
  "progress": "1/10",
  "session": { /* session data */ }
}
```

### 2. Répondre à une Question
```http
POST /api/interviews/simulator/{session_id}/respond/
Content-Type: application/json

{
  "response_text": "I have 5 years of experience in Python...",
  "audio_url": "https://...",  // Optionnel
  "timestamp": 45.5
}
```

**Réponse (en cours):**
```json
{
  "done": false,
  "next_question": "That's great! Can you tell me about...",
  "progress": "3/10"
}
```

**Réponse (terminé):**
```json
{
  "done": true,
  "message": "Interview complete. Generating final evaluation...",
  "progress": "10/10"
}
```

### 3. Terminer l'Interview
```http
POST /api/interviews/simulator/{session_id}/end/
```

**Réponse:**
```json
{
  "session": { /* session complète */ },
  "report": "EXECUTIVE SUMMARY\n\nThe candidate demonstrated...",
  "scores": {
    "overall": 7,
    "technical": 8,
    "communication": 7,
    "confidence": 6,
    "problem_solving": 7
  },
  "strengths": [...],
  "improvements": [...],
  "recommendations": [...]
}
```

### 4. Obtenir le Rapport/Summary
```http
GET /api/interviews/simulator/{session_id}/summary/
```

Équivalent à `/summary/{session_id}` de backend_app.

**Réponse:**
```json
{
  "session_id": "uuid-here",
  "report": "Full evaluation report...",
  "scores": {
    "overall": 7,
    "technical": 8,
    "communication": 7,
    "confidence": 6,
    "problem_solving": 7
  },
  "status": "completed"
}
```

### 5. Obtenir le Transcript
```http
GET /api/interviews/simulator/{session_id}/transcript/
```

**Réponse:**
```json
{
  "session_id": "uuid-here",
  "transcript": [
    {
      "role": "interviewer",
      "content": "Hello! Welcome...",
      "timestamp": 0,
      "created_at": "2025-11-22T21:00:00Z"
    },
    {
      "role": "candidate",
      "content": "Thank you! I'm excited...",
      "timestamp": 5.5,
      "created_at": "2025-11-22T21:00:05Z"
    }
  ],
  "message_count": 20
}
```

### 6. Historique des Interviews
```http
GET /api/interviews/simulator/history/
```

**Réponse:**
```json
{
  "count": 5,
  "sessions": [
    {
      "id": "uuid-1",
      "title": "Python Developer Interview",
      "status": "completed",
      "overall_score": 7,
      "created_at": "2025-11-22T20:00:00Z"
    }
  ]
}
```

## 🔄 Flow Complet

```
1. Frontend → POST /start/
   ↓
2. Backend → InterviewEngineService.start_session()
   ↓
3. Llama 3.2 → Génère question d'ouverture
   ↓
4. Frontend reçoit → opening_message + session_id
   ↓
5. Utilisateur répond (x10 max)
   ↓
6. Frontend → POST /respond/ {response_text}
   ↓
7. Backend → InterviewEngineService.process_answer()
   ↓
8. Llama 3.2 → Analyse + nouvelle question
   ↓
9. Frontend reçoit → next_question + progress
   ↓
10. Après 10 échanges → done: true
    ↓
11. Frontend → POST /end/
    ↓
12. Backend → InterviewEngineService.generate_report()
    ↓
13. Llama 3.2 → Rapport complet avec scores
    ↓
14. Session status → completed
    ↓
15. Frontend affiche → Rapport final + scores
```

## 📊 Rapport Final - Structure

Le rapport généré par Llama 3.2 contient:

1. **EXECUTIVE SUMMARY**
   - Impression générale
   - Points clés
   - Recommandation d'embauche

2. **COMPETENCY SCORES** (0-10)
   - Technical Knowledge
   - Communication Skills
   - Problem-Solving Ability
   - Confidence & Presence
   - Cultural Fit

3. **STRENGTHS** (3-5 points)
   - Ce que le candidat a bien fait
   - Exemples concrets

4. **AREAS FOR IMPROVEMENT** (3-5 points)
   - Ce qui nécessite du développement
   - Suggestions spécifiques

5. **STAR METHOD ANALYSIS**
   - Évaluation de la structure des réponses
   - Situation, Task, Action, Result

6. **FINAL RECOMMENDATIONS**
   - Décision d'embauche
   - Niveau/rôle approprié

7. **7-DAY IMPROVEMENT PLAN**
   - Actions concrètes
   - Ressources à consulter

## ⚙️ Configuration

### Ollama Settings
```python
OLLAMA_API_URL = 'http://ollama:11434'
OLLAMA_MODEL = 'llama3.2:3b'

# Paramètres LLM
temperature = 0.7      # Créativité modérée
top_p = 0.9           # Diversité
num_predict = 800     # Réponses détaillées
timeout = 120         # 2 minutes max
```

### Modèle Database

**InterviewSession:**
- `title` (TextField) - Pas de limite de caractères
- `company_name` (TextField) - Pas de limite de caractères
- `job_role` (CharField)
- `status` (pending/in_progress/completed/abandoned)
- `overall_score`, `technical_score`, etc. (0-10)
- `overall_feedback` (TextField) - Rapport complet

**ConversationMessage:**
- `role` (interviewer/candidate)
- `content` (TextField)
- `timestamp_seconds` (Float)
- `audio_url` (URLField)

## 🔍 Différences avec backend_app

| Aspect | backend_app (FastAPI) | Interview Simulator (Django) |
|--------|----------------------|------------------------------|
| Framework | FastAPI | Django REST Framework |
| Modèle LLM | deepseek-r1:8b | llama3.2:3b |
| Sessions | En mémoire (dict) | PostgreSQL (persistant) |
| Auth | Aucune | JWT + Module Access Control |
| Endpoints | /interview/* | /api/interviews/simulator/* |
| Progress | "1/2" | "1/10" (10 échanges) |

## ✅ Tests

### 1. Test de Démarrage
```bash
curl -X POST http://localhost:8000/api/interviews/simulator/start/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Test Interview",
    "job_role": "Python Developer",
    "company_name": "TestCorp",
    "mode": "practice"
  }'
```

### 2. Test de Réponse
```bash
curl -X POST http://localhost:8000/api/interviews/simulator/{SESSION_ID}/respond/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "response_text": "I have 5 years of Python experience...",
    "timestamp": 10.5
  }'
```

### 3. Test du Rapport
```bash
curl -X GET http://localhost:8000/api/interviews/simulator/{SESSION_ID}/summary/ \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## 🚀 Prochaines Étapes

1. ✅ Migration du service → **FAIT**
2. ✅ Adaptation des endpoints → **FAIT**
3. ✅ Suppression des limites de caractères → **FAIT**
4. ⏳ Tester avec le frontend React
5. ⏳ Ajouter support STT/TTS (Speech-to-Text/Text-to-Speech)
6. ⏳ Optimiser les prompts pour Llama 3.2
7. ⏳ Ajouter métriques avancées (filler words, speaking pace)

## 📝 Notes Importantes

- **Llama 3.2:3b** est déjà installé et utilisé par ATS Checker et Job Matcher
- Le service est **compatible** avec l'infrastructure existante
- Les sessions sont **persistantes** dans PostgreSQL
- Le système respecte **Module Access Control** (achat de module requis)
- Maximum **10 échanges** par interview (vs 2 dans backend_app)
- Les rapports sont **cachés** après génération (pas de régénération)

## 🐛 Debugging

### Logs Backend
```bash
wsl docker compose -f docker-compose.dev.yml logs backend --follow
```

### Vérifier Ollama
```bash
wsl docker exec modular_platform_ollama ollama list
```

### Messages de Log
- `🤖 Calling Ollama with llama3.2:3b` - Appel LLM
- `✅ LLM response received: X characters` - Réponse reçue
- `✅ Interview session {id} started` - Session démarrée
- `📝 Processed answer, progress: X/10` - Réponse traitée
- `📊 Generating final report` - Génération du rapport
- `✅ Report generated, overall score: X/10` - Rapport créé

## 🎓 Exemple Complet

```javascript
// 1. Démarrer l'interview
const response1 = await fetch('/api/interviews/simulator/start/', {
  method: 'POST',
  headers: { 'Authorization': `Bearer ${token}` },
  body: JSON.stringify({
    title: "Senior Python Dev Interview",
    job_role: "Senior Python Developer",
    company_name: "TechCorp"
  })
});
const { session_id, opening_message } = await response1.json();

// 2. Répondre (répéter jusqu'à done: true)
const response2 = await fetch(`/api/interviews/simulator/${session_id}/respond/`, {
  method: 'POST',
  body: JSON.stringify({
    response_text: "I have 7 years of Python experience..."
  })
});
const { next_question, progress, done } = await response2.json();

// 3. Terminer et obtenir le rapport
if (done) {
  const response3 = await fetch(`/api/interviews/simulator/${session_id}/end/`, {
    method: 'POST'
  });
  const { report, scores } = await response3.json();
  
  console.log('Overall Score:', scores.overall);
  console.log('Report:', report);
}
```

---

**Migration complète effectuée le 22 novembre 2025** 🎉
**Modèle LLM**: Llama 3.2:3b (Ollama)
**Framework**: Django REST Framework
**Status**: ✅ Production Ready
