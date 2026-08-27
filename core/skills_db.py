"""
Base de données des compétences techniques, fonctionnelles et soft skills (FR / EN).
Inclut les alias et synonymes courants pour un matching ATS intelligent.
"""

COMMON_SKILLS_DB = {
    # Langages de programmation
    "python": {"category": "Langages", "aliases": ["python3", "py"]},
    "javascript": {"category": "Langages", "aliases": ["js", "es6", "ecmascript"]},
    "typescript": {"category": "Langages", "aliases": ["ts"]},
    "java": {"category": "Langages", "aliases": ["java 8", "java 11", "java 17", "java 21"]},
    "c++": {"category": "Langages", "aliases": ["cpp", "c plus plus"]},
    "c#": {"category": "Langages", "aliases": ["csharp", "c sharp", ".net"]},
    "php": {"category": "Langages", "aliases": ["php7", "php8"]},
    "ruby": {"category": "Langages", "aliases": ["ruby on rails", "rails"]},
    "go": {"category": "Langages", "aliases": ["golang"]},
    "rust": {"category": "Langages", "aliases": []},
    "swift": {"category": "Langages", "aliases": ["ios"]},
    "kotlin": {"category": "Langages", "aliases": ["android"]},
    "sql": {"category": "Langages", "aliases": ["pl/sql", "t-sql"]},
    "r": {"category": "Langages", "aliases": ["r programming", "langage r", "r studio", "rstudio"]},
    "html": {"category": "Frontend", "aliases": ["html5"]},
    "css": {"category": "Frontend", "aliases": ["css3", "sass", "scss", "less"]},

    # Frameworks Web & Frontend
    "react": {"category": "Frontend", "aliases": ["reactjs", "react.js"]},
    "angular": {"category": "Frontend", "aliases": ["angularjs", "angular 2+"]},
    "vue": {"category": "Frontend", "aliases": ["vuejs", "vue.js", "vue 3"]},
    "next.js": {"category": "Frontend", "aliases": ["nextjs", "next"]},
    "nuxt": {"category": "Frontend", "aliases": ["nuxtjs"]},
    "tailwind": {"category": "Frontend", "aliases": ["tailwindcss", "tailwind css"]},
    "bootstrap": {"category": "Frontend", "aliases": []},
    "svelte": {"category": "Frontend", "aliases": ["sveltekit"]},

    # Frameworks Backend
    "node.js": {"category": "Backend", "aliases": ["nodejs", "node"]},
    "express": {"category": "Backend", "aliases": ["express.js", "expressjs"]},
    "django": {"category": "Backend", "aliases": []},
    "flask": {"category": "Backend", "aliases": []},
    "fastapi": {"category": "Backend", "aliases": []},
    "spring": {"category": "Backend", "aliases": ["spring boot", "springboot"]},
    "laravel": {"category": "Backend", "aliases": []},
    "symfony": {"category": "Backend", "aliases": []},
    "nest.js": {"category": "Backend", "aliases": ["nestjs"]},
    "asp.net": {"category": "Backend", "aliases": ["asp.net core", ".net core"]},

    # Bases de données
    "postgresql": {"category": "Base de données", "aliases": ["postgres", "pgsql"]},
    "mysql": {"category": "Base de données", "aliases": ["mariadb"]},
    "mongodb": {"category": "Base de données", "aliases": ["mongo"]},
    "redis": {"category": "Base de données", "aliases": []},
    "oracle": {"category": "Base de données", "aliases": ["oracle db"]},
    "elasticsearch": {"category": "Base de données", "aliases": ["elastic search", "opensearch"]},
    "dynamodb": {"category": "Base de données", "aliases": []},
    "cassandra": {"category": "Base de données", "aliases": []},
    "firebase": {"category": "Base de données", "aliases": ["firestore"]},
    "supabase": {"category": "Base de données", "aliases": []},
    "neo4j": {"category": "Base de données", "aliases": ["graph database"]},

    # Cloud & DevOps
    "docker": {"category": "DevOps", "aliases": ["container", "conteneurisation", "docker compose"]},
    "kubernetes": {"category": "DevOps", "aliases": ["k8s"]},
    "aws": {"category": "Cloud", "aliases": ["amazon web services", "ec2", "s3", "lambda"]},
    "azure": {"category": "Cloud", "aliases": ["microsoft azure"]},
    "gcp": {"category": "Cloud", "aliases": ["google cloud", "google cloud platform"]},
    "terraform": {"category": "DevOps", "aliases": ["iac", "infrastructure as code"]},
    "ansible": {"category": "DevOps", "aliases": []},
    "ci/cd": {"category": "DevOps", "aliases": ["continuous integration", "github actions", "gitlab ci", "jenkins", "circleci"]},
    "linux": {"category": "Système", "aliases": ["ubuntu", "debian", "centos", "redhat", "bash", "shell"]},
    "git": {"category": "Outils", "aliases": ["github", "gitlab", "bitbucket"]},

    # IA, Data & Machine Learning
    "machine learning": {"category": "Data & IA", "aliases": ["ml", "apprentissage automatique"]},
    "deep learning": {"category": "Data & IA", "aliases": ["réseaux de neurones", "neural networks"]},
    "nlp": {"category": "Data & IA", "aliases": ["natural language processing", "traitement du langage naturel"]},
    "computer vision": {"category": "Data & IA", "aliases": ["vision par ordinateur", "opencv"]},
    "pytorch": {"category": "Data & IA", "aliases": []},
    "tensorflow": {"category": "Data & IA", "aliases": ["keras"]},
    "scikit-learn": {"category": "Data & IA", "aliases": ["sklearn"]},
    "pandas": {"category": "Data & IA", "aliases": []},
    "numpy": {"category": "Data & IA", "aliases": []},
    "spark": {"category": "Data & IA", "aliases": ["apache spark", "pyspark"]},
    "kafka": {"category": "Data & IA", "aliases": ["apache kafka"]},
    "airflow": {"category": "Data & IA", "aliases": ["apache airflow"]},
    "power bi": {"category": "Data & IA", "aliases": ["powerbi"]},
    "tableau": {"category": "Data & IA", "aliases": []},
    "llm": {"category": "Data & IA", "aliases": ["genai", "ia générative", "langchain", "llamaindex", "openai", "rag"]},

    # Sécurité & Réseau
    "cybersécurité": {"category": "Sécurité", "aliases": ["cybersecurity", "sécurité informatique", "infosec", "pentest", "soc", "siem", "owasp", "iso 27001"]},
    "microsoft purview": {"category": "Sécurité", "aliases": ["purview", "endpoint dlp", "edge dlp", "microsoft 365 security"]},
    "dlp": {"category": "Sécurité", "aliases": ["data loss prevention", "prévention des fuites de données", "data protection", "protection des données"]},
    "cloud security": {"category": "Sécurité", "aliases": ["sécurité cloud", "iam", "cloud security posture"]},
    "sdn": {"category": "Réseau", "aliases": ["software defined networking", "onos", "openflow", "mininet"]},

    # Méthodologies & Gestion de projet
    "agile": {"category": "Méthodologie", "aliases": ["scrum", "kanban", "sprint", "standup"]},
    "jira": {"category": "Outils", "aliases": ["confluence", "atlassian"]},
    "trello": {"category": "Outils", "aliases": []},
    "notion": {"category": "Outils", "aliases": []},
    "lean": {"category": "Méthodologie", "aliases": ["six sigma"]},
    "gestion de projet": {"category": "Gestion", "aliases": ["project management", "pmp", "prince2"]},
    "pmo": {"category": "Gestion", "aliases": []},

    # Soft Skills essentiels recherchés
    "communication": {"category": "Soft Skills", "aliases": ["aisance relationnelle", "oral communication", "written communication"]},
    "travail en équipe": {"category": "Soft Skills", "aliases": ["esprit d'équipe", "teamwork", "collaboration", "team player"]},
    "résolution de problèmes": {"category": "Soft Skills", "aliases": ["problem solving", "analyse critique", "pensée critique"]},
    "autonomie": {"category": "Soft Skills", "aliases": ["autonome", "proactivité", "proactif", "initiative"]},
    "adaptabilité": {"category": "Soft Skills", "aliases": ["flexibilité", "adaptable", "agilité"]},
    "leadership": {"category": "Soft Skills", "aliases": ["management", "mentorat", "mentoring", "encadrement"]}
}

def get_all_skill_terms():
    """
    Retourne la liste de tous les termes et alias indexés pour la recherche rapide.
    """
    terms = {}
    for canonical, info in COMMON_SKILLS_DB.items():
        terms[canonical.lower()] = canonical
        for alias in info.get("aliases", []):
            terms[alias.lower()] = canonical
    return terms
