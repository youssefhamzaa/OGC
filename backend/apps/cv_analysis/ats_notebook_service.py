"""
🧠 AI CV ATS CHECKER PRO v3.1 — Llama 3.1 + métriques dynamiques
EXACT COPY FROM JUPYTER NOTEBOOK - DO NOT MODIFY
"""

import re
import os
import json
import logging
import requests
from unidecode import unidecode
import textstat
import PyPDF2
import docx
from typing import Dict

logger = logging.getLogger(__name__)

# ------------------------------------------------------------
# ⚙️ Configuration Llama 3.2 (Ollama)
# ------------------------------------------------------------
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://ollama:11434")
MODEL_NAME = os.getenv("OLLAMA_MODEL", "llama3.2:3b")

# Regex génériques pour les contacts
EMAIL_REGEX = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
PHONE_REGEX = r"(\+?\s?(?:\(?\d{1,3}\)?)[\s.-]?\d{2,3}[\s.-]?\d{2,3}[\s.-]?\d{2,4})"
LINKEDIN_REGEX = r"linkedin\.com\/[A-Za-z0-9\-_\/]+"
GITHUB_REGEX = r"github\.com\/[A-Za-z0-9\-_\/]+"

# ============================================================
# 🛡️ Helper function for robust LLM response handling
# ============================================================

def safe_get_llm_field(llm_data: dict, field_name: str, default=None):
    """
    Safely extract field from LLM response, handling various formats
    LLM sometimes returns dict, sometimes list, sometimes missing fields
    """
    if default is None:
        default = {}
    
    value = llm_data.get(field_name, default)
    
    # If we expected a dict but got something else, return default
    if isinstance(default, dict) and not isinstance(value, dict):
        return default
    
    # If we expected a list but got something else, try to wrap it
    if isinstance(default, list) and not isinstance(value, list):
        if value:
            return [value]
        return default
    
    return value if value else default

# ============================================================
# 🔧 Extraction robuste (PDF, DOCX, TXT)
# ============================================================

def clean_whitespace(t: str) -> str:
    return re.sub(r"\s+", " ", (t or "")).strip()

def extract_text_from_pdf(path: str) -> str:
    try:
        text_parts = []
        with open(path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            for page in pdf_reader.pages:
                text_parts.append(page.extract_text() or "")
        return clean_whitespace("\n".join(text_parts))
    except Exception:
        return ""

def extract_text_from_docx(path: str) -> str:
    try:
        doc = docx.Document(path)
        text = " ".join(p.text for p in doc.paragraphs)
        return clean_whitespace(text)
    except Exception:
        return ""

def extract_resume_text(path: str) -> str:
    ext = os.path.splitext(path)[1].lower()
    if ext == ".pdf":
        return extract_text_from_pdf(path)
    if ext == ".docx":
        return extract_text_from_docx(path)
    if ext == ".txt":
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return clean_whitespace(f.read())
    return ""

# ============================================================
# 🤖 Fonctions Llama 3.1 (Ollama)
# ============================================================

def call_llama(messages, model: str = MODEL_NAME, url: str = OLLAMA_URL) -> str:
    """
    Appel Ollama optimisé - mêmes options que CV Job Matcher pour fiabilité.
    """
    try:
        payload = {
            "model": model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": 0.3,      # Comme CV Job Matcher
                "top_p": 0.9,            # Comme CV Job Matcher
                "num_predict": 500,      # Comme CV Job Matcher (pas 128)
                # Pas de num_ctx - utilise default 4096
            },
        }
        logger.info(f"🔄 Calling Ollama - Prompt size: {len(str(messages))} chars")
        resp = requests.post(f"{url}/api/chat", json=payload, timeout=120)
        logger.info(f"📡 Ollama response status: {resp.status_code}")
        resp.raise_for_status()
        data = resp.json()
        content = data.get("message", {}).get("content", "")
        logger.info(f"✅ Ollama returned {len(content)} chars")
        return content
    except Exception as e:
        logger.error(f"❌ Ollama call failed: {type(e).__name__}: {str(e)}")
        raise
  

