#!/usr/bin/env python3
import sys
import argparse
from core.analyzer import OpenATSAnalyzer

def main():
    parser = argparse.ArgumentParser(description="OpenATS : Checker ATS local, objectif et transparent.")
    parser.add_argument("--cv", required=True, help="Chemin vers le fichier CV (PDF ou DOCX)")
    parser.add_argument("--job", required=False, help="Chemin vers un fichier texte contenant la fiche de poste")
    parser.add_argument("--job-text", required=False, help="Texte brut de la fiche de poste")

    args = parser.parse_args()

    job_content = ""
    if args.job:
        with open(args.job, "r", encoding="utf-8") as f:
            job_content = f.read()
    elif args.job_text:
        job_content = args.job_text
    else:
        print("Note : Aucune offre d'emploi fournie. Audit structurel seul.")

    analyzer = OpenATSAnalyzer()
    print(f"\n🔍 Analyse en cours pour : {args.cv} ...")
    
    with open(args.cv, "rb") as f:
        result = analyzer.analyze(f, args.cv, job_content)

    if not result.get("success"):
        print(f"❌ Erreur : {result.get('error')}")
        sys.exit(1)

    scoring = result["scoring"]
    enterprise = result.get("enterprise", {})
    resume_audit = result.get("resume_audit", {})
    job_reqs = result.get("job_requirements", {})

    print("\n" + "=" * 60)
    print("🏢 SIMULATION ATS D'ENTREPRISE (Workday / Taleo / Greenhouse)")
    print("=" * 60)
    print(f"VERDICT RECRUTEUR : {enterprise.get('verdict_label', 'N/A')}")
    print(f"Motif : {enterprise.get('verdict_explanation', '')}")
    print("-" * 60)
    print("🚦 FILTRES ÉLIMINATOIRES (KNOCKOUT RULES) :")
    for chk in enterprise.get("knockout_checks", []):
        icon = "✅" if chk["status"] == "PASS" else ("⚠️" if chk["status"] == "WARN" else "❌")
        print(f"  {icon} {chk['rule']} : {chk['status']}")
        print(f"     • Requis : {chk['required']} | Candidat : {chk['candidate']}")
        print(f"     • Détail : {chk['details']}")

    # Profil candidat extrait
    print("-" * 60)
    cand_deg = resume_audit.get("degree", {})
    cand_time = resume_audit.get("timeline", {})
    layout = resume_audit.get("layout_info", {})
    print("👤 FICHE CANDIDAT EXTRAITE PAR L'ATS :")
    print(f"  • Diplôme standardisé : {cand_deg.get('degree_label', 'N/A')}")
    print(f"  • Séniorité calculée  : {cand_time.get('seniority_badge', 'N/A')} ({cand_time.get('total_estimated_years', 0)} ans cumulés)")
    if layout.get("has_table_layout"):
        print("  • ⚠️ Structure du document : Mise en page en tableaux détectée (Risque de confusion de lecture pour certains ATS)")
    else:
        print("  • Structure du document : Texte linéaire standard (Optimal pour ATS)")

    # Compétences Must-Have vs Nice-to-Have
    s_matrix = enterprise.get("skills_matrix", {})
    print("-" * 60)
    print(f"🎯 MATRICE DES COMPÉTENCES (Score pondéré : {s_matrix.get('weighted_skill_score', 0)}%) :")
    print(f"  • Must-Have (Obligatoires) : {s_matrix.get('must_coverage_pct', 0)}% couverts")
    if s_matrix.get("matched_must"):
        print(f"     ✅ Trouvées : {', '.join(s_matrix['matched_must'])}")
    if s_matrix.get("missing_must"):
        print(f"     ❌ Manquantes : {', '.join(s_matrix['missing_must'])}")

    if s_matrix.get("nice_to_have_count", 0) > 0:
        print(f"  • Nice-to-Have (Atouts)    : {s_matrix.get('nice_coverage_pct', 0)}% couverts")
        if s_matrix.get("matched_nice"):
            print(f"     ✅ Trouvées : {', '.join(s_matrix['matched_nice'])}")
        if s_matrix.get("missing_nice"):
            print(f"     ➕ Manquantes (Atouts) : {', '.join(s_matrix['missing_nice'])}")

    print("\n" + "=" * 60)
    print(f"📊 SCORE ATS GLOBAL DE COMPATIBILITÉ : {scoring['total_score']} / 100")
    print(f"Statut : {scoring['status_label']}")
    print("=" * 60)

    print("\n📋 DÉTAIL DU BARÈME TRANSPARENT :")
    for category, data in scoring["breakdown"].items():
        print(f"  • {category.replace('_', ' ').capitalize()} : {data['score']}/{data['max']} pts")
        for detail in data["details"]:
            status_icon = "✅" if detail["status"] == "pass" else ("⚠️" if detail["status"] == "partial" else "❌")
            print(f"     {status_icon} {detail['label']} ({detail['points']}/{detail['max']} pts)")

    print("\n💡 RECOMMANDATIONS D'OPTIMISATION :")
    for rec in scoring["recommendations"]:
        print(f"  [{rec['category']}] {rec['message']}")

    # Alerte spécifique layout si présente
    for w in resume_audit.get("warnings", []):
        if "tableaux" in w.lower():
            print(f"\n[Alerte Technique] {w}")

    print("\n" + "=" * 60 + "\n")

if __name__ == "__main__":
    main()

