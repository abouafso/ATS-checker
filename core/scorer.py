from typing import Dict, Any, List

class OpenATSScorer:
    """
    Moteur de scoring 100% transparent et objectif.
    Détaille chaque point accordé ou retiré avec des recommandations claires.
    """

    @classmethod
    def compute_score(cls, resume_audit: Dict[str, Any], match_audit: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calcule le score global sur 100 et génère le rapport détaillé.
        """
        breakdown = {
            "format_readability": {"score": 0, "max": 25, "details": []},
            "structure_sections": {"score": 0, "max": 15, "details": []},
            "skills_matching": {"score": 0, "max": 35, "details": []},
            "impact_metrics": {"score": 0, "max": 15, "details": []},
            "semantic_relevance": {"score": 0, "max": 10, "details": []}
        }
        recommendations: List[Dict[str, str]] = []

        # ==========================================
        # 1. Format & Lisibilité ATS (Max 25 pts)
        # ==========================================
        fmt_details = breakdown["format_readability"]["details"]
        fmt_score = 0

        # Vérification extraction texte (10 pts)
        if resume_audit.get("is_scanned_or_image", False):
            fmt_details.append({"label": "Lisibilité machine du texte", "points": 0, "max": 10, "status": "fail"})
            recommendations.append({
                "type": "danger",
                "category": "Format",
                "message": "⚠️ CV non lisible ou image scannée : Le texte extrait est presque vide. Les logiciels ATS ne peuvent pas lire les CVs sous forme d'image pure. Exportez votre CV en PDF natif depuis Word, Pages, Google Docs ou LaTeX."
            })
        else:
            fmt_score += 10
            fmt_details.append({"label": "Lisibilité machine du texte", "points": 10, "max": 10, "status": "pass"})

        # Vérification des coordonnées (8 pts)
        contact = resume_audit.get("contact_info", {})
        contact_pts = 0
        
        if contact.get("email"):
            contact_pts += 3
        else:
            recommendations.append({
                "type": "warning",
                "category": "Coordonnées",
                "message": "📧 Aucun email détecté au format standard. Assurez-vous d'indiquer une adresse email lisible en en-tête."
            })

        if contact.get("phone"):
            contact_pts += 3
        else:
            recommendations.append({
                "type": "warning",
                "category": "Coordonnées",
                "message": "📱 Aucun numéro de téléphone détecté. Ajoutez votre numéro de téléphone (ex: 06 XX XX XX XX ou +33 ...)."
            })

        if contact.get("linkedin") or contact.get("github"):
            contact_pts += 2
        else:
            recommendations.append({
                "type": "info",
                "category": "Coordonnées",
                "message": "🔗 Aucun lien LinkedIn ou GitHub détecté. L'ajout d'un profil professionnel en ligne valorise votre candidature."
            })

        fmt_score += contact_pts
        fmt_details.append({"label": "Coordonnées essentielles (Email, Tél, Liens)", "points": contact_pts, "max": 8, "status": "pass" if contact_pts >= 6 else "partial"})

        # Vérification de la longueur (7 pts)
        page_count = resume_audit.get("page_count", 1)
        word_count = resume_audit.get("word_count", 0)

        length_pts = 0
        if 1 <= page_count <= 2 and 250 <= word_count <= 1200:
            length_pts = 7
            fmt_details.append({"label": "Longueur du CV (1 à 2 pages, volume équilibré)", "points": 7, "max": 7, "status": "pass"})
        elif page_count > 3:
            length_pts = 3
            fmt_details.append({"label": "Longueur du CV (> 3 pages)", "points": 3, "max": 7, "status": "warning"})
            recommendations.append({
                "type": "warning",
                "category": "Longueur",
                "message": f"📄 Longueur excessive ({page_count} pages) : Les ATS et recruteurs privilégient un CV synthétique de 1 à 2 pages."
            })
        elif word_count < 250:
            length_pts = 3
            fmt_details.append({"label": "Volume de texte faible (< 250 mots)", "points": 3, "max": 7, "status": "warning"})
            recommendations.append({
                "type": "warning",
                "category": "Contenu",
                "message": "📝 Volume de texte trop court : Étoffez la description de vos missions professionnelles pour fournir du contexte aux filtres ATS."
            })
        else:
            length_pts = 5
            fmt_details.append({"label": "Longueur du CV", "points": 5, "max": 7, "status": "pass"})

        fmt_score += length_pts
        breakdown["format_readability"]["score"] = fmt_score

        # ==========================================
        # 2. Structure & Sections Types (Max 15 pts)
        # ==========================================
        sec_details = breakdown["structure_sections"]["details"]
        sec_score = 0
        sections = resume_audit.get("sections", {})

        # Expérience (5 pts)
        if sections.get("experience"):
            sec_score += 5
            sec_details.append({"label": "Rubrique 'Expériences' standard", "points": 5, "max": 5, "status": "pass"})
        else:
            sec_details.append({"label": "Rubrique 'Expériences' standard", "points": 0, "max": 5, "status": "fail"})
            recommendations.append({
                "type": "danger",
                "category": "Structure",
                "message": "💼 Rubrique 'Expérience(s)' non reconnue : Utilisez un titre clair tel que 'Expériences Professionnelles' ou 'Work Experience' pour que l'ATS puisse segmenter votre historique."
            })

        # Formation (4 pts)
        if sections.get("education"):
            sec_score += 4
            sec_details.append({"label": "Rubrique 'Formations & Diplômes'", "points": 4, "max": 4, "status": "pass"})
        else:
            sec_details.append({"label": "Rubrique 'Formations & Diplômes'", "points": 0, "max": 4, "status": "fail"})
            recommendations.append({
                "type": "warning",
                "category": "Structure",
                "message": "🎓 Rubrique 'Formation' non reconnue : Ajoutez un titre standard comme 'Formation', 'Diplômes' ou 'Education'."
            })

        # Compétences (4 pts)
        if sections.get("skills"):
            sec_score += 4
            sec_details.append({"label": "Rubrique 'Compétences / Technologies'", "points": 4, "max": 4, "status": "pass"})
        else:
            sec_details.append({"label": "Rubrique 'Compétences / Technologies'", "points": 0, "max": 4, "status": "fail"})
            recommendations.append({
                "type": "warning",
                "category": "Structure",
                "message": "🛠️ Rubrique 'Compétences' absente : Une section dédiée 'Compétences Techniques' facilite le repérage de votre stack par l'ATS."
            })

        # Sections secondaires (Langues, Projets, Certifications) (2 pts)
        sec_bonus = 0
        if sections.get("languages") or sections.get("projects") or sections.get("certifications"):
            sec_bonus = 2
            sec_details.append({"label": "Rubriques complémentaires (Langues, Projets, Certifications)", "points": 2, "max": 2, "status": "pass"})
        else:
            sec_details.append({"label": "Rubriques complémentaires", "points": 0, "max": 2, "status": "info"})
        sec_score += sec_bonus
        breakdown["structure_sections"]["score"] = sec_score

        # ==========================================
        # 3. Matching Compétences & Mots-clés (Max 35 pts)
        # ==========================================
        sk_details = breakdown["skills_matching"]["details"]
        total_job_skills = match_audit.get("total_job_skills_count", 0)
        matched_skills = match_audit.get("matched_skills", {})
        missing_skills = match_audit.get("missing_skills", {})

        if total_job_skills > 0:
            coverage = len(matched_skills) / total_job_skills
            skills_score = round(35 * coverage)
            sk_details.append({
                "label": f"Couverture des compétences de l'offre ({len(matched_skills)}/{total_job_skills} trouvées)",
                "points": skills_score,
                "max": 35,
                "status": "pass" if coverage >= 0.7 else ("partial" if coverage >= 0.4 else "fail")
            })

            # Recommandations spécifiques sur les compétences manquantes
            if missing_skills:
                missing_list = list(missing_skills.keys())
                top_missing = missing_list[:6]
                recommendations.append({
                    "type": "danger" if coverage < 0.5 else "warning",
                    "category": "Mots-clés",
                    "message": f"🎯 Compétences clés mentionnées dans l'offre mais absentes de votre CV : {', '.join(top_missing)}. Si vous maîtrisez ces outils/concepts, intégrez-les explicitement dans vos puces d'expérience ou compétences."
                })
        else:
            # Si aucune compétence spécifique n'a été détectée dans l'offre, évaluer sur les mots-clés généraux
            matched_kw = len(match_audit.get("matched_keywords", []))
            total_kw = matched_kw + len(match_audit.get("missing_keywords", []))
            ratio = (matched_kw / total_kw) if total_kw > 0 else 0.8
            skills_score = round(35 * ratio)
            sk_details.append({
                "label": "Recouvrement lexical avec la description du poste",
                "points": skills_score,
                "max": 35,
                "status": "pass" if ratio >= 0.6 else "partial"
            })

        # Alerte sur-utilisation / keyword stuffing
        overused = match_audit.get("overused_terms", [])
        if overused:
            skills_score = max(0, skills_score - 3)
            recommendations.append({
                "type": "info",
                "category": "Densité",
                "message": f"🔍 Répétition fréquente : Les termes ({', '.join(overused)}) apparaissent plus de 10 fois. Évitez le bourrage artificiel de mots-clés qui peut éveiller la méfiance des recruteurs."
            })

        breakdown["skills_matching"]["score"] = skills_score

        # ==========================================
        # 4. Réalisations Chiffrées & Verbes d'Action (Max 15 pts)
        # ==========================================
        imp_details = breakdown["impact_metrics"]["details"]
        impact_data = resume_audit.get("impact", {})
        metrics_count = impact_data.get("metrics_count", 0)
        action_verbs_count = impact_data.get("action_verbs_count", 0)

        imp_score = 0

        # Données chiffrées (8 pts)
        if metrics_count >= 5:
            imp_score += 8
            imp_details.append({"label": f"Impact chiffré ({metrics_count} métriques/chiffres détectés)", "points": 8, "max": 8, "status": "pass"})
        elif metrics_count >= 2:
            imp_score += 5
            imp_details.append({"label": f"Impact chiffré ({metrics_count} métriques/chiffres détectés)", "points": 5, "max": 8, "status": "partial"})
            recommendations.append({
                "type": "info",
                "category": "Impact",
                "message": "📊 Ajoutez davantage d'impact quantifiable : Ajoutez 2 ou 3 données chiffrées supplémentaires (ex: budgets gérés, pourcentages d'amélioration, taille de l'équipe, volume d'utilisateurs)."
            })
        else:
            imp_score += 2
            imp_details.append({"label": "Impact chiffré insuffisant (< 2 métriques)", "points": 2, "max": 8, "status": "warning"})
            recommendations.append({
                "type": "warning",
                "category": "Impact",
                "message": "📊 Manque de réalisations chiffrées : Les recruteurs recherchent des résultats tangibles. Transformez des phrases descriptives en réalisations chiffrées (ex: 'Réduction de 25% du temps de traitement', 'Management de 5 personnes', 'Projet de 100k€')."
            })

        # Verbes d'action (7 pts)
        if action_verbs_count >= 6:
            imp_score += 7
            imp_details.append({"label": f"Verbes d'action dynamiques ({action_verbs_count} distincts)", "points": 7, "max": 7, "status": "pass"})
        elif action_verbs_count >= 3:
            imp_score += 4
            imp_details.append({"label": f"Verbes d'action dynamiques ({action_verbs_count} distincts)", "points": 4, "max": 7, "status": "partial"})
        else:
            imp_score += 2
            imp_details.append({"label": "Peu de verbes d'action (< 3)", "points": 2, "max": 7, "status": "warning"})
            recommendations.append({
                "type": "info",
                "category": "Dynamisme",
                "message": "🚀 Dynamisez vos puces avec des verbes d'action forts en début de phrase (ex: Développé, Dirigé, Optimisé, Déployé, Conçu) au lieu de formules passives ('Responsable de...')."
            })

        breakdown["impact_metrics"]["score"] = imp_score

        # ==========================================
        # 5. Similarité Sémantique Globale (Max 10 pts)
        # ==========================================
        sem_details = breakdown["semantic_relevance"]["details"]
        semantic_raw = match_audit.get("semantic_score", 0.0)
        
        # Échelle : une similarité TF-IDF entre un CV et une offre se situe usuellement entre 15% et 55%
        # Une similarité > 35% est excellente dans le monde réel du NLP
        if semantic_raw >= 35.0:
            sem_pts = 10
        elif semantic_raw >= 25.0:
            sem_pts = 8
        elif semantic_raw >= 15.0:
            sem_pts = 6
        elif semantic_raw >= 8.0:
            sem_pts = 4
        else:
            sem_pts = 2

        sem_details.append({
            "label": f"Alignement sémantique du profil ({semantic_raw}% de proximité TF-IDF)",
            "points": sem_pts,
            "max": 10,
            "status": "pass" if sem_pts >= 8 else "partial"
        })
        breakdown["semantic_relevance"]["score"] = sem_pts

        # Total général sur 100
        total_score = (
            breakdown["format_readability"]["score"] +
            breakdown["structure_sections"]["score"] +
            breakdown["skills_matching"]["score"] +
            breakdown["impact_metrics"]["score"] +
            breakdown["semantic_relevance"]["score"]
        )
        total_score = min(100, max(0, total_score))

        # Évaluation synthétique
        if total_score >= 80:
            status_label = "Excellent (Très forte probabilité de passer les filtres ATS)"
            status_color = "#10B981" # Vert
        elif total_score >= 65:
            status_label = "Bon (Quelques ajustements ciblés recommandés)"
            status_color = "#F59E0B" # Orange
        else:
            status_label = "À optimiser (Plusieurs critères clés nécessitent une révision)"
            status_color = "#EF4444" # Rouge

        return {
            "total_score": total_score,
            "status_label": status_label,
            "status_color": status_color,
            "breakdown": breakdown,
            "recommendations": recommendations
        }

