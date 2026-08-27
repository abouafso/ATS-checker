from typing import Dict, Any, List

class EnterpriseATSScorer:
    """
    Simulateur de décision pour ATS d'Entreprise (Workday, Taleo, Greenhouse, Lever).
    Applique les règles éliminatoires (Knockout), la pondération Must-Have vs Nice-to-Have,
    et génère la Candidate Card avec le verdict recruteur.
    """

    @classmethod
    def evaluate_candidate(cls, resume_audit: Dict[str, Any], job_reqs: Dict[str, Any], match_audit: Dict[str, Any]) -> Dict[str, Any]:
        """
        Évalue le candidat selon les règles strictes d'un ATS d'entreprise.
        """
        knockout_checks = []
        has_knockout_failure = False

        # ==========================================
        # 1. Filtre Éliminatoire : Années d'expérience
        # ==========================================
        job_exp = job_reqs.get("experience", {})
        min_years_required = job_exp.get("min_years", 0)
        candidate_timeline = resume_audit.get("timeline", {})
        cand_years = candidate_timeline.get("total_estimated_years", 0.0)
        is_junior_accepted = job_exp.get("is_junior_accepted", False)

        if min_years_required > 0:
            if cand_years >= min_years_required:
                status = "PASS"
                detail = f"Conforme ({cand_years} an(s) estimés vs {min_years_required} an(s) exigés)"
            elif is_junior_accepted or (min_years_required - cand_years <= 1.0):
                status = "WARN"
                detail = f"Juste ou profil junior ({cand_years} an(s) vs {min_years_required} an(s) demandés)"
            else:
                status = "FAIL"
                has_knockout_failure = True
                detail = f"Insuffisant ({cand_years} an(s) vs {min_years_required} an(s) requis pour ce niveau de séniorité)"
        else:
            status = "PASS"
            detail = f"Aucun prérequis strict d'expérience ({cand_years} an(s) détectés)"

        knockout_checks.append({
            "rule": "Années d'expérience professionnelle",
            "status": status,
            "required": f"{min_years_required} an(s) minimum" if min_years_required > 0 else "Ouvert",
            "candidate": f"{cand_years} an(s) estimés ({candidate_timeline.get('seniority_badge', '')})",
            "details": detail
        })

        # ==========================================
        # 2. Filtre Éliminatoire : Niveau d'études / Diplôme
        # ==========================================
        job_degree = job_reqs.get("degree", {})
        req_deg_level = job_degree.get("numeric_level", 0)
        cand_degree = resume_audit.get("degree", {})
        cand_deg_level = cand_degree.get("numeric_level", 0)

        if req_deg_level > 0:
            if cand_deg_level >= req_deg_level:
                deg_status = "PASS"
                deg_detail = f"Conforme : {cand_degree.get('degree_label', 'Bac+5')} validé"
            elif cand_deg_level == 0:
                deg_status = "WARN"
                deg_detail = "Niveau de diplôme non précisé clairement dans le CV"
            else:
                deg_status = "FAIL"
                has_knockout_failure = True
                deg_detail = f"Non conforme : {cand_degree.get('degree_label', '')} vs {job_degree.get('required_degree', '')} exigé"
        else:
            deg_status = "PASS"
            deg_detail = f"Diplôme détecté : {cand_degree.get('degree_label', 'Non requis')}"

        knockout_checks.append({
            "rule": "Niveau d'études / Diplôme",
            "status": deg_status,
            "required": job_degree.get("required_degree", "Non spécifié"),
            "candidate": cand_degree.get("degree_label", "Non spécifié"),
            "details": deg_detail
        })

        # ==========================================
        # 3. Filtre Éliminatoire : Langues requises
        # ==========================================
        req_langs = job_reqs.get("languages", [])
        cand_langs = resume_audit.get("languages", [])
        cand_lang_names = [l["language"].lower() for l in cand_langs]

        for r_lang in req_langs:
            if "anglais" in r_lang.lower():
                if any("anglais" in cl for cl in cand_lang_names):
                    l_status = "PASS"
                    l_detail = "Anglais présent sur le CV"
                else:
                    l_status = "WARN"
                    l_detail = "Anglais non mentionné explicitement dans la rubrique Langues"
                knockout_checks.append({
                    "rule": "Langue : Anglais",
                    "status": l_status,
                    "required": r_lang,
                    "candidate": next((f"{l['language']} ({l['level']})" for l in cand_langs if "anglais" in l["language"].lower()), "Non mentionné"),
                    "details": l_detail
                })

        # ==========================================
        # 4. Matrice Must-Have (70%) vs Nice-to-Have (30%)
        # ==========================================
        classified_skills = job_reqs.get("skills", {})
        must_have_list = classified_skills.get("must_have", [])
        nice_to_have_list = classified_skills.get("nice_to_have", [])

        # Récupérer les compétences du candidat
        cand_skills = set(match_audit.get("matched_skills", {}).keys())

        matched_must = [s for s in must_have_list if s in cand_skills]
        missing_must = [s for s in must_have_list if s not in cand_skills]

        matched_nice = [s for s in nice_to_have_list if s in cand_skills]
        missing_nice = [s for s in nice_to_have_list if s not in cand_skills]

        must_pct = (len(matched_must) / len(must_have_list) * 100) if must_have_list else 100.0
        nice_pct = (len(matched_nice) / len(nice_to_have_list) * 100) if nice_to_have_list else 100.0

        # Score pondéré compétences entreprise (70% Must-Have, 30% Nice-to-Have)
        if must_have_list and nice_to_have_list:
            weighted_skill_score = round((must_pct * 0.70) + (nice_pct * 0.30), 1)
        elif must_have_list:
            weighted_skill_score = round(must_pct, 1)
        else:
            weighted_skill_score = match_audit.get("skill_coverage_pct", 75.0)

        # ==========================================
        # 5. Détermination du Verdict Entreprise (Decision Engine)
        # ==========================================
        has_job = match_audit.get("has_job_description", False)

        if not has_job:
            verdict = "GENERAL_PASS"
            verdict_label = "🟢 CV Conforme aux Standards ATS (Audit Général)"
            verdict_badge = "ATS_READY"
            verdict_color = "#10B981"
            verdict_explanation = "Structure, coordonnées et lisibilité validées. Votre CV respecte les standards des logiciels ATS. Vous pouvez coller une offre d'emploi pour évaluer une adéquation ciblée."
        elif has_knockout_failure or must_pct < 40.0:
            verdict = "AUTO-REJECT"
            verdict_label = "🔴 Rejet Automatique par l'ATS"
            verdict_badge = "REJECTED"
            verdict_color = "#EF4444"
            verdict_explanation = (
                "La candidature ne franchit pas les filtres stricts de l'entreprise : "
                + (f"Manque {len(missing_must)} compétences indispensables (Must-Have). " if must_pct < 50.0 else "")
                + "Un ou plusieurs critères éliminatoires (Knockout rules) sont non conformes."
            )
        elif must_pct >= 70.0 and all(c["status"] == "PASS" for c in knockout_checks):
            verdict = "SHORTLIST"
            verdict_label = "🟢 Candidature Retenue (Shortlist Entretien)"
            verdict_badge = "SHORTLISTED"
            verdict_color = "#10B981"
            verdict_explanation = "Excellente adéquation : tous les filtres éliminatoires sont validés et la majorité des compétences indispensables sont maîtrisées."
        else:
            verdict = "REVIEW"
            verdict_label = "🟡 Examen Manuel Requis (En attente)"
            verdict_badge = "UNDER_REVIEW"
            verdict_color = "#F59E0B"
            verdict_explanation = "Profil intéressant mais nécessitant une vérification humaine par le recruteur (quelques compétences indispensables manquantes ou séniorité intermédiaire)."

        return {
            "verdict": verdict,
            "verdict_label": verdict_label,
            "verdict_badge": verdict_badge,
            "verdict_color": verdict_color,
            "verdict_explanation": verdict_explanation,
            "knockout_checks": knockout_checks,
            "has_knockout_failure": has_knockout_failure,
            "skills_matrix": {
                "must_have_count": len(must_have_list),
                "matched_must": matched_must,
                "missing_must": missing_must,
                "must_coverage_pct": round(must_pct, 1),
                "nice_to_have_count": len(nice_to_have_list),
                "matched_nice": matched_nice,
                "missing_nice": missing_nice,
                "nice_coverage_pct": round(nice_pct, 1),
                "weighted_skill_score": weighted_skill_score
            }
        }