def extract_json_from_llm_output(text: str) -> dict:
    """
    Récupère le JSON même si le LLM parle un peu autour.
    """
    try:
        start = text.index("{")
        end = text.rindex("}") + 1
        json_str = text[start:end]
        return json.loads(json_str)
    except Exception:
        return {}

def llm_structured_cv_analysis(resume_text: str) -> dict:
    """
    Utilise Llama 3.2 pour extraire la structure du CV.
    Version simplifiée et fiable comme CV Job Matcher.
    """
    # Limiter la taille du CV comme dans CV Job Matcher
    cv_excerpt = resume_text[:2000]
    
    # Prompt court et simple comme CV Job Matcher
    prompt = f"""Analyze this CV and provide a JSON response:

CV:
{cv_excerpt}

Provide JSON with:
- sections: list of detected section names (e.g., ["Experience", "Education", "Skills"])
- technical_skills: list of technical skills found
- soft_skills: list of soft skills found
- action_verbs: list of action verbs used
- has_contact_info: boolean (true if email/phone found)
- tech_stack: object with categories (backend, frontend, data, cloud_devops, other)
"""

    messages = [
        {"role": "system", "content": "You are an HR and ATS expert. Respond with valid JSON only."},
        {"role": "user", "content": prompt},
    ]
    raw = call_llama(messages)
    data = extract_json_from_llm_output(raw)
    return data


# ============================================================
# 📊 Analyse complète selon normes ATS + LLM
# ============================================================
def detect_quantified_impact_sentences(resume_text: str) -> list:
    """
    Détection 100% Python des phrases contenant un impact chiffré.
    Exemple : '... 88% de précision', '... 95 % de précision', etc.
    On extrait des segments sans aller jusqu'à la phrase entière s'il y a un point.
    """
    pattern = re.compile(r"([^.\n]*\d+[\s.,]*%[^.\n]*)", re.IGNORECASE)
    matches = []
    for m in pattern.finditer(resume_text):
        s = m.group(1).strip(" -•\t")
        if s and s not in matches:
            matches.append(s)
    return matches

def normalize_examples_to_str_list(raw_examples) -> list:
    """
    Normalise ce que renvoie le LLM pour quantified_examples en une liste de strings.
    Gère :
    - str
    - list de str
    - list de dict ({"example": "..."} ou {"text": "..."} etc.)
    - dict contenant une liste sous "examples" / "items" / "list"
    - autres types → convertis en str
    """
    if raw_examples is None:
        return []

    # Si c'est un dict qui encapsule la liste
    if isinstance(raw_examples, dict):
        candidates = (
            raw_examples.get("examples")
            or raw_examples.get("items")
            or raw_examples.get("list")
            or []
        )
    else:
        candidates = raw_examples

    # Si ce n'est pas une liste → on l'encapsule dans une liste
    if not isinstance(candidates, list):
        candidates = [candidates]

    normalized = []
    for item in candidates:
        if isinstance(item, str):
            txt = item.strip()
            if txt:
                normalized.append(txt)

        elif isinstance(item, dict):
            # On essaie plusieurs clés possibles
            for key in ("example", "text", "description", "desc", "value"):
                val = item.get(key)
                if isinstance(val, str) and val.strip():
                    normalized.append(val.strip())
                    break
            else:
                # Si rien trouvé, on met la représentation brute
                normalized.append(str(item))

        elif item is not None:
            normalized.append(str(item))

    return normalized


def detect_sections_python_only(resume_text: str) -> list:
    """
    Python-only section detection fallback when LLM fails.
    Detects common CV sections using regex patterns.
    """
    section_patterns = {
        "Experience": r"(?i)(work\s+experience|experience|professional\s+experience|employment|career)",
        "Education": r"(?i)(education|formation|academic|study|études|etude)",
        "Skills": r"(?i)(skills|competence|compétences|technical\s+skills)",
        "Summary": r"(?i)(summary|profile|profil|objective|about|introduction)",
        "Projects": r"(?i)(projects?|projets?)",
        "Languages": r"(?i)(languages?|langues?)",
        "Certifications": r"(?i)(certifications?|certificates?)",
    }
    
    detected = []
    for section_name, pattern in section_patterns.items():
        if re.search(pattern, resume_text):
            detected.append(section_name)
    
    return detected


