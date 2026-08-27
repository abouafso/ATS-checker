import os
import docx

def create_sample_docx(output_path: str):
    doc = docx.Document()
    doc.add_heading("Jean Dupont", 0)
    doc.add_paragraph("Développeur Full Stack Senior | Paris, France")
    doc.add_paragraph("Email: jean.dupont@email.com | Téléphone: 06 12 34 56 78")
    doc.add_paragraph("LinkedIn: linkedin.com/in/jeandupont | GitHub: github.com/jeandupont")

    doc.add_heading("Expériences Professionnelles", level=1)
    
    p1 = doc.add_paragraph()
    p1.add_run("Lead Développeur Python & React").bold = True
    p1.add_run(" - TechCorp (2021 - Présent)\n")
    p1.add_run("• Conçu et déployé une architecture microservices avec Python, FastAPI et Docker\n")
    p1.add_run("• Optimisé les performances des requêtes PostgreSQL, réduisant la latence de 35%\n")
    p1.add_run("• Dirigé une équipe de 6 développeurs en appliquant la méthodologie Agile Scrum\n")
    p1.add_run("• Automatisé les tests et déploiements continus via CI/CD et GitHub Actions\n")
    p1.add_run("• Géré un trafic de plus de 500k utilisateurs actifs par mois")

    p2 = doc.add_paragraph()
    p2.add_run("Développeur Web Full Stack").bold = True
    p2.add_run(" - StartupStudio (2018 - 2021)\n")
    p2.add_run("• Développé des applications web responsives avec React, TypeScript et Node.js\n")
    p2.add_run("• Implémenté des APIs REST sécurisées avec authentification JWT\n")
    p2.add_run("• Augmenté le taux de conversion de 20% grâce à une refonte de l'interface utilisateur\n")
    p2.add_run("• Collaboré avec les équipes produit et design")

    doc.add_heading("Formations et Diplômes", level=1)
    doc.add_paragraph("Master en Informatique & Génie Logiciel - Université de Paris (2018)\nLicence Informatique - Université de Paris (2016)")

    doc.add_heading("Compétences Techniques", level=1)
    doc.add_paragraph("• Langages: Python, JavaScript, TypeScript, SQL, HTML, CSS\n"
                      "• Frameworks: FastAPI, Django, React, Node.js, Express\n"
                      "• Bases de données: PostgreSQL, Redis, MongoDB\n"
                      "• DevOps & Outils: Docker, Git, CI/CD, Linux, Jira\n"
                      "• Méthodologies: Agile, Scrum, TDD")

    doc.add_heading("Langues", level=1)
    doc.add_paragraph("• Français: Langue maternelle\n• Anglais: Courant (C1)")

    doc.save(output_path)
    print(f"Sample DOCX créé : {output_path}")

def create_sample_pdf(output_path: str):
    from fpdf import FPDF

    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)
    
    # En-tête
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, "Jean Dupont", ln=True)
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 6, "Developpeur Full Stack Senior - Paris, France", ln=True)
    pdf.cell(0, 6, "Email: jean.dupont@email.com | Tel: 06 12 34 56 78", ln=True)
    pdf.cell(0, 6, "LinkedIn: linkedin.com/in/jeandupont | GitHub: github.com/jeandupont", ln=True)
    pdf.ln(5)

    # Expériences
    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 8, "Experiences Professionnelles", ln=True)
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 6, "Lead Developpeur Python & React - TechCorp (2021 - Present)", ln=True)
    pdf.set_font("Helvetica", "", 10)
    pdf.multi_cell(0, 5, "- Concu et deploye une architecture microservices avec Python, FastAPI et Docker\n"
                         "- Optimise les performances des requetes PostgreSQL, reduisant la latence de 35%\n"
                         "- Dirige une equipe de 6 developpeurs en appliquant la methodologie Agile Scrum\n"
                         "- Automatise les tests et deploiements continus via CI/CD et GitHub Actions\n"
                         "- Gere un trafic de plus de 500k utilisateurs actifs par mois")
    pdf.ln(3)

    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 6, "Developpeur Web Full Stack - StartupStudio (2018 - 2021)", ln=True)
    pdf.set_font("Helvetica", "", 10)
    pdf.multi_cell(0, 5, "- Developpe des applications web responsives avec React, TypeScript et Node.js\n"
                         "- Implemente des APIs REST securisees avec authentification JWT\n"
                         "- Augmente le taux de conversion de 20% grace a une refonte de l'interface\n"
                         "- Collabore avec les equipes produit et design")
    pdf.ln(5)

    # Formations
    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 8, "Formations et Diplomes", ln=True)
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 6, "Master en Informatique & Genie Logiciel - Universite de Paris (2018)", ln=True)
    pdf.cell(0, 6, "Licence Informatique - Universite de Paris (2016)", ln=True)
    pdf.ln(5)

    # Compétences
    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 8, "Competences Techniques", ln=True)
    pdf.set_font("Helvetica", "", 10)
    pdf.multi_cell(0, 5, "- Langages: Python, JavaScript, TypeScript, SQL, HTML, CSS\n"
                         "- Frameworks: FastAPI, Django, React, Node.js, Express\n"
                         "- Bases de donnees: PostgreSQL, Redis, MongoDB\n"
                         "- DevOps & Outils: Docker, Git, CI/CD, Linux, Jira\n"
                         "- Methodologies: Agile, Scrum, TDD")
    pdf.ln(5)

    # Langues
    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 8, "Langues", ln=True)
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 6, "Francais: Langue maternelle | Anglais: Courant (C1)", ln=True)

    pdf.output(output_path)
    print(f"Sample PDF créé : {output_path}")

def create_sample_job(output_path: str):
    job_content = """Nous recherchons un Développeur Full Stack Python / React (H/F).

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
- Autonomie, esprit d'équipe et rigueur technique"""

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(job_content)
    print(f"Sample Offre créée : {output_path}")

if __name__ == "__main__":
    os.makedirs("samples", exist_ok=True)
    create_sample_docx("samples/cv_exemple_jean_dupont.docx")
    create_sample_pdf("samples/cv_exemple_jean_dupont.pdf")
    create_sample_job("samples/offre_fullstack.txt")
