# 🚀 Advanced ATS Checker - Guide d'utilisation

## Vue d'ensemble

Le module **ATS Checker** a été considérablement amélioré avec un système d'analyse avancé basé sur **Llama 3.1** (modèle d'IA local via Ollama).

### Nouvelles fonctionnalités

#### 📊 10 Métriques de notation détaillées

1. **Contacts** (25 pts × 4 canaux)
   - Email professionnel
   - Numéro de téléphone
   - LinkedIn
   - GitHub/Portfolio

2. **Structure des sections** (95 pts max)
   - Détection automatique des sections
   - Vérification des sections essentielles ATS :
     - Experience
     - Education
     - Skills
     - Summary/Profile
   - Identification des sections manquantes

3. **Mots-clés** (100 pts)
   - Compétences techniques (Python, React, Docker, etc.)
   - Soft skills (Leadership, Communication, etc.)
   - Mots-clés du domaine

4. **Verbes d'action** (90 pts)
   - Détection des verbes orientés résultats
   - Exemples : Développé, Mis en place, Optimisé, Amélioré

5. **Impact mesurable** (95 pts)
   - Extraction automatique des résultats chiffrés
   - Exemples avec pourcentages, montants, volumes
   - **Anti-hallucination** : copie exacte du texte du CV, pas de reformulation

6. **Stack technique** (100 pts)
   - Backend (Python, Java, Node.js, etc.)
   - Frontend (React, Vue, Angular, etc.)
   - Data (SQL, MongoDB, Spark, etc.)
   - Cloud/DevOps (AWS, Docker, Kubernetes, etc.)

7. **Grammaire & ton** (90 pts)
   - Analyse de la longueur des phrases
   - Détection des problèmes courants
   - Vérification du ton professionnel

8. **Structure & lisibilité** (85 pts)
   - Utilisation de listes à puces
   - Cohérence des dates
   - Détection des tableaux (pénalité ATS)

9. **Longueur du CV** (95 pts)
   - Analyse du nombre de mots
   - Recommandations : 250-900 mots idéal

10. **Lisibilité (Flesch)** (95 pts)
    - Indice de lisibilité Flesch
    - Score optimal : 50-60

### 🎯 Score global

Le score global est calculé comme la **moyenne arithmétique** des 10 métriques ci-dessus.

- **85-100** : ✅ Excellent CV, conforme ATS
- **70-84** : ⚠️ Bon CV avec améliorations possibles
- **0-69** : ❌ CV à retravailler en profondeur

### 📝 Rapport détaillé

Le rapport détaillé inclut :

1. **Score global** avec interprétation
2. **Analyse détaillée** de chaque métrique (score + feedback)
3. **Top 3 priorités d'amélioration** (métriques les plus faibles)
4. **Forces majeures** (métriques ≥ 85/100)
5. **Synthèse RH** générée par Llama 3.1 :
   - Résumé qualitatif
   - Points forts
   - Priorités de travail

### 🔒 Modèle de tarification

- **Analyse ATS basique** : Toujours gratuite et illimitée
  - Score ATS
  - Mots-clés détectés
  - Suggestions rapides (3-5 items)

- **Rapport détaillé avancé** :
  - **3 rapports gratuits** par compte
  - Ensuite : module payant "ATS Checker" requis
  - Utilisateurs premium : rapports illimités

### 🤖 Technologie

#### Llama 3.2 via Ollama

- **Modèle** : `llama3.2:3b` (3 milliards de paramètres)
- **Taille** : ~2 GB (optimisé pour systèmes avec RAM limitée)
- **Déploiement** : Local via Ollama (conteneur Docker)
- **RAM requise** : ~2.5 GB (fonctionne avec 4 GB de RAM système)
- **Température** : 0.0 (résultats déterministes)
- **Seed fixe** : 42 (même CV → même analyse)

> **Note** : Si vous avez plus de RAM disponible (8+ GB), vous pouvez utiliser `llama3.1:8b` pour une analyse encore plus précise. Changez simplement `OLLAMA_MODEL=llama3.1:8b` dans le docker-compose.

#### Anti-hallucination

Le système intègre plusieurs mécanismes pour éviter les hallucinations de l'IA :