def detect_keywords_python_only(resume_text: str) -> dict:
    """
    Python-only keyword detection fallback when LLM fails.
    Detects common technical keywords and soft skills.
    """
    text_lower = resume_text.lower()
    
    # Extended technical keywords
    tech_keywords = [
        "python", "java", "javascript", "typescript", "c#", ".net", "c++", "php", "ruby", "go", "rust",
        "react", "angular", "vue", "svelte", "node", "django", "spring", "flask", "laravel", "express",
        "sql", "mysql", "postgresql", "mongodb", "redis", "oracle", "cassandra",
        "docker", "kubernetes", "aws", "azure", "gcp", "terraform", "ansible",
        "git", "ci/cd", "jenkins", "gitlab", "github actions", "travis",
        "html", "css", "rest", "api", "microservices", "graphql", "grpc",
        "linux", "windows", "macos", "nginx", "apache",
        "power bi", "tableau", "excel", "data analysis", "machine learning", "ml", "ai"
    ]
    
    soft_keywords = [
        "leadership", "communication", "teamwork", "problem solving",
        "analytical", "creative", "organized", "motivated", "agile", "scrum"
    ]
    
    detected_tech = [kw for kw in tech_keywords if kw in text_lower]
    detected_soft = [kw for kw in soft_keywords if kw in text_lower]
    
    return {
        "technical": detected_tech,
        "soft": detected_soft
    }


def detect_tech_stack_python_only(resume_text: str) -> dict:
    """
    Python-only tech stack detection fallback categorized by type.
    """
    text_lower = resume_text.lower()
    
    categories = {
        "backend": ["python", "java", "node", ".net", "c#", "spring", "django", "flask", "express", "php", "ruby", "go"],
        "frontend": ["react", "angular", "vue", "javascript", "typescript", "html", "css", "svelte", "jquery"],
        "data": ["sql", "mysql", "postgresql", "mongodb", "redis", "power bi", "tableau", "excel", "pandas", "numpy"],
        "cloud_devops": ["docker", "kubernetes", "aws", "azure", "gcp", "terraform", "ansible", "jenkins", "gitlab", "ci/cd"],
        "other": ["git", "linux", "windows", "api", "rest", "graphql", "microservices", "agile", "scrum"]
    }
    
    result = {}
    for category, keywords in categories.items():
        detected = [kw for kw in keywords if kw in text_lower]
        if detected:
            result[category] = detected
    
    return result


def detect_action_verbs_python_only(resume_text: str) -> list:
    """
    Python-only action verb detection fallback when LLM fails.
    Detects French and English action verbs with better pattern matching.
    """
    # Split text into words for better matching
    words = re.findall(r'\b\w+\b', resume_text, re.IGNORECASE)
    
    # Extended list of action verbs (French and English)
    verbs_to_find = {
        # English
        'developed', 'developing', 'develop', 'created', 'creating', 'create',
        'implemented', 'implementing', 'implement', 'designed', 'designing', 'design',
        'built', 'building', 'build', 'managed', 'managing', 'manage',
        'led', 'leading', 'lead', 'improved', 'improving', 'improve',
        'optimized', 'optimizing', 'optimize', 'achieved', 'achieving', 'achieve',
        'delivered', 'delivering', 'deliver', 'launched', 'launching', 'launch',
        'established', 'establishing', 'establish', 'coordinated', 'coordinating', 'coordinate',
        'executed', 'executing', 'execute', 'maintained', 'maintaining', 'maintain',
        'enhanced', 'enhancing', 'enhance',
        # French
        'développé', 'developpé', 'développer', 'developper', 'développement', 'developpement',
        'créé', 'creer', 'créer', 'création', 'creation',
        'réalisé', 'realise', 'réaliser', 'realiser', 'réalisation', 'realisation',
        'conçu', 'concevoir', 'conception', 'construit', 'construire',
        'géré', 'gerer', 'gérer', 'gestion', 'dirigé', 'diriger', 'direction',
        'amélioré', 'ameliore', 'améliorer', 'ameliorer', 'amélioration', 'amelioration',
        'optimisé', 'optimise', 'optimiser', 'optimisation',
        'livré', 'livrer', 'livraison', 'lancé', 'lancer', 'lancement',
        'établi', 'etabli', 'établir', 'etablir', 'coordonné', 'coordonne', 'coordonner',
        'exécuté', 'execute', 'exécuter', 'executer', 'execution', 'exécution',
        'maintenu', 'maintenir', 'maintenance', 'renforcé', 'renforcer',
        'découverte', 'decouverte', 'découvrir', 'decouvrir',
        'apprentissage', 'apprendre', 'appris',
        'prise', 'pris', 'prendre'
    }
    
    # Find matching verbs
    found_verbs = []
    seen = set()
    
    for word in words:
        word_lower = word.lower()
        # Check for exact matches or if it's a root of the verb
        for verb in verbs_to_find:
            if (word_lower == verb or 
                (len(word_lower) > 3 and word_lower in verb) or 
                (len(verb) > 3 and verb in word_lower)):
                # Capitalize first letter
                display_word = word[0].upper() + word[1:] if len(word) > 1 else word.upper()
                if display_word.lower() not in seen:
                    seen.add(display_word.lower())
                    found_verbs.append(display_word)
                    break
    
    return found_verbs[:20]  # Limit to 20 most relevant


