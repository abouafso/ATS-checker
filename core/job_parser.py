import re
from typing import Dict, List, Set, Any, Tuple
from core.skills_db import get_all_skill_terms, COMMON_SKILLS_DB

class EnterpriseJobParser:
    """
    Parse les offres d'emploi selon les critères des ATS d'entreprise :
    1. Filtres éliminatoires (Knockout criteria) : Années d'expérience min, Diplôme requis, Langues.
    2. Classification des compétences en Must-Have (Obligatoires) vs Nice-to-Have (Atouts).
    """

    # Déclencheurs pour compétences secondaires / "Nice to Have"
    NICE_TO_HAVE_TRIGGERS = [
        r"serait\s+un\s+plus",
        r"est\s+un\s+plus",
        r"un\s+plus",
        r"atout",
        r"atouts",
        r"apprécié",
        r"idéalement",
        r"souhaité",
        r"souhaitée",
        r"optionnel",
        r"nice\s+to\s+have",
        r"bonus",
        r"plus",
        r"connaissance\s+de\s+[\w\s,]+(?:est|serait)\s+un\s+plus"
    ]

    # Déclencheurs pour compétences obligatoires / "Must Have"
    MUST_HAVE_TRIGGERS = [
        r"indispensable",
        r"impératif",
        r"obligatoire",
        r"requis",
        r"requise",
        r"exigé",
        r"exigée",
        r"maîtrise\s+(?:de|parfaite|absolue)",
        r"must\s+have",
        r"essentiel",
        r"profil\s+recherché",
        r"vous\s+maîtrisez",
        r"compétences\s+requises"
    ]

    @classmethod
    def extract_required_experience(cls, job_text: str) -> Dict[str, Any]:
        """
        Détecte les années d'expérience minimales demandées par l'offre.
        """
        text = job_text.lower()
        min_years = 0
        is_junior_accepted = False
        raw_match = None

        # Exemples: "3 ans d'expérience", "3 à 5 ans d'expérience", "au moins 2 ans", "5+ years", "3-5 years"
        exp_patterns = [
            r'(?:au\s+moins|minimum|min\.?)\s*(\d+)\s*(?:ans?|années?|years?)\s*(?:d[\'\']expérience)?',
            r'(\d+)\s*(?:à|-)\s*(\d+)\s*(?:ans?|années?|years?)\s*(?:d[\'\']expérience)?',
            r'(\d+)\+?\s*(?:ans?|années?|years?)\s*(?:d[\'\']expérience)?',
            r'expérience\s*(?:de|d[\'\'])\s*(\d+)\s*(?:ans?|années?)'
        ]

        for pattern in exp_patterns:
            m = re.search(pattern, text)
            if m:
                raw_match = m.group(0)
                # Prendre le premier chiffre comme minimum
                min_years = int(m.group(1))
                break

        # Vérifier si débutant / alternance / stage accepté
        if re.search(r'\b(?:débutant\s+accepté|junior|jeune\s+diplômé|stage|alternance|apprentissage)\b', text):
            is_junior_accepted = True
            if min_years > 2:
                # Si mentionné débutant malgré un chiffre, ajuster
                min_years = min(min_years, 1)

        seniority_level = "Junior / Débutant (0-2 ans)"
        if min_years >= 5:
            seniority_level = f"Senior ({min_years}+ ans)"
        elif min_years >= 3:
            seniority_level = f"Confirmé / Intermédiaire ({min_years}-5 ans)"
        elif min_years > 0:
            seniority_level = f"Junior / Intermédiaire ({min_years} an(s))"

        return {
            "min_years": min_years,
            "seniority_level": seniority_level,
            "is_junior_accepted": is_junior_accepted,
            "detected_phrase": raw_match
        }

    @classmethod
    def extract_required_degree(cls, job_text: str) -> Dict[str, Any]:
        """
        Détecte le niveau de diplôme exigé.
        """
        text = job_text.lower()
        level = "Non spécifié (Ouvert)"
        numeric_level = 0 # 0=Tous, 3=Bac+3, 5=Bac+5, 8=Doctorat

        if re.search(r'\b(?:bac\s*\+\s*5|master(?:\s*2)?|dipl[ôo]me\s+d[\'\']ing[ée]nieur|école\s+d[\'\']ing[ée]nieur|ingénieur|bac\+5)\b', text):
            level = "Bac+5 (Master / Diplôme d'Ingénieur)"
            numeric_level = 5
        elif re.search(r'\b(?:bac\s*\+\s*3|licence|bachelor|bac\+3)\b', text):
            level = "Bac+3 (Licence / Bachelor)"
            numeric_level = 3
        elif re.search(r'\b(?:bac\s*\+\s*2|bts|dut|deug|bac\+2)\b', text):
            level = "Bac+2 (BTS / DUT)"
            numeric_level = 2
        elif re.search(r'\b(?:doctorat|phd)\b', text):
            level = "Bac+8 (Doctorat / PhD)"
            numeric_level = 8

        return {
            "required_degree": level,
            "numeric_level": numeric_level
        }

    @classmethod
    def extract_required_languages(cls, job_text: str) -> List[str]:
        """
        Détecte les exigences de langues.
        """
        text = job_text.lower()
        required_langs = []
        if re.search(r'\b(?:anglais\s+(?:courant|professionnel|bilingue|exigé|impératif)|english\s+fluent|fluent\s+english)\b', text):
            required_langs.append("Anglais (Courant / Professionnel)")
        elif re.search(r'\b(?:anglais|english)\b', text):
            required_langs.append("Anglais (Notions ou Pratique)")

        if re.search(r'\b(?:français\s+(?:courant|maternelle|exigé)|fluent\s+french)\b', text):
            required_langs.append("Français (Courant)")

        return required_langs

    @classmethod
    def classify_skills(cls, job_text: str) -> Dict[str, Any]:
        """
        Classe les compétences de l'offre en Must-Have et Nice-to-Have.
        """
        skill_terms = get_all_skill_terms()
        lines = job_text.splitlines()

        must_have = set()
        nice_to_have = set()

        for line in lines:
            line_lower = line.lower()
            # Est-ce une ligne de type Nice-to-have ?
            is_nice = any(re.search(trig, line_lower) for trig in cls.NICE_TO_HAVE_TRIGGERS)
            
            # Recherche des compétences présentes dans cette ligne
            for term, canonical in skill_terms.items():
                if len(term) == 1:
                    pattern = rf'(?:^|[\s,;|/•\(\)\[\]]){re.escape(term.upper())}(?:$|[\s,;|/•\(\)\[\]])'
                    found = bool(re.search(pattern, line))
                else:
                    escaped_term = re.escape(term)
                    pattern = rf'(?<![a-zA-Z0-9]){escaped_term}(?![a-zA-Z0-9])'
                    found = bool(re.search(pattern, line_lower))

                if found:
                    if is_nice:
                        nice_to_have.add(canonical)
                    else:
                        must_have.add(canonical)

        # Si une compétence a été marquée dans les deux, le Must-Have prime sauf si explicitement un plus
        nice_to_have = nice_to_have - must_have

        # Si aucune distinction n'a pu être faite (pas de déclencheurs 'un plus'), tout ce qui est trouvé est Must-Have
        if not must_have and not nice_to_have:
            # Chercher dans tout le texte
            for term, canonical in skill_terms.items():
                if re.search(rf'(?<![a-zA-Z0-9]){re.escape(term)}(?![a-zA-Z0-9])', job_text.lower()):
                    must_have.add(canonical)

        return {
            "must_have": sorted(list(must_have)),
            "nice_to_have": sorted(list(nice_to_have)),
            "total_count": len(must_have) + len(nice_to_have)
        }

    @classmethod
    def parse_job_requirements(cls, job_text: str) -> Dict[str, Any]:
        """
        Point d'entrée complet pour analyser la fiche de poste comme un ATS entreprise.
        """
        exp = cls.extract_required_experience(job_text)
        degree = cls.extract_required_degree(job_text)
        langs = cls.extract_required_languages(job_text)
        skills = cls.classify_skills(job_text)

        return {
            "experience": exp,
            "degree": degree,
            "languages": langs,
            "skills": skills
        }

