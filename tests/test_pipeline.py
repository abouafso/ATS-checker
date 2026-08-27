import unittest
import io
from core.parser import ResumeParser
from core.matcher import ResumeJobMatcher
from core.scorer import OpenATSScorer
from core.analyzer import OpenATSAnalyzer

SAMPLE_CV_TEXT = """
Jean Dupont
Développeur Full Stack Senior
Email: jean.dupont@email.com
Téléphone: 06 12 34 56 78
LinkedIn: linkedin.com/in/jeandupont
GitHub: github.com/jeandupont
Paris, France

Expériences Professionnelles
Lead Développeur Python & React - TechCorp (2021 - Présent)
- Conçu et déployé une architecture microservices avec Python, FastAPI et Docker
- Optimisé les performances des requêtes PostgreSQL, réduisant la latence de 35%
- Dirigé une équipe de 6 développeurs en appliquant la méthodologie Agile Scrum
- Automatisé les tests et déploiements continus via CI/CD et GitHub Actions
- Géré un trafic de plus de 500k utilisateurs actifs par mois

Développeur Web Full Stack - StartupStudio (2018 - 2021)
- Développé des applications web responsives avec React, TypeScript et Node.js
- Implémenté des APIs REST sécurisées avec authentification JWT
- Augmenté le taux de conversion de 20% grâce à une refonte de l'interface utilisateur
- Collaboré avec les équipes produit et design (Figma)

Formations et Diplômes
Master en Informatique & Génie Logiciel - Université de Paris (2018)
Licence Informatique - Université de Paris (2016)

Compétences Techniques
- Langages: Python, JavaScript, TypeScript, SQL, HTML, CSS
- Frameworks: FastAPI, Django, React, Node.js, Express
- Bases de données: PostgreSQL, Redis, MongoDB
- DevOps & Outils: Docker, Git, CI/CD, Linux, Jira
- Méthodologies: Agile, Scrum, TDD

Langues
- Français: Langue maternelle
- Anglais: Courant (C1)
"""

SAMPLE_JOB_TEXT = """
Nous recherchons un Développeur Full Stack Python / React (H/F).
Missions :
- Concevoir et développer des API performantes avec FastAPI ou Django
- Développer des interfaces modernes et réactives sous React / TypeScript
- Mettre en place des pipelines CI/CD avec Docker et GitHub Actions
- Optimiser les requêtes PostgreSQL et gérer le cache Redis
- Travailler en méthodologie Agile / Scrum avec l'équipe produit

Profil recherché :
- Au moins 3 ans d'expérience en développement web
- Maîtrise de Python, React, PostgreSQL, Docker, Git
- Connaissance de Kubernetes et AWS est un plus
- Autonomie, esprit d'équipe et rigueur technique
"""