def analyze_ats_pro(resume_text: str) -> dict:
    """
    Version stabilisée :
    - scores 100% déterministes côté Python
    - le LLM sert pour la structure (sections, mots-clés, feedback), pas pour les scores chiffrés
    - LLM call is optional - if it fails, we use Python-only analysis
    """
    import logging
    logger = logging.getLogger(__name__)
    
    resume_text = clean_whitespace(unidecode(resume_text))
    resume_lower = resume_text.lower()

    # Appel LLM pour récupérer la structure (sections, mots-clés, etc.)
    # Made optional - if fails, we continue with Python-only analysis
    llm_used = False
    try:
        llm = llm_structured_cv_analysis(resume_text)
        llm_used = True
        logger.info("✅ LLM ANALYSIS USED - Ollama with Llama 3.2 successfully analyzed the CV")
        print("🤖 ✅ LLM ANALYSIS USED - Ollama with Llama 3.2 successfully analyzed the CV")
        
        # 🛡️ NORMALIZE LLM RESPONSE - handle inconsistent formats
        # Sometimes LLM returns arrays directly instead of {detected: []}
        for key in ["sections", "contacts", "keywords", "verbs", "impact", "tech_stack", "grammar", "structure"]:
            if key in llm:
                # If it's a list but we expect dict with "detected" key, wrap it
                if isinstance(llm[key], list) and key in ["sections", "keywords", "verbs", "impact", "tech_stack"]:
                    llm[key] = {"detected": llm[key]}
                # If it's None or empty, set to empty dict
                elif not llm[key]:
                    llm[key] = {}
        
        logger.info(f"🔧 Normalized LLM response - sections type: {type(llm.get('sections', {}))}")
        
    except Exception as e:
        logger.warning(f"⚠️ LLM ANALYSIS FAILED - Using Python-only fallback: {e}")
        print(f"🐍 ⚠️ LLM ANALYSIS FAILED - Using Python-only fallback detection")
        llm = {}

    metrics = {}

    # -----------------------------
    # 1️⃣ Contacts — 100% Python
    # -----------------------------
    email = re.search(EMAIL_REGEX, resume_text)
    phone = re.search(PHONE_REGEX, resume_text)
    linkedin = re.search(LINKEDIN_REGEX, resume_lower)
    github = re.search(GITHUB_REGEX, resume_lower)

    # pondération simple et lisible : 25 pts par canal
    weight_email = 0.25
    weight_phone = 0.25
    weight_linkedin = 0.25
    weight_github = 0.25

    contact_weights = 0.0
    if email:
        contact_weights += weight_email
    if phone:
        contact_weights += weight_phone
    if linkedin:
        contact_weights += weight_linkedin
    if github:
        contact_weights += weight_github

    contact_score = round(contact_weights * 100)
    # Si aucun email / tel / LinkedIn → 0, même s'il y a un GitHub
    if not any([email, phone, linkedin]):
        contact_score = 0

    llm_contact = safe_get_llm_field(llm, "contacts", {})
    feedback_contact_llm = llm_contact.get("feedback", "")

    metrics["contacts"] = {
        "score": max(0, min(100, contact_score)),
        "feedback": (
            f"Coordonnées détectées → email: {email.group(0) if email else '❌ manquant'}, "
            f"téléphone: {phone.group(0) if phone else '❌ manquant'}, "
            f"LinkedIn: {linkedin.group(0) if linkedin else '❌ manquant'}, "
            f"GitHub/Portfolio: {github.group(0) if github else '❌ manquant'}.\n"
            + (feedback_contact_llm or "Ajoutez au minimum un email professionnel, un numéro de téléphone et un lien LinkedIn clairement visibles.")
        ),
    }

    # -----------------------------
    # 2️⃣ Sections — basé sur les sections détectées, pas sur un score LLM
    # -----------------------------
    llm_sections = safe_get_llm_field(llm, "sections", {})
    
    # Handle both formats: {"detected": [...]} or directly [...]
    if isinstance(llm_sections, list):
        # LLM returned array directly
        detected_sections = llm_sections
    elif isinstance(llm_sections, dict):
        detected_sections = llm_sections.get("detected", []) or []
    else:
        detected_sections = []
    
    # If LLM didn't detect sections, use Python-only fallback
    if not detected_sections:
        detected_sections = detect_sections_python_only(resume_text)

    # normalisation : on accepte soit des str, soit des dicts {"name": "..."}
    section_names = []
    for s in detected_sections:
        if isinstance(s, dict) and s.get("name"):
            section_names.append(s["name"].strip())
        elif isinstance(s, str):
            section_names.append(s.strip())
    section_names_clean = [s for s in section_names if s]
    section_names_lower = [s.lower() for s in section_names_clean]
    
    # ============================================================
    # 🚨 CHECK STRICTE ATS — Sections essentielles obligatoires
    # ============================================================

    ATS_ESSENTIALS = {
        "experience": ["experience", "work experience", "professional experience", "experiences"],
        "education": ["education", "formation", "study", "etude", "academic"],
        "skills": ["skills", "competence", "competences", "compétence", "compétences"],
        "summary": ["summary", "profile", "profil", "objective", "about"],
    }

    missing_essentials_detected = []

    for section_key, keywords in ATS_ESSENTIALS.items():
        if not any(any(k in name for k in keywords) for name in section_names_lower):
            missing_essentials_detected.append(section_key.upper())

    # Injecte la liste des sections obligatoires manquantes
    llm_sections["missing_essentials"] = missing_essentials_detected

    def has_any_section(candidates):
        for name in section_names_lower:
            for c in candidates:
                if c in name:
                    return True
        return False

    essentials = {
        "summary_profile": ["summary", "profile", "profil", "about", "objective"],
        "experience": ["experience", "work experience", "professional experience", "experiences"],
        "education": ["education", "formation", "study", "etude", "academic"],
        "skills": ["skills", "competence", "competences", "compétence", "compétences"],
    }

    optional_groups = {
        "projects": ["project", "projet"],
        "languages": ["language", "langue"],
        "certifications": ["certification", "certificate"],
    }

    essentials_found = 0
    for _, kws in essentials.items():
        if has_any_section(kws):
            essentials_found += 1

    optionals_found = 0
    for _, kws in optional_groups.items():
        if has_any_section(kws):
            optionals_found += 1

    # barème : 4 essentiels → base 90, +5 si au moins un optionnel
    if essentials_found == 0:
        sections_score = 10
    elif essentials_found == 1:
        sections_score = 40
    elif essentials_found == 2:
        sections_score = 60
    elif essentials_found == 3:
        sections_score = 80
    else:
        sections_score = 90

    if optionals_found > 0:
        sections_score = min(100, sections_score + 5)

    missing_sections = llm_sections.get("missing_essentials", []) or []

    if not section_names_clean:
        sections_feedback = "⚠️ Aucune section claire détectée. Ajoutez des titres explicites (Profil, Expérience, Formation, Compétences, Projets, Langues, etc.)."
    else:
        sections_feedback = llm_sections.get("feedback") or (
            "Sections détectées : " + ", ".join(section_names_clean)
        )
        if missing_sections:
            sections_feedback += "\n❌ Sections ESSENTIELLES manquantes (ATS) : " + ", ".join(missing_sections)


    metrics["sections"] = {
        "score": sections_score,
        "feedback": sections_feedback,
    }

    # -----------------------------
    # 3️⃣ Mots-clés techniques & soft
    # -----------------------------
    llm_keywords = safe_get_llm_field(llm, "keywords", {})
    raw_tech = llm_keywords.get("technical", []) or []
    raw_soft = llm_keywords.get("soft", []) or []
    
    # If LLM didn't detect keywords, use Python-only fallback
    if not raw_tech and not raw_soft:
        python_keywords = detect_keywords_python_only(resume_text)
        raw_tech = python_keywords.get("technical", [])
        raw_soft = python_keywords.get("soft", [])

    def normalize_to_list(x):
        if x is None:
            return []
        if isinstance(x, list):
            return x
        if isinstance(x, str):
            return [x]
        return [str(x)]

    tech = list(dict.fromkeys(normalize_to_list(raw_tech)))
    soft = list(dict.fromkeys(normalize_to_list(raw_soft)))

    n_tech = len(tech)
    n_soft = len(soft)

    # barème simple : volume de mots-clés
    kw_score = 10
    if n_tech > 0 or n_soft > 0:
        kw_score = 30
    if n_tech >= 3:
        kw_score = 50
    if n_tech >= 6:
        kw_score = 70
    if n_tech >= 10:
        kw_score = 85
    if n_tech >= 15:
        kw_score = 95

    # bonus pour les soft skills (max +10)
    kw_score += min(10, n_soft * 2)
    kw_score = max(0, min(100, kw_score))

    kw_feedback = llm_keywords.get("feedback") or (
        f"Mots-clés techniques détectés ({len(tech)}) : {', '.join(tech[:15]) or 'aucun'}.\n"
        f"Soft skills détectées ({len(soft)}) : {', '.join(soft[:15]) or 'aucune'}."
    )

    metrics["keywords"] = {
        "score": kw_score,
        "feedback": kw_feedback,
    }

    # -----------------------------
    # 4️⃣ Verbes d'action
    # -----------------------------
    llm_verbs = safe_get_llm_field(llm, "verbs", {})
    verbs_list_raw = llm_verbs.get("action_verbs", []) or []
    
    # If LLM didn't detect verbs, use Python-only fallback
    if not verbs_list_raw:
        verbs_list_raw = detect_action_verbs_python_only(resume_text)
    
    verbs_list = list(dict.fromkeys(normalize_to_list(verbs_list_raw)))
    n_verbs = len(verbs_list)

    if n_verbs == 0:
        verbs_score = 10
    elif n_verbs <= 2:
        verbs_score = 30
    elif n_verbs <= 5:
        verbs_score = 60
    elif n_verbs <= 10:
        verbs_score = 80
    else:
        verbs_score = 90

    verbs_feedback = llm_verbs.get("feedback") or (
        f"Verbes d'action repérés : {', '.join(verbs_list[:20]) or 'aucun verbe fort détecté'}. "
        "Utilisez des verbes orientés résultats (développé, mis en place, amélioré, optimisé, etc.)."
    )

    metrics["verbs"] = {
        "score": verbs_score,
        "feedback": verbs_feedback,
    }

    # -----------------------------
    # 5️⃣ Impact mesurable
    # -----------------------------
    llm_imp = safe_get_llm_field(llm, "impact", {})

    # 1) Ce que le LLM a éventuellement détecté
    raw_impact_examples = llm_imp.get("quantified_examples", []) or []
    impact_from_llm = normalize_examples_to_str_list(raw_impact_examples)

    # 2) Ce que l'on détecte nous-mêmes avec des regex (%, etc.)
    impact_from_regex = detect_quantified_impact_sentences(resume_text)

    # 3) Fusion des deux sources (LLM + Python), sans doublons
    impact_examples = []
    for src in (impact_from_llm, impact_from_regex):
        for ex in src:
            ex_clean = ex.strip()
            if ex_clean and ex_clean not in impact_examples:
                impact_examples.append(ex_clean)

    n_imp = len(impact_examples)

    # Barème : au moins 1 exemple → jamais 0/100
    if n_imp == 0:
        impact_score = 0
    elif n_imp == 1:
        impact_score = 60
    elif n_imp == 2:
        impact_score = 80
    else:
        impact_score = 95

    # Construction du texte pour le feedback
    if impact_examples:
        examples_str = ", ".join(impact_examples[:5])
    else:
        examples_str = (
            "aucun. Ajoutez des résultats (% , temps gagné, revenu généré, "
            "réduction de coûts, etc.)."
        )

    impact_feedback = llm_imp.get("feedback") or (
        "Exemples de résultats chiffrés : " + examples_str
    )

    metrics["impact"] = {
        "score": impact_score,
        "feedback": impact_feedback,
    }


    # -----------------------------
    # 6️⃣ Stack technique
    # -----------------------------
    llm_stack = safe_get_llm_field(llm, "tech_stack", {})
    
    # If LLM didn't detect tech stack, use Python-only fallback
    if not llm_stack or not any(llm_stack.get(cat) for cat in ["backend", "frontend", "data", "cloud_devops", "other"]):
        llm_stack = detect_tech_stack_python_only(resume_text)

    all_tools = []
    categories = ["backend", "frontend", "data", "cloud_devops", "other"]
    for cat in categories:
        vals = llm_stack.get(cat) or []
        all_tools.extend(normalize_to_list(vals))

    unique_tools = list(dict.fromkeys([t for t in all_tools if isinstance(t, str) and t.strip()]))
    n_tools = len(unique_tools)
    cats_with_tools = sum(1 for c in categories if llm_stack.get(c))

    if n_tools == 0:
        stack_score = 5
    else:
        # 1 catégorie → 50, 2 → 65, 3 → 80, 4+ → 90
        if cats_with_tools <= 1:
            stack_score = 50
        elif cats_with_tools == 2:
            stack_score = 65
        elif cats_with_tools == 3:
            stack_score = 80
        else:
            stack_score = 90

        # léger bonus selon le nb total d'outils (max +10)
        stack_score += min(10, max(0, n_tools - 5) * 2)

    stack_score = max(0, min(100, stack_score))

    stack_parts = []
    for cat in categories:
        vals = llm_stack.get(cat) or []
        vals_n = [v for v in normalize_to_list(vals) if v]
        if vals_n:
            stack_parts.append(f"{cat} : {', '.join(vals_n)}")

    stack_feedback = llm_stack.get("feedback") or (
        "Stack technique détectée : "
        + (", ".join(stack_parts) if stack_parts else "aucune technologie clairement identifiée.")
    )

    metrics["tech_stack"] = {
        "score": stack_score,
        "feedback": stack_feedback,
    }

    # -----------------------------
    # 7️⃣ Grammaire & ton (mélange heuristique + retour LLM)
    # -----------------------------
    llm_grammar = safe_get_llm_field(llm, "grammar", {})

    try:
        nb_sent = max(1, textstat.sentence_count(resume_text))
        nb_words = textstat.lexicon_count(resume_text, removepunct=True)
        words_per_sentence = nb_words / nb_sent
    except Exception:
        words_per_sentence = 0

    if words_per_sentence == 0:
        grammar_score = 60
    elif 8 <= words_per_sentence <= 22:
        grammar_score = 90
    elif 6 <= words_per_sentence < 8 or 22 < words_per_sentence <= 30:
        grammar_score = 80
    elif 4 <= words_per_sentence < 6 or 30 < words_per_sentence <= 35:
        grammar_score = 70
    else:
        grammar_score = 60

    common_issues = llm_grammar.get("common_issues") or []
    if isinstance(common_issues, list):
        if len(common_issues) >= 10:
            grammar_score -= 20
        elif len(common_issues) >= 5:
            grammar_score -= 10

    grammar_score = max(0, min(100, int(grammar_score)))

    grammar_feedback = llm_grammar.get("feedback") or (
        f"Longueur moyenne des phrases ≈ {words_per_sentence:.1f} mots. "
        "Visez des phrases courtes, claires et un ton professionnel."
    )

    metrics["grammar"] = {
        "score": grammar_score,
        "feedback": grammar_feedback,
    }

    # -----------------------------
    # 8️⃣ Structure & lisibilité ATS
    # -----------------------------
    llm_struct = safe_get_llm_field(llm, "structure", {})

    uses_bullets = bool(re.search(r"[•●\-–]\s", resume_text))
    has_tables = bool(re.search(r"\|\s*[^|]+\s*\|", resume_text))

    if uses_bullets:
        struct_score = 85
    else:
        struct_score = 70

    if has_tables:
        struct_score -= 15

    struct_score = max(0, min(100, int(struct_score)))

    struct_feedback = llm_struct.get("feedback") or ""
    if not struct_feedback:
        if struct_score >= 80:
            struct_feedback = "Bonne structuration générale (titres + listes à puces)."
        else:
            struct_feedback = (
                "Clarifiez la structure : titres visibles, listes à puces, dates alignées "
                "et mise en page simple (évitez les colonnes complexes)."
            )

    if has_tables:
        struct_feedback += "\n⚠️ Évitez les tableaux/colonnes complexes : certains ATS ne les lisent pas correctement."

    metrics["structure"] = {
        "score": struct_score,
        "feedback": struct_feedback,
    }

    # -----------------------------
    # 9️⃣ Longueur (word count)
    # -----------------------------
    word_count = len(resume_text.split())
    if word_count < 150:
        length_score = 40
        length_fb = f"CV très court (~{word_count} mots). Développez davantage vos expériences et responsabilités."
    elif 150 <= word_count <= 250:
        length_score = 80
        length_fb = f"CV concis (~{word_count} mots). OK si vous avez peu d'expérience, sinon ajoutez plus de détails."
    elif 250 < word_count <= 900:
        length_score = 95
        length_fb = f"Longueur adaptée pour un CV ATS (~{word_count} mots)."
    elif 900 < word_count <= 1500:
        length_score = 80
        length_fb = f"CV un peu long (~{word_count} mots). Voyez si certaines expériences peuvent être synthétisées."
    else:
        length_score = 60
        length_fb = f"CV très long (~{word_count} mots). Réduisez à l'essentiel sur 1–2 pages."

    metrics["length"] = {
        "score": length_score,
        "feedback": length_fb,
    }

    # -----------------------------
    # 🔟 Lisibilité (Flesch)
    # -----------------------------
    try:
        readability_index = textstat.flesch_reading_ease(resume_text)
    except Exception:
        readability_index = 0

    if readability_index <= 0:
        read_score = 55
    elif readability_index < 10:
        read_score = 60
    elif readability_index < 30:
        read_score = 70
    elif readability_index < 50:
        read_score = 80
    elif readability_index < 60:
        read_score = 90
    else:
        read_score = 95

    read_score = max(0, min(100, int(read_score)))

    read_fb = (
        f"Indice de lisibilité (Flesch) ≈ {readability_index:.1f}. "
        "Privilégiez des phrases courtes, un vocabulaire simple et des listes à puces pour faciliter la lecture humaine et ATS."
    )

    metrics["readability"] = {
        "score": read_score,
        "feedback": read_fb,
    }

    # -----------------------------
    # 🧮 Score global (moyenne simple)
    # -----------------------------
    if metrics:
        avg_score = sum(v["score"] for v in metrics.values()) / len(metrics)
        overall = round(avg_score, 1)
    else:
        overall = 0.0

    global_feedback = safe_get_llm_field(llm, "global_feedback", {})
    
    # Add LLM usage information
    analysis_method = "LLM + Python (Ollama Llama 3.2)" if llm_used else "Python-only (LLM unavailable)"
    logger.info(f"📊 Final Analysis - Score: {overall}/100 | Method: {analysis_method}")

    return {
        "metrics": metrics,
        "overall_score": overall,
        "global_feedback": global_feedback,
        "llm_used": llm_used,
        "analysis_method": analysis_method,
    }


def create_notebook_ats_analyzer() -> Dict:
    """
    Factory function to create analyzer compatible with views_new.py
    Returns dict with analyze() method
    """
    return {
        "analyze": lambda file_path: analyze_ats_pro(extract_resume_text(file_path))
    }