1. **Validation Python** : Tous les scores sont calculés côté Python (pas par l'IA)
2. **Extraction regex** : Détection indépendante des impacts chiffrés
3. **Fusion des sources** : Combinaison LLM + Python pour les exemples chiffrés
4. **Vérification stricte** : 
   - Pas de placeholders (X%, Y%, Z%)
   - Chiffres présents dans le CV uniquement
   - Copie exacte du texte (pas de reformulation)

### 🛠️ Installation

#### Prérequis

```bash
# Packages Python
pip install textstat unidecode

# Ollama (déjà dans docker-compose.dev.yml)
docker exec modular_platform_ollama ollama pull llama3.2:3b
```

#### Variables d'environnement

```env
OLLAMA_URL=http://ollama:11434
OLLAMA_MODEL=llama3.2:3b  # ou llama3.1:8b si vous avez 8+ GB RAM
```

### 📊 Format de réponse API

```json
{
  "id": "uuid",
  "ats_score": 87.5,
  "metrics": {
    "contacts": {
      "score": 100,
      "feedback": "📧 Email: ✅ john@example.com | 📱 Phone: ✅ +33612345678 | ..."
    },
    "sections": {
      "score": 95,
      "feedback": "Sections détectées: Experience, Education, Skills, Projects"
    },
    "keywords": {
      "score": 85,
      "feedback": "🔧 Technical (12): Python, React, Docker, AWS, ...\n💪 Soft skills (5): Leadership, Communication, ..."
    },
    "impact": {
      "score": 80,
      "feedback": "Résultats chiffrés (3): Improved performance by 40%, Reduced costs by $50K, ...",
      "examples": ["Improved system performance by 40%", "Reduced annual costs by $50K", "Led team of 8 developers"]
    }
  },
  "detailed_report": "📊 RAPPORT D'ANALYSE ATS PROFESSIONNELLE\n\n🎯 SCORE GLOBAL: 87.5/100\n\n...",
  "suggestions": [
    "Ajouter section: CERTIFICATIONS",
    "Ajouter le lien LinkedIn",
    "Améliorer impact: inclure plus de résultats chiffrés"
  ],
  "keyword_matches": ["Python", "React", "Docker", "Leadership", ...],
  "quantified_examples": ["Improved performance by 40%", ...],
  "has_detailed_report": true,
  "created_at": "2025-11-22T00:15:00Z"
}
```

### 🔄 Workflow utilisateur

1. **Upload CV** (PDF, DOCX, TXT)
2. **Analyse automatique** → Score ATS + suggestions rapides (gratuit)
3. **Demander rapport détaillé** (bouton) :
   - Si 3 rapports gratuits disponibles → génération immédiate
   - Sinon → message "Upgrade required" + lien vers tarifs
4. **Consultation historique** : 20 dernières analyses

### 🎨 Interface utilisateur

#### Modifications apportées

- **Bouton "Open Module"** ajouté sur chaque carte de module dans "My Modules"
- **Navigation directe** vers `/cv-analysis/ats-checker`
- **Icône ExternalLink** pour indiquer l'ouverture du module
- **Bouton visible uniquement** si la licence est active

#### Améliorations UI possibles

- Graphiques radar pour visualiser les 10 métriques
- Comparaison avec CVs similaires
- Export PDF du rapport détaillé
- Suggestions d'amélioration interactives

### 📈 Performance

- **Extraction texte** : < 1s (PDF/DOCX)
- **Analyse Python** (contacts, sections, regex) : < 0.5s
- **Appel Llama 3.1** : 5-15s (selon longueur CV)
- **Analyse complète** : ~10s en moyenne

### 🐛 Dépannage

#### Ollama non accessible

```bash
# Vérifier que le container tourne
docker ps | grep ollama

# Vérifier les logs
docker logs modular_platform_ollama

# Redémarrer Ollama
docker restart modular_platform_ollama
```

#### Modèle non téléchargé

```bash
# Télécharger le modèle Llama 3.2 3B (~2 GB, pour systèmes avec 4GB RAM)
docker exec modular_platform_ollama ollama pull llama3.2:3b

# OU pour systèmes avec 8+ GB RAM :
docker exec modular_platform_ollama ollama pull llama3.1:8b

# Vérifier les modèles disponibles
docker exec modular_platform_ollama ollama list
```

#### Fallback sur analyse basique

Si Ollama est indisponible, le système bascule automatiquement sur l'analyse basique (sans Llama) :

- Scores calculés avec règles heuristiques Python
- Suggestions génériques
- Message dans les logs : "Advanced analysis failed, falling back to basic"

### 🔮 Évolutions futures

- [ ] Support de modèles alternatifs (Mistral 7B, Phi-3, etc.)
- [ ] Mode dégradé gracieux si RAM insuffisante
- [ ] Analyse comparative multi-CV
- [ ] Suggestions d'amélioration en temps réel (mode interactif)
- [ ] Support multilingue (FR, EN, ES, DE)
- [ ] Intégration GPT-4 comme alternative premium
- [ ] Analyse vidéo CV (speech-to-text + analyse)

### 📚 Références

- [Ollama Documentation](https://ollama.ai/docs)
- [Llama 3.2 Model Card](https://ai.meta.com/llama/)
- [ATS Best Practices](https://www.indeed.com/career-advice/resumes-cover-letters/ats-resume)
- [Flesch Reading Ease](https://en.wikipedia.org/wiki/Flesch%E2%80%93Kincaid_readability_tests)

---

**Dernière mise à jour** : 22 novembre 2025  
**Version** : 3.2 (Advanced ATS Analyzer with Llama 3.2 3B - optimized for limited RAM)