class TestOpenATS(unittest.TestCase):

    def test_contact_extraction(self):
        contact = ResumeParser.extract_contact_info(SAMPLE_CV_TEXT)
        self.assertEqual(contact["email"], "jean.dupont@email.com")
        self.assertIn("06 12 34 56 78", contact["phone"])
        self.assertEqual(contact["linkedin"], "jeandupont")
        self.assertEqual(contact["github"], "jeandupont")

    def test_section_detection(self):
        sections = ResumeParser.detect_sections(SAMPLE_CV_TEXT)
        self.assertTrue(sections["experience"], "La rubrique Experience devrait être détectée")
        self.assertTrue(sections["education"], "La rubrique Formation devrait être détectée")
        self.assertTrue(sections["skills"], "La rubrique Compétences devrait être détectée")
        self.assertTrue(sections["languages"], "La rubrique Langues devrait être détectée")

    def test_metrics_and_impact(self):
        impact = ResumeParser.detect_metrics_and_impact(SAMPLE_CV_TEXT)
        self.assertGreaterEqual(impact["metrics_count"], 3, "Au moins 3 métriques chiffrées attendues")
        self.assertGreaterEqual(impact["action_verbs_count"], 4, "Au moins 4 verbes d'action attendus")

    def test_skills_matching(self):
        matcher = ResumeJobMatcher()
        match_result = matcher.match(SAMPLE_CV_TEXT, SAMPLE_JOB_TEXT)
        
        # Vérifier que les compétences communes sont bien repérées
        matched_keys = set(match_result["matched_skills"].keys())
        self.assertIn("python", matched_keys)
        self.assertIn("react", matched_keys)
        self.assertIn("docker", matched_keys)
        self.assertIn("postgresql", matched_keys)
        self.assertIn("fastapi", matched_keys)

        # Vérifier que Kubernetes et AWS sont identifiés comme manquants
        missing_keys = set(match_result["missing_skills"].keys())
        self.assertIn("kubernetes", missing_keys)
        self.assertIn("aws", missing_keys)

        self.assertGreater(match_result["semantic_score"], 15.0)

    def test_scoring_engine(self):
        analyzer = OpenATSAnalyzer()
        # Mock audit
        resume_audit = {
            "success": True,
            "format": "TEXT",
            "page_count": 1,
            "word_count": len(SAMPLE_CV_TEXT.split()),
            "char_count": len(SAMPLE_CV_TEXT),
            "is_scanned_or_image": False,
            "text": SAMPLE_CV_TEXT,
            "contact_info": ResumeParser.extract_contact_info(SAMPLE_CV_TEXT),
            "sections": ResumeParser.detect_sections(SAMPLE_CV_TEXT),
            "impact": ResumeParser.detect_metrics_and_impact(SAMPLE_CV_TEXT),
            "warnings": []
        }
        matcher = ResumeJobMatcher()
        match_audit = matcher.match(SAMPLE_CV_TEXT, SAMPLE_JOB_TEXT)
        
        score_result = OpenATSScorer.compute_score(resume_audit, match_audit)
        self.assertGreater(score_result["total_score"], 70, "Un CV très qualifié devrait obtenir un score élevé")
        self.assertIn("recommendations", score_result)

    def test_real_files_parsing(self):
        import os
        analyzer = OpenATSAnalyzer()
        
        pdf_path = "samples/cv_exemple_jean_dupont.pdf"
        docx_path = "samples/cv_exemple_jean_dupont.docx"
        
        if os.path.exists(pdf_path):
            with open(pdf_path, "rb") as f:
                res_pdf = analyzer.analyze(f, pdf_path, SAMPLE_JOB_TEXT)
            self.assertTrue(res_pdf["success"])
            self.assertEqual(res_pdf["resume_audit"]["format"], "PDF")
            self.assertGreater(res_pdf["scoring"]["total_score"], 60)

        if os.path.exists(docx_path):
            with open(docx_path, "rb") as f:
                res_docx = analyzer.analyze(f, docx_path, SAMPLE_JOB_TEXT)
            self.assertTrue(res_docx["success"])
            self.assertEqual(res_docx["resume_audit"]["format"], "DOCX")
            self.assertGreater(res_docx["scoring"]["total_score"], 60)

    def test_enterprise_evaluation(self):
        from core.job_parser import EnterpriseJobParser
        from core.timeline_parser import CandidateTimelineParser
        from core.enterprise_scorer import EnterpriseATSScorer
        
        # Test Job Requirements Parser
        job_reqs = EnterpriseJobParser.parse_job_requirements(SAMPLE_JOB_TEXT)
        self.assertEqual(job_reqs["experience"]["min_years"], 3)
        self.assertIn("kubernetes", job_reqs["skills"]["nice_to_have"])
        self.assertIn("aws", job_reqs["skills"]["nice_to_have"])
        self.assertIn("python", job_reqs["skills"]["must_have"])

        # Test Candidate Timeline Parser
        timeline = CandidateTimelineParser.extract_experience_timeline(SAMPLE_CV_TEXT)
        self.assertGreaterEqual(timeline["total_estimated_years"], 3.0)
        degree = CandidateTimelineParser.extract_highest_degree(SAMPLE_CV_TEXT)
        self.assertEqual(degree["numeric_level"], 5)

        # Test End-to-End Enterprise Evaluation
        analyzer = OpenATSAnalyzer()
        with open("samples/cv_exemple_jean_dupont.docx", "rb") as f:
            res = analyzer.analyze(f, "samples/cv_exemple_jean_dupont.docx", SAMPLE_JOB_TEXT)
        
        self.assertIn("enterprise", res)
        self.assertIn("verdict", res["enterprise"])
        self.assertIn(res["enterprise"]["verdict"], ["SHORTLIST", "REVIEW", "AUTO-REJECT"])
        self.assertGreater(len(res["enterprise"]["knockout_checks"]), 0)

if __name__ == "__main__":
    unittest.main()
