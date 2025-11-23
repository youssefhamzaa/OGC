# Interview Simulator - Langue et Nombre de Questions

## 🎯 Nouvelles Fonctionnalités

### 1. Choix de la Langue
L'utilisateur peut maintenant choisir la langue de l'entretien :
- **English (EN)** : Entretien en anglais
- **Français (FR)** : Entretien en français

### 2. Nombre de Questions Personnalisable
L'utilisateur peut choisir le nombre de questions pour l'entretien :
- 3 questions (rapide)
- 5 questions (court)
- 7 questions (moyen)
- 10 questions (standard - par défaut)
- 15 questions (approfondi)
- 20 questions (complet)

## 🔧 Modifications Techniques

### Backend

#### 1. Modèle `InterviewSession` (models.py)
```python
language = models.CharField(max_length=2, default='en')  # 'en' or 'fr'
num_questions = models.IntegerField(default=10)  # Number of questions in interview
```

#### 2. Serializer `StartSessionSerializer` (serializers.py)
```python
language = serializers.ChoiceField(choices=['en', 'fr'], default='en')
num_questions = serializers.IntegerField(default=10, min_value=3, max_value=20)
```

#### 3. Service `InterviewEngineService` (interview_engine_service.py)

**Message d'ouverture bilingue** :
- EN : "Good day! My name is Sarah Anderson..."
- FR : "Bonjour ! Je m'appelle Sarah Anderson..."

**Prompts système adaptés à la langue** :
- Prompts en français si `language='fr'`
- Prompts en anglais si `language='en'`

**Fin d'entretien dynamique** :
- Se termine après `num_questions` échanges (au lieu de 10 fixe)
- Message de fin adapté à la langue

#### 4. Views (views.py)
```python
session = InterviewSession.objects.create(
    ...
    language=serializer.validated_data.get('language', 'en'),
    num_questions=serializer.validated_data.get('num_questions', 10),
    ...
)
```

### Frontend

#### 1. Interface TypeScript (interviewSimulatorService.ts)
```typescript
export interface StartSessionRequest {
  title: string
  job_role: string
  company_name?: string
  mode?: 'practice' | 'simulation'
  language?: 'en' | 'fr'
  num_questions?: number
}
```

#### 2. Composant React (InterviewSimulatorPage.tsx)

**Nouveaux states** :
```typescript
const [language, setLanguage] = useState<'en' | 'fr'>('en')
const [numQuestions, setNumQuestions] = useState(10)
```

**Formulaire de démarrage** :
- Dropdown "Interview Language" : English / Français
- Dropdown "Number of Questions" : 3 / 5 / 7 / 10 / 15 / 20

**Speech Recognition adapté** :
```typescript
recognitionRef.current.lang = language === 'fr' ? 'fr-FR' : 'en-US'
```

**Speech Synthesis adapté** :
- Voix française si `language='fr'`
- Voix anglaise si `language='en'`

### Migration Base de Données

**Migration 0006** :
```bash
python manage.py makemigrations interviews
python manage.py migrate interviews
```

Ajoute les colonnes `language` et `num_questions` à la table `interview_sessions`.

## 📝 Utilisation

### 1. Démarrer un Entretien

1. Entrer le **Job Role** (requis)
2. Entrer le **Company Name** (optionnel)
3. Choisir la **Interview Language** :
   - English (par défaut)
   - Français
4. Choisir le **Number of Questions** :
   - 3, 5, 7, 10 (par défaut), 15, ou 20
5. Cliquer sur "Start Interview"

### 2. Déroulement de l'Entretien

**Message d'ouverture** :
- **EN** : "Good day! My name is Sarah Anderson, and I'll be conducting your interview today..."
- **FR** : "Bonjour ! Je m'appelle Sarah Anderson et je vais mener votre entretien aujourd'hui..."

**Questions** :
- Toutes les questions sont posées dans la langue choisie
- Le LLM (Llama 3.2:3b) répond dans la même langue
- Les prompts système sont adaptés à la langue

**Progression** :
- Affichée comme "X/Y" où Y = num_questions choisi
- L'entretien se termine automatiquement après Y échanges

### 3. Fin d'Entretien

**Message de fin** :
- **EN** : "Interview complete. Generating final evaluation..."
- **FR** : "Entretien terminé. Génération de l'évaluation finale..."

**Rapport** :
- Généré dans la langue de l'entretien
- Scores sur 10 pour chaque critère
- Recommandations et plan d'amélioration

## 🎤 Speech Recognition & Synthesis

### Speech Recognition
- **EN** : `lang='en-US'`
- **FR** : `lang='fr-FR'`

### Speech Synthesis
- **EN** : Voix anglaises (Google, Microsoft, Samantha)
- **FR** : Voix françaises (Google French, Microsoft French)

## 🧪 Tests

### Test 1 : Entretien en Anglais (10 questions)
```
Language: English
Num Questions: 10
Expected: All messages in English, ends after 10 exchanges
```

### Test 2 : Entretien en Français (5 questions)
```
Language: Français
Num Questions: 5
Expected: All messages in French, ends after 5 exchanges
```

### Test 3 : Entretien Court (3 questions)
```
Language: English
Num Questions: 3
Expected: Quick interview, 3 questions only
```

### Test 4 : Entretien Approfondi (20 questions)
```
Language: Français
Num Questions: 20
Expected: Long interview in French, 20 questions
```

## 🔄 Compatibilité

- **Base de données** : PostgreSQL avec nouvelles colonnes
- **LLM** : Llama 3.2:3b supporte anglais et français
- **Navigateurs** : Chrome, Edge, Firefox (speech recognition Chrome/Edge seulement)
- **Migrations** : Appliquées automatiquement sur les sessions existantes (defaults: language='en', num_questions=10)

## 📌 Points Importants

1. **Cohérence de langue** : Le LLM répond toujours dans la langue choisie grâce aux prompts système bilingues
2. **Validation** : `num_questions` validé entre 3 et 20 (min_value=3, max_value=20)
3. **Defaults** : Anglais et 10 questions par défaut pour rétrocompatibilité
4. **Speech** : Voix adaptées automatiquement selon la langue choisie
5. **Progress** : Affichage dynamique "X/num_questions" au lieu de "X/10" fixe

## 🚀 Déploiement

1. ✅ Migration base de données appliquée
2. ✅ Backend redémarré avec nouveaux champs
3. ✅ Frontend recompilé avec nouvelles interfaces
4. ✅ Tests manuels à effectuer

**Prêt à tester !** 🎉
