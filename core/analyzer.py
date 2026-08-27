from typing import Dict, Any
from core.parser import ResumeParser
from core.matcher import ResumeJobMatcher
from core.scorer import OpenATSScorer
from core.job_parser import EnterpriseJobParser
from core.enterprise_scorer import EnterpriseATSScorer

class OpenATSAnalyzer:
    """
    Orchestre l'ensemble du pipeline d'analyse :
    1. Parsing & audit structurel du CV (avec Timeline, Diplôme et Layout)
    2. Extraction & matching des compétences/mots-clés avec l'offre d'emploi
    3. Calcul du score objectif et génération des recommandations
    4. Simulation ATS d'Entreprise : Knockout Rules, Must-Have vs Nice-to-Have, Verdict recruteur
    """

    def __init__(self):
        self.matcher = ResumeJobMatcher()

    def analyze(self, cv_source, filename: str, job_description: str) -> Dict[str, Any]:
        # 1. Audit CV (Texte, Sections, Timeline, Diplômes, Layout)
        resume_audit = ResumeParser.audit_cv(cv_source, filename)
        if not resume_audit.get("success", False):
            return {
                "success": False,
                "error": resume_audit.get("error", "Erreur lors de la lecture du fichier.")
            }

        resume_text = resume_audit.get("text", "")
        
        # 2. Matching avec la fiche de poste
        match_audit = self.matcher.match(resume_text, job_description)

        # 3. Calcul du score transparent
        scoring_audit = OpenATSScorer.compute_score(resume_audit, match_audit)

        # 4. Simulation ATS Entreprise (Workday, Taleo, Greenhouse)
        job_requirements = EnterpriseJobParser.parse_job_requirements(job_description)
        enterprise_evaluation = EnterpriseATSScorer.evaluate_candidate(
            resume_audit,
            job_requirements,
            match_audit
        )

        return {
            "success": True,
            "filename": filename,
            "resume_audit": resume_audit,
            "match_audit": match_audit,
            "scoring": scoring_audit,
            "job_requirements": job_requirements,
            "enterprise": enterprise_evaluation
        }

