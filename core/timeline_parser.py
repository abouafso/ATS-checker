import re
from typing import Dict, List, Any, Tuple
from datetime import datetime

class CandidateTimelineParser:
    """
    Reconstitue la chronologie professionnelle et académique du candidat,
    calcule les années de séniorité et standardise les niveaux de diplôme et langues.
    """

    MONTH_MAP = {
        "janvier": 1, "jan": 1, "january": 1,
        "février": 2, "fevrier": 2, "fév": 2, "fev": 2, "february": 2, "feb": 2,
        "mars": 3, "mar": 3, "march": 3,
        "avril": 4, "avr": 4, "april": 4, "apr": 4,
        "mai": 5, "may": 5,
        "juin": 6, "jun": 6, "june": 6,
        "juillet": 7, "juil": 7, "july": 7, "jul": 7,
        "août": 8, "aout": 8, "august": 8, "aug": 8,
        "septembre": 9, "sept": 9, "sep": 9, "september": 9,
        "octobre": 10, "oct": 10, "october": 10,
        "novembre": 11, "nov": 11, "november": 11,
        "décembre": 12, "decembre": 12, "déc": 12, "dec": 12, "december": 12
    }

    # Détection de stages / alternance
    INTERNSHIP_KEYWORDS = [
        "stage", "stagiaire", "intern", "internship",
        "alternance", "alternant", "apprentissage", "apprenti"
    ]

    @classmethod
    def extract_experience_timeline(cls, text: str) -> Dict[str, Any]:
        """
        Extrait les dates d'expérience, estime le volume cumulé d'années
        et reconstitue les étapes clés.
        """
        current_year = 2026
        lines = [line.strip() for line in text.splitlines() if line.strip()]

        timeline_entries = []
        years_found = set()
        internship_count = 0
        cdi_cdd_count = 0

        # Regex pour les plages d'années : 2021-2023, 2023–2026, 2021 - Présent, etc.
        range_pattern = re.compile(
            r'\b(20\d{2}|19\d{2})\s*(?:-|–|à|to)\s*(20\d{2}|présent|present|actuel|aujourd\'hui|current)\b',
            re.IGNORECASE
        )
        single_year_pattern = re.compile(r'\b(20\d{2})\b')

        for idx, line in enumerate(lines):
            # Vérifier si la ligne contient une mention de poste ou d'expérience
            range_match = range_pattern.search(line)
            is_internship = any(kw in line.lower() for kw in cls.INTERNSHIP_KEYWORDS)

            if range_match:
                start_year = int(range_match.group(1))
                end_str = range_match.group(2).lower()
                end_year = current_year if any(p in end_str for p in ["présent", "present", "actuel", "aujourd'hui", "current"]) else int(end_str)
                duration = max(1, end_year - start_year)
                years_found.add((start_year, end_year))

                if is_internship:
                    internship_count += 1
                else:
                    cdi_cdd_count += 1

                timeline_entries.append({
                    "raw_title": line[:80],
                    "start_year": start_year,
                    "end_year": end_year,
                    "duration_years": duration,
                    "is_internship": is_internship
                })

            elif is_internship:
                # Ligne contenant un stage avec une seule année (ex: "Stage Assistante Ingénieure 2025")
                sm = single_year_pattern.search(line)
                year = int(sm.group(1)) if sm else None
                internship_count += 1
                timeline_entries.append({
                    "raw_title": line[:80],
                    "start_year": year or current_year,
                    "end_year": year or current_year,
                    "duration_years": 0.5, # 6 mois par défaut pour un stage
                    "is_internship": True
                })

        # Calcul des années d'expérience cumulées
        # Pour les stages : environ 4 à 6 mois (0.4 an par stage)
        # Pour les CDI/CDD : durée effective
        estimated_cdi_years = sum(e["duration_years"] for e in timeline_entries if not e["is_internship"])
        estimated_internship_years = sum(e["duration_years"] for e in timeline_entries if e["is_internship"])
        total_estimated_years = round(estimated_cdi_years + (estimated_internship_years * 0.5), 1)

        seniority_badge = "Junior / Sortie d'école (0 - 2 ans)"
        if total_estimated_years >= 5:
            seniority_badge = f"Senior ({round(total_estimated_years)} ans)"
        elif total_estimated_years >= 2.5:
            seniority_badge = f"Confirmé ({round(total_estimated_years)} ans)"
        elif internship_count >= 2:
            seniority_badge = f"Junior avec plusieurs stages ({internship_count} stages significatifs)"

        return {
            "entries": timeline_entries[:10],
            "total_estimated_years": total_estimated_years,
            "internship_count": internship_count,
            "cdi_cdd_count": cdi_cdd_count,
            "seniority_badge": seniority_badge
        }

    @classmethod
    def extract_highest_degree(cls, text: str) -> Dict[str, Any]:
        """
        Détecte le plus haut niveau de diplôme atteint ou en cours.
        Standardisé selon l'échelle européenne (Bac+5, Bac+3, etc.).
        """
        text_lower = text.lower()

        # Bac+8 / Doctorat
        if re.search(r'\b(?:doctorat|ph\.?d|thèse)\b', text_lower):
            return {"degree_label": "Bac+8 (Doctorat / PhD)", "numeric_level": 8, "field": "Recherche / Expertise"}

        # Bac+5 / Ingénieur / Master
        has_engineer = bool(re.search(r'\b(?:dipl[ôo]me\s+d[\'\']ing[ée]nieur|ing[ée]nieure?|ing[ée]nierie|école\s+d[\'\']ing[ée]nieur)\b', text_lower))
        has_master = bool(re.search(r'\b(?:master(?:\s*[12])?|msc|magistère)\b', text_lower))
        if has_engineer or has_master:
            label = "Bac+5 (Diplôme d'Ingénieur / Master)"
            if has_engineer and has_master:
                label = "Bac+5 (Diplôme d'Ingénieur & Master)"
            elif has_engineer:
                label = "Bac+5 (Diplôme d'Ingénieur)"
            elif has_master:
                label = "Bac+5 (Master universitaire / MSc)"
            return {"degree_label": label, "numeric_level": 5, "field": "Ingénierie & Technologies"}

        # Bac+3 / Licence / Bachelor
        if re.search(r'\b(?:licence|bachelor|prepa|cycle\s+pr[ée]paratoire)\b', text_lower):
            return {"degree_label": "Bac+3 (Licence / Bachelor)", "numeric_level": 3, "field": "Sciences / Technologies"}

        # Bac+2 / BTS / DUT
        if re.search(r'\b(?:bts|dut|deug|deust)\b', text_lower):
            return {"degree_label": "Bac+2 (BTS / DUT)", "numeric_level": 2, "field": "Technique"}

        # Bac
        if re.search(r'\b(?:baccalaur[ée]at|bac\s+(?:scientifique|s|technologique))\b', text_lower):
            return {"degree_label": "Baccalauréat", "numeric_level": 0, "field": "Secondaire"}

        return {"degree_label": "Non spécifié / En cours", "numeric_level": 0, "field": "Général"}

    @classmethod
    def extract_languages_detailed(cls, text: str) -> List[Dict[str, str]]:
        """
        Détecte les langues et leurs niveaux déclarés.
        """
        text_lower = text.lower()
        results = []

        langs_to_check = [
            ("Français", r'français|french', r'maternelle|courant|bilingue|c[12]|b[12]'),
            ("Anglais", r'anglais|english', r'courant|bilingue|professionnel|fluent|c[12]|b[12]|notions|intermédiaire'),
            ("Arabe", r'arabe|arabic', r'maternelle|courant|bilingue'),
            ("Espagnol", r'espagnol|spanish', r'courant|bilingue|notions|scolaire'),
            ("Allemand", r'allemand|german', r'courant|bilingue|notions|scolaire')
        ]

        for lang_name, pattern_lang, pattern_level in langs_to_check:
            if re.search(rf'\b(?:{pattern_lang})\b', text_lower):
                # Trouver la ligne contenant cette langue
                level = "Mentionné"
                for line in text_lower.splitlines():
                    if re.search(rf'\b(?:{pattern_lang})\b', line):
                        m_level = re.search(rf'\b({pattern_level})\b', line)
                        if m_level:
                            level = m_level.group(1).capitalize()
                        break
                results.append({"language": lang_name, "level": level})

        return results

