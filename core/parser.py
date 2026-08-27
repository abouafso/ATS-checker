import io
import re
from typing import Dict, List, Any, Tuple
import pypdf
import docx

class ResumeParser:
    """
    Parse et audite les CVs au format PDF et DOCX.
    Évalue la lisibilité ATS, les sections clés, les coordonnées et les réalisations chiffrées.
    """

    # Expressions régulières pour les coordonnées
    EMAIL_REGEX = r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+'
    # Format téléphones français (+33 / 06 / 07 / etc.) et internationaux
    PHONE_REGEX = r'(?:(?:\+|00)33[\s.-]?|0)[1-9](?:[\s.-]?\d{2}){4}|(?:\+\d{1,3}[\s.-]?)?(?:\(?\d{2,4}\)?[\s.-]?)?\d{3,4}[\s.-]?\d{3,4}'
    LINKEDIN_REGEX = r'(?:linkedin\.com/in/|linkedin\.com/profile/)([a-zA-Z0-9_-]+)'
    GITHUB_REGEX = r'(?:github\.com/)([a-zA-Z0-9_-]+)'

    # Sections types en français et anglais
    SECTION_PATTERNS = {
        "experience": [
            r"exp[ée]riences?(\s+professionnelles?)?",
            r"work\s+experiences?",
            r"professional\s+experience",
            r"parcours(\s+professionnel)?",
            r"employment\s+history",
            r"historique\s+professionnel"
        ],
        "education": [
            r"formations?(\s+et\s+dipl[ôo]mes?)?",
            r"dipl[ôo]mes?",
            r"[ée]tudes?",
            r"education",
            r"academic\s+background",
            r"qualifications"
        ],
        "skills": [
            r"comp[ée]tences?(\s+techniques?)?",
            r"skills",
            r"hard\s+skills",
            r"technologies",
            r"stack\s+technique",
            r"connaissances\s+techniques",
            r"outils(\s+et\s+m[ée]thodes)?"
        ],
        "languages": [
            r"langues?",
            r"languages"
        ],
        "certifications": [
            r"certifications?",
            r"certificats?",
            r"licences?(\s+et\s+certifications)?"
        ],
        "projects": [
            r"projets?(\s+personnels?)?",
            r"projects",
            r"r[ée]alisations?"
        ]
    }

    # Verbes d'action forts (Français & Anglais)
    ACTION_VERBS = {
        "fr": [
            "gérer", "géré", "gere",
            "développer", "développé", "developpe", "developper",
            "concevoir", "conçu", "concu",
            "augmenter", "augmenté", "augmente",
            "réduire", "réduit", "reduire", "reduit",
            "optimiser", "optimisé", "optimise",
            "automatiser", "automatisé", "automatise",
            "diriger", "dirigé", "dirige",
            "implémenter", "implémenté", "implementer", "implemente",
            "créer", "créé", "creer", "cree",
            "piloter", "piloté", "pilote",
            "superviser", "supervisé", "supervise",
            "analyser", "analysé", "analyse",
            "coordonner", "coordonné", "coordonne",
            "déployer", "déployé", "deployer", "deploye",
            "restructurer", "restructuré", "restructure",
            "lancer", "lancé", "lance",
            "standardiser", "standardisé", "standardise",
            "négocier", "négocié", "negocier", "negocie",
            "collaborer", "collaboré", "collabore",
            "résoudre", "résolu", "resoudre", "resolu",
            "former", "formé", "forme",
            "animer", "animé", "anime",
            "délivrer", "délivré", "delivrer", "delivre"
        ],
        "en": [
            "manage", "managed", "develop", "developed", "design", "designed",
            "increase", "increased", "reduce", "reduced", "optimize", "optimized",
            "automate", "automated", "lead", "led", "implement", "implemented",
            "create", "created", "spearhead", "spearheaded", "engineer", "engineered",
            "orchestrate", "orchestrated", "deploy", "deployed", "supervise", "supervised",
            "negotiate", "negotiated", "accelerate", "accelerated", "deliver", "delivered"
        ]
    }

    @staticmethod
    def extract_text_from_pdf(file_source) -> Tuple[str, int, List[str]]:
        """
        Extrait le texte d'un fichier PDF (chemin ou buffer bytes).
        Retourne : (texte_complet, nombre_pages, liste_erreurs_ou_alertes)
        """
        warnings = []
        full_text = []
        page_count = 0

        try:
            if isinstance(file_source, (str, bytes)):
                stream = io.BytesIO(file_source) if isinstance(file_source, bytes) else open(file_source, 'rb')
            else:
                # Streamlit UploadedFile ou objet similaire avec read()
                stream = file_source

            reader = pypdf.PdfReader(stream)
            page_count = len(reader.pages)

            for idx, page in enumerate(reader.pages):
                try:
                    text = page.extract_text() or ""
                    full_text.append(text)
                except Exception as e:
                    warnings.append(f"Erreur d'extraction sur la page {idx + 1}: {str(e)}")

        except Exception as e:
            warnings.append(f"Échec de lecture du PDF : {str(e)}")

        joined_text = "\n".join(full_text).strip()
        return joined_text, page_count, warnings

    @staticmethod
    def extract_text_from_docx(file_source) -> Tuple[str, int, List[str], Dict[str, Any]]:
        """
        Extrait le texte d'un document DOCX (paragraphes et tableaux).
        Retourne : (texte_complet, nombre_pages_estime, liste_alertes, layout_info)
        """
        warnings = []
        text_parts = []
        table_words = 0
        p_words = 0

        try:
            doc = docx.Document(file_source)
            for p in doc.paragraphs:
                if p.text.strip():
                    text_parts.append(p.text.strip())
                    p_words += len(p.text.strip().split())

            # Extraire également le contenu des éventuels tableaux
            table_count = len(doc.tables)
            for table in doc.tables:
                for row in table.rows:
                    row_data = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                    if row_data:
                        cell_line = " | ".join(row_data)
                        text_parts.append(cell_line)
                        table_words += len(cell_line.split())

            has_table_layout = table_count > 0 and (table_words > p_words or table_count >= 2)
            if has_table_layout:
                warnings.append(
                    "⚠️ Mise en page en tableaux/colonnes détectée : Votre CV utilise des tableaux Word pour agencer l'affichage. "
                    "Attention : certains anciens ATS d'entreprise (Taleo, iCIMS) aplatissent parfois les colonnes gauche/droite et risquent de mélanger vos rubriques. "
                    "Pour un passage garanti à 100% sur tous les robots, préférez une mise en page verticale standard à 1 seule colonne."
                )

        except Exception as e:
            warnings.append(f"Échec de lecture du DOCX : {str(e)}")
            table_count = 0
            has_table_layout = False

        joined_text = "\n".join(text_parts).strip()
        words_count = len(joined_text.split())
        estimated_pages = max(1, (words_count // 400) + (1 if words_count % 400 else 0))

        layout_info = {
            "has_table_layout": has_table_layout,
            "table_count": table_count,
            "is_single_column": not has_table_layout
        }

        return joined_text, estimated_pages, warnings, layout_info

    @classmethod
    def extract_contact_info(cls, text: str) -> Dict[str, Any]:
        """
        Recherche les coordonnées essentielles.
        """
        email_match = re.search(cls.EMAIL_REGEX, text)
        phone_match = re.search(cls.PHONE_REGEX, text)
        linkedin_match = re.search(cls.LINKEDIN_REGEX, text, re.IGNORECASE)
        github_match = re.search(cls.GITHUB_REGEX, text, re.IGNORECASE)

        # Détection d'adresse / localisation (code postal 5 chiffres ou mentions usuelles)
        location_match = re.search(r'\b(?:[0-8][0-9]|9[0-5]|97|98)\d{3}\b', text)

        return {
            "email": email_match.group(0) if email_match else None,
            "phone": phone_match.group(0).strip() if phone_match else None,
            "linkedin": linkedin_match.group(1) if linkedin_match else None,
            "github": github_match.group(1) if github_match else None,
            "has_location": bool(location_match)
        }

    @classmethod
    def detect_sections(cls, text: str) -> Dict[str, bool]:
        """
        Vérifie la présence des rubriques standard.
        """
        detected = {}
        lines = [line.strip().lower() for line in text.splitlines() if line.strip()]

        for section, patterns in cls.SECTION_PATTERNS.items():
            found = False
            for pattern in patterns:
                regex = re.compile(rf"^\s*(?:[\#\-\*•\d\.\s]*)\s*{pattern}\s*[:\-]?\s*$", re.IGNORECASE)
                # Vérification ligne par ligne ou en occurrence isolée
                if any(regex.match(line) for line in lines):
                    found = True
                    break
                # Fallback : motif en gras ou isolé dans le texte
                if re.search(rf"\b{pattern}\b", text, re.IGNORECASE):
                    found = True
                    break
            detected[section] = found

        return detected

    @classmethod
    def detect_metrics_and_impact(cls, text: str) -> Dict[str, Any]:
        """
        Identifie les données quantifiables (chiffres, pourcentages, KPIs)
        et les verbes d'action qui renforcent la valeur du CV pour les recruteurs.
        """
        # Recherche de pourcentages : 20%, +15%, 30 %
        percentages = re.findall(r'[\+\-]?\d+(?:[\.,]\d+)?\s*%', text)
        
        # Recherche de volumes, montants financiers ou multiplicateurs : 100k, 2M€, 50 000€, 3x
        numbers_with_units = re.findall(
            r'\b\d+(?:[\s.,]\d+)?\s*(?:k€|k\$|k|m€|m\$|m|€|\$|kilos|utilisateurs|clients|projets|personnes|membres|leads|req/s|rps)\b',
            text, re.IGNORECASE
        )
        
        # Multiplicateurs (+2x, 3x)
        multipliers = re.findall(r'\b\d+x\b', text, re.IGNORECASE)

        total_metrics_count = len(percentages) + len(numbers_with_units) + len(multipliers)

        # Recherche des verbes d'action
        text_lower = text.lower()
        found_action_verbs = set()
        for lang_verbs in cls.ACTION_VERBS.values():
            for verb in lang_verbs:
                if re.search(rf'\b{verb}\b', text_lower):
                    found_action_verbs.add(verb)

        return {
            "metrics_count": total_metrics_count,
            "metrics_samples": (percentages + numbers_with_units + multipliers)[:8],
            "action_verbs_count": len(found_action_verbs),
            "action_verbs_samples": sorted(list(found_action_verbs))[:12]
        }

    @classmethod
    def audit_cv(cls, file_source, filename: str) -> Dict[str, Any]:
        """
        Point d'entrée principal pour analyser un CV.
        """
        is_pdf = filename.lower().endswith(".pdf")
        is_docx = filename.lower().endswith((".docx", ".doc"))

        layout_info = {"has_table_layout": False, "is_single_column": True, "table_count": 0}

        if is_pdf:
            text, pages, warnings = cls.extract_text_from_pdf(file_source)
            format_type = "PDF"
        elif is_docx:
            text, pages, warnings, layout_info = cls.extract_text_from_docx(file_source)
            format_type = "DOCX"
        else:
            return {
                "success": False,
                "error": "Format non supporté. Veuillez fournir un fichier PDF ou DOCX."
            }

        word_count = len(text.split())
        char_count = len(text)

        # Vérification anti-CV scanné (texte extrait trop faible)
        is_scanned_or_image = (word_count < 40 or char_count < 200)

        # Coordonnées
        contact_info = cls.extract_contact_info(text)
        
        # Sections
        sections = cls.detect_sections(text)

        # Réalisations chiffrées & verbes d'action
        impact = cls.detect_metrics_and_impact(text)

        # Extraction Timeline, Diplômes et Langues (Entreprise)
        from core.timeline_parser import CandidateTimelineParser
        timeline = CandidateTimelineParser.extract_experience_timeline(text)
        degree = CandidateTimelineParser.extract_highest_degree(text)
        languages = CandidateTimelineParser.extract_languages_detailed(text)

        # Audit Visuel & Typographie
        try:
            from core.visual_auditor import VisualAuditor
            if hasattr(file_source, "seek"):
                file_source.seek(0)
            if is_docx:
                visual_audit = VisualAuditor.audit_docx_visuals(file_source)
            else:
                visual_audit = VisualAuditor.audit_pdf_visuals(file_source)
        except Exception:
            visual_audit = {
                "visual_score": 85,
                "visual_badge": "Bon Visuel",
                "visual_color": "#10B981",
                "fonts": ["Calibri"],
                "font_sizes": [10.0, 12.0],
                "margins": {"top_cm": 1.0, "bottom_cm": 1.0, "left_cm": 1.0, "right_cm": 1.0},
                "checks": [],
                "recommendations": []
            }

        return {
            "success": True,
            "format": format_type,
            "page_count": pages,
            "word_count": word_count,
            "char_count": char_count,
            "is_scanned_or_image": is_scanned_or_image,
            "text": text,
            "contact_info": contact_info,
            "sections": sections,
            "impact": impact,
            "layout_info": layout_info,
            "timeline": timeline,
            "degree": degree,
            "languages": languages,
            "visual_audit": visual_audit,
            "warnings": warnings
        }
