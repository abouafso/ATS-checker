import re
from typing import Dict, List, Set, Any, Tuple
from collections import Counter
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from core.skills_db import COMMON_SKILLS_DB, get_all_skill_terms

# Stopwords étendus (Français & Anglais)
STOPWORDS_FR = {
    "le", "la", "les", "un", "une", "des", "du", "de", "d", "l", "à", "au", "aux",
    "en", "dans", "sur", "sous", "avec", "par", "pour", "sans", "vers", "chez",
    "et", "ou", "mais", "donc", "or", "ni", "car", "que", "qui", "quoi", "dont",
    "où", "ce", "cet", "cette", "ces", "mon", "ma", "mes", "ton", "ta", "tes",
    "son", "sa", "ses", "notre", "nos", "votre", "vos", "leur", "leurs",
    "je", "tu", "il", "elle", "on", "nous", "vous", "ils", "elles",
    "être", "avoir", "faire", "suis", "es", "est", "sommes", "êtes", "sont",
    "ai", "as", "a", "avons", "avez", "ont", "plus", "moins", "très", "bien",
    "tout", "tous", "toute", "toutes", "comme", "aussi", "ainsi", "alors",
    "afin", "après", "avant", "entre", "pendant", "depuis", "lors", "poste",
    "profil", "recherché", "mission", "missions", "candidat", "entreprise",
    "société", "équipe", "sein", "cadre", "vous", "votre", "vos"
}

STOPWORDS_EN = {
    "the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for", "of",
    "with", "by", "from", "up", "about", "into", "over", "after", "is", "are",
    "was", "were", "be", "been", "being", "have", "has", "had", "do", "does",
    "did", "will", "would", "shall", "should", "may", "might", "must", "can",
    "could", "i", "you", "he", "she", "it", "we", "they", "my", "your", "his",
    "her", "its", "our", "their", "this", "that", "these", "those", "role",
    "candidate", "job", "company", "team", "responsibilities", "requirements"
}

ALL_STOPWORDS = STOPWORDS_FR.union(STOPWORDS_EN)

class ResumeJobMatcher:
    """
    Analyse la correspondance entre le CV et l'offre d'emploi.
    Détecte les compétences manquantes, calcule les fréquences et évalue la similarité sémantique.
    """

    def __init__(self):
        self.skill_terms = get_all_skill_terms()

    def _normalize(self, text: str) -> str:
        """Nettoie légèrement le texte tout en conservant les caractères techniques importants (+, #, .)."""
        text = text.lower()
        # Remplacer les tirets et underscores par des espaces
        text = re.sub(r'[\t\r\n]+', ' ', text)
        return text

    def extract_skills(self, text: str) -> Dict[str, Dict[str, Any]]:
        """
        Extrait toutes les compétences reconnues dans un texte.
        Retourne un dictionnaire avec le nom canonique, la catégorie et la fréquence d'apparition.
        """
        norm_text = self._normalize(text)
        found_skills = {}

        for term, canonical in self.skill_terms.items():
            # Pour les termes d'une seule lettre (ex: R), exiger une détection stricte en majuscule
            if len(term) == 1:
                pattern = rf'(?:^|[\s,;|/•\(\)\[\]]){re.escape(term.upper())}(?:$|[\s,;|/•\(\)\[\]])'
                matches = list(re.finditer(pattern, text))
            else:
                escaped_term = re.escape(term)
                pattern = rf'(?<![a-zA-Z0-9]){escaped_term}(?![a-zA-Z0-9])'
                matches = list(re.finditer(pattern, norm_text))
            
            if matches:
                category = COMMON_SKILLS_DB.get(canonical, {}).get("category", "Autre")
                if canonical not in found_skills:
                    found_skills[canonical] = {
                        "category": category,
                        "count": len(matches)
                    }
                else:
                    found_skills[canonical]["count"] += len(matches)

        return found_skills

    def extract_important_keywords(self, text: str, top_n: int = 25) -> List[Tuple[str, int]]:
        """
        Extrait les mots-clés significatifs (n-grams & termes fréquents) hors stopwords.
        """
        # Extraire les mots de 3 lettres ou plus
        words = re.findall(r'\b[a-zA-Zà-ÿÀ-Ý]{3,}\b', text.lower())
        filtered_words = [w for w in words if w not in ALL_STOPWORDS and not w.isdigit()]
        
        counter = Counter(filtered_words)
        return counter.most_common(top_n)

    def calculate_semantic_similarity(self, resume_text: str, job_text: str) -> float:
        """
        Calcule la similarité cosinus TF-IDF entre le CV et l'offre d'emploi.
        Retourne un score en pourcentage (0 à 100).
        """
        if not resume_text.strip() or not job_text.strip():
            return 0.0

        try:
            vectorizer = TfidfVectorizer(
                stop_words=list(ALL_STOPWORDS),
                ngram_range=(1, 2),
                max_features=5000
            )
            tfidf_matrix = vectorizer.fit_transform([resume_text, job_text])
            similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
            # Normaliser entre 0 et 100
            score = round(float(similarity) * 100, 1)
            return min(100.0, max(0.0, score))
        except Exception:
            return 0.0

    def match(self, resume_text: str, job_text: str) -> Dict[str, Any]:
        """
        Effectue l'audit de matching complet entre le CV et la fiche de poste.
        """
        # Compétences
        resume_skills = self.extract_skills(resume_text)
        job_skills = self.extract_skills(job_text)

        matched_skills = {}
        missing_skills = {}
        bonus_skills = {}

        for skill, info in job_skills.items():
            if skill in resume_skills:
                matched_skills[skill] = {
                    "category": info["category"],
                    "job_count": info["count"],
                    "resume_count": resume_skills[skill]["count"]
                }
            else:
                missing_skills[skill] = {
                    "category": info["category"],
                    "job_count": info["count"]
                }

        for skill, info in resume_skills.items():
            if skill not in job_skills:
                bonus_skills[skill] = {
                    "category": info["category"],
                    "resume_count": info["count"]
                }

        # Calcul du taux de couverture des compétences
        total_job_skills = len(job_skills)
        matched_count = len(matched_skills)
        skill_coverage_pct = round((matched_count / total_job_skills * 100), 1) if total_job_skills > 0 else 100.0

        # Mots-clés généraux importants de l'offre
        job_top_keywords = self.extract_important_keywords(job_text, top_n=30)
        norm_resume = resume_text.lower()

        matched_keywords = []
        missing_keywords = []

        for kw, freq in job_top_keywords:
            if re.search(rf'\b{re.escape(kw)}\b', norm_resume):
                matched_keywords.append({"keyword": kw, "job_freq": freq})
            else:
                missing_keywords.append({"keyword": kw, "job_freq": freq})

        # Similarité sémantique globale TF-IDF
        semantic_score = self.calculate_semantic_similarity(resume_text, job_text)

        # Détection de keyword stuffing (termes répétés de façon excessive)
        overused_terms = [
            skill for skill, data in resume_skills.items()
            if data["count"] > 10
        ]

        return {
            "has_job_description": bool(job_text and job_text.strip()),
            "skill_coverage_pct": skill_coverage_pct,
            "total_job_skills_count": total_job_skills,
            "matched_skills": matched_skills,
            "missing_skills": missing_skills,
            "bonus_skills": bonus_skills,
            "matched_keywords": matched_keywords,
            "missing_keywords": missing_keywords,
            "semantic_score": semantic_score,
            "overused_terms": overused_terms
        }
