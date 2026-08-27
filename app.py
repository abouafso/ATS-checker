import streamlit as st
import plotly.graph_objects as go
import json
from core.analyzer import OpenATSAnalyzer

st.set_page_config(
    page_title="EnterpriseATS - Simulateur ATS d'Entreprise",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 800;
        color: #0F172A;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 1.05rem;
        color: #475569;
        margin-bottom: 1.5rem;
    }
    .verdict-box {
        padding: 18px 24px;
        border-radius: 12px;
        font-weight: 700;
        font-size: 1.25rem;
        margin-bottom: 1.2rem;
        display: flex;
        align-items: center;
        gap: 15px;
    }
    .verdict-shortlist {
        background-color: #ECFDF5;
        border: 2px solid #10B981;
        color: #065F46;
    }
    .verdict-review {
        background-color: #FFFBEB;
        border: 2px solid #F59E0B;
        color: #92400E;
    }
    .verdict-reject {
        background-color: #FEF2F2;
        border: 2px solid #EF4444;
        color: #991B1B;
    }
    .badge-must {
        display: inline-block;
        background-color: #DC2626;
        color: #FFFFFF;
        padding: 4px 10px;
        border-radius: 9999px;
        font-weight: 600;
        font-size: 0.82rem;
        margin: 3px;
    }
    .badge-nice {
        display: inline-block;
        background-color: #3B82F6;
        color: #FFFFFF;
        padding: 4px 10px;
        border-radius: 9999px;
        font-weight: 600;
        font-size: 0.82rem;
        margin: 3px;
    }
    .badge-matched {
        display: inline-block;
        background-color: #D1FAE5;
        color: #065F46;
        padding: 4px 10px;
        border-radius: 9999px;
        font-weight: 600;
        font-size: 0.82rem;
        margin: 3px;
        border: 1px solid #6EE7B7;
    }
    .badge-missing {
        display: inline-block;
        background-color: #FEE2E2;
        color: #991B1B;
        padding: 4px 10px;
        border-radius: 9999px;
        font-weight: 600;
        font-size: 0.82rem;
        margin: 3px;
        border: 1px solid #FCA5A5;
    }
    .candidate-card {
        background-color: #F8FAFC;
        border: 1px solid #CBD5E1;
        border-radius: 12px;
        padding: 16px 20px;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("### 🏢 Simulateur ATS Entreprise")
    st.markdown("""
    Ce simulateur reproduit le comportement exact des systèmes de recrutement des grands groupes :
    - **Workday**
    - **Taleo (Oracle)**
    - **Greenhouse**
    - **Lever**
    - **SAP SuccessFactors**
    """ )
    st.divider()
    st.markdown("**Fonctionnement des filtres :**")
    st.markdown("""
    1. **Knockout Rules** : Filtres bloquants éliminatoires (Diplôme, Séniorité, Langues).
    2. **Must-Have (70%)** : Compétences impératives requises.
    3. **Nice-to-Have (30%)** : Compétences atouts.
    4. **Audit Visuel** : Détection des polices, tailles et marges.
    5. **Audit Layout** : Détection des tableaux Word à risque.
    """ )
    st.caption("100% Local • Aucune donnée transmise")

st.markdown('<div class="main-header">🏢 EnterpriseATS : Simulateur de Recrutement Entreprise</div>', unsafe_allow_html=True)
st.markdown("""<div class="sub-header">Testez votre CV contre les règles éliminatoires, la matrice de compétences et l'ergonomie visuelle.</div>""", unsafe_allow_html=True)

col_cv, col_job = st.columns([1, 1], gap="large")

with col_cv:
    st.markdown("#### 1. Votre CV (DOCX ou PDF)")
    uploaded_file = st.file_uploader(
        "Déposez votre CV",
        type=["docx", "pdf"],
        help="Prend en charge les documents Word et PDF."
    )
    if uploaded_file:
        st.success(f"📄 CV chargé : **{uploaded_file.name}** ({round(uploaded_file.size / 1024, 1)} Ko)")

with col_job:
    st.markdown("#### 2. Fiche de poste ciblée *(Optionnelle)*")
    
    sample_cyber_job = """Nous recherchons un(e) Ingénieur(e) Cloud Security & Data Protection (H/F).

Contexte :
Au sein de notre équipe Cybersécurité et Cloud, vous participerez activement à la sécurisation des infrastructures cloud et à la protection des données sensibles.

Missions principales :
- Déployer et administrer des solutions de Data Loss Prevention (DLP) notamment Microsoft Purview
- Participer à la sécurisation des environnements Cloud multi-providers (AWS, Azure, GCP)
- Automatiser les déploiements d'infrastructures avec Terraform, Docker et Kubernetes
- Assurer le suivi et la mise en place de pipelines CI/CD sécurisés
- Réaliser des analyses de risques et concevoir des tableaux de bord Power BI pour le suivi des incidents de sécurité
- Participer à la gouvernance et à la classification des données

Profil recherché :
- Titulaire ou en cours d'obtention d'un Diplôme d'Ingénieur ou d'un Master en Cybersécurité / Informatique (Bac+5)
- Première expérience (stage, alternance ou projet) en cybersécurité ou administration cloud
- Maîtrise impérative de Microsoft Purview, DLP, Cloud Security, Docker, Kubernetes, Linux
- Bonne maîtrise d'AWS ou Azure et de Terraform
- Connaissance de Python et Power BI
- Un niveau d'anglais courant est exigé
- Esprit d'équipe, curiosité et proactivité"""

    sample_fullstack_job = """Nous recherchons un Développeur Full Stack Python / React (H/F).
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

    job_text = st.text_area(
        "Collez l'offre d'emploi (optionnel, laissez vide pour un audit général) :",
        value=st.session_state.get("job_text", ""),
        height=180,
        placeholder="Optionnel : Collez ici une offre d'emploi pour évaluer votre adéquation ciblée et détecter les compétences manquantes, ou laissez vide pour un audit général..."
    )

    col_btn1, col_btn2 = st.columns(2)
    with col_btn1:
        if st.button("🛡️ Exemple : Ingénieur Cloud & Cyber"):
            st.session_state["job_text"] = sample_cyber_job
            st.rerun()
    with col_btn2:
        if st.button("💻 Exemple : Full Stack Python/React"):
            st.session_state["job_text"] = sample_fullstack_job
            st.rerun()

st.markdown("---")
analyze_btn = st.button("🚀 Lancer l'Analyse / Simulation ATS", type="primary", use_container_width=True)

if analyze_btn:
    if not uploaded_file:
        st.error("Veuillez déposer votre CV au format Word (DOCX) ou PDF avant de lancer l'analyse.")
    else:
        with st.spinner("Analyse du CV et simulation ATS en cours..."):
            analyzer = OpenATSAnalyzer()
            result = analyzer.analyze(uploaded_file, uploaded_file.name, job_text or "")

        if not result.get("success"):
            st.error(f"Erreur d'analyse : {result.get('error')}")
        else:
            enterprise = result["enterprise"]
            resume_audit = result["resume_audit"]
            scoring = result["scoring"]
            match_audit = result["match_audit"]
            job_reqs = result["job_requirements"]
            s_matrix = enterprise["skills_matrix"]
            has_job = match_audit.get("has_job_description", False)

            # Verdict Entreprise
            v_class = "verdict-shortlist" if enterprise["verdict"] in ["SHORTLIST", "GENERAL_PASS"] else ("verdict-review" if enterprise["verdict"] == "REVIEW" else "verdict-reject")
            st.markdown(f"""
            <div class="verdict-box {v_class}">
                <div>
                    <span style="font-size: 1.4rem;">{enterprise['verdict_label']}</span><br>
                    <span style="font-size: 0.95rem; font-weight: normal;">{enterprise['verdict_explanation']}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

            # Trois onglets principaux
            tab_recruiter, tab_visual, tab_audit = st.tabs([
                "🏢 Vue Recruteur & Filtres Entreprise",
                "🎨 Audit Visuel & Typographie",
                "📊 Score ATS Global & Barème"
            ])

            with tab_recruiter:
                if not has_job:
                    st.info("💡 **Mode Audit Général** : Aucune offre d'emploi n'a été spécifiée. Les informations ci-dessous reflètent l'extraction brute de votre profil. Pour tester une offre d'emploi précise et mesurer vos compétences manquantes, vous pouvez coller une annonce de poste à tout moment ci-dessus.")

                st.markdown("### 🚦 Filtres Éliminatoires de l'Entreprise (*Knockout Rules*)")
                st.caption("Si un candidat échoue à l'un de ces critères stricts, la plupart des ATS éliminent le dossier sans lecture humaine.")

                k_cols = st.columns(len(enterprise["knockout_checks"]))
                for idx, chk in enumerate(enterprise["knockout_checks"]):
                    with k_cols[idx]:
                        status_badge = "🟢 CONFORME" if chk["status"] == "PASS" else ("🟡 À VÉRIFIER" if chk["status"] == "WARN" else "🔴 ÉLIMINATOIRE")
                        st.markdown(f"**{chk['rule']}**")
                        st.write(f"Statut : **{status_badge}**")
                        st.caption(f"Requis : {chk['required']}\n\nCandidat : {chk['candidate']}")

                st.markdown("---")

                # Fiche Candidat reconstituée
                st.markdown("### 👤 Fiche Candidat Extraite par l'ATS")
                c_card1, c_card2, c_card3 = st.columns(3)
                
                with c_card1:
                    st.metric("Niveau de Diplôme", resume_audit["degree"]["degree_label"].split('(')[0].strip(), resume_audit["degree"]["degree_label"])
                with c_card2:
                    st.metric("Séniorité Reconstituée", resume_audit["timeline"]["seniority_badge"].split('(')[0].strip(), f"{resume_audit['timeline']['total_estimated_years']} an(s) cumulés")
                with c_card3:
                    layout_info = resume_audit.get("layout_info", {})
                    if layout_info.get("has_table_layout"):
                        st.metric("Format du Document", "Tableaux Détectés", "Risque vieux ATS ⚠️", delta_color="inverse")
                    else:
                        st.metric("Format du Document", "Linéaire Standard", "Optimal ATS ✅")

                # Alerte Tableaux si présente
                if layout_info.get("has_table_layout"):
                    st.warning("⚠️ **Alerte Mise en page en Tableaux / Colonnes :** Votre CV utilise une mise en page en tableaux Word pour créer des colonnes. Bien que lisible par les ATS modernes, certains anciens systèmes d'entreprise (Taleo, iCIMS) aplatissent les colonnes et mélangent parfois le texte de gauche avec celui de droite. Pour un passage 100% garanti partout, une structure verticale sans tableau est idéale.")

                st.markdown("---")

                # Matrice des Compétences
                if has_job:
                    st.markdown("### 🎯 Matrice des Compétences Entreprise")
                    st.write(f"**Score pondéré des compétences : {s_matrix['weighted_skill_score']}%** (70% Must-Have + 30% Nice-to-Have)")

                    col_must, col_nice = st.columns(2)

                    with col_must:
                        st.markdown(f"#### 🔴 Compétences Indispensables (*Must-Have*) : {s_matrix['must_coverage_pct']}%")
                        st.caption("Critère décisif pour être retenu en entretien.")
                        if s_matrix["matched_must"]:
                            st.markdown("**Trouvées sur votre CV :**")
                            st.markdown("".join([f'<span class="badge-matched">{s.upper()}</span>' for s in s_matrix["matched_must"]]), unsafe_allow_html=True)
                        if s_matrix["missing_must"]:
                            st.markdown("<br>**Manquantes (À ajouter d'urgence si maîtrisées) :**", unsafe_allow_html=True)
                            st.markdown("".join([f'<span class="badge-missing">{s.upper()}</span>' for s in s_matrix["missing_must"]]), unsafe_allow_html=True)

                    with col_nice:
                        st.markdown(f"#### 🔵 Compétences Atouts (*Nice-to-Have*) : {s_matrix['nice_coverage_pct']}%")
                        st.caption("Compétences secondaires valorisantes pour se démarquer.")
                        if s_matrix["matched_nice"]:
                            st.markdown("**Trouvées sur votre CV :**")
                            st.markdown("".join([f'<span class="badge-matched">{s.upper()}</span>' for s in s_matrix["matched_nice"]]), unsafe_allow_html=True)
                        if s_matrix["missing_nice"]:
                            st.markdown("<br>**Non mentionnées (Atouts secondaires) :**", unsafe_allow_html=True)
                            st.markdown("".join([f'<span class="badge-nice">{s.upper()}</span>' for s in s_matrix["missing_nice"]]), unsafe_allow_html=True)
                else:
                    st.markdown("### 🎯 Compétences Techniques Détectées sur votre CV")
                    all_cand_skills = list(match_audit.get("bonus_skills", {}).keys()) + list(match_audit.get("matched_skills", {}).keys())
                    if all_cand_skills:
                        st.markdown("".join([f'<span class="badge-matched">{s.upper()}</span>' for s in all_cand_skills]), unsafe_allow_html=True)
                        st.caption(f"Total : {len(all_cand_skills)} compétences identifiées par l'analyseur.")
                    else:
                        st.warning("Aucune compétence technique standard n'a pu être identifiée sur votre CV.")

            with tab_audit:
                st.markdown("### 📊 Score Global & Barème Transparent")
                
                # Jauge et Barème
                g_col, r_col = st.columns([1, 1])
                with g_col:
                    fig = go.Figure(go.Indicator(
                        mode="gauge+number",
                        value=scoring["total_score"],
                        domain={'x': [0, 1], 'y': [0, 1]},
                        title={'text': "Score Global de Compatibilité ATS", 'font': {'size': 20}},
                        gauge={
                            'axis': {'range': [0, 100]},
                            'bar': {'color': scoring['status_color']},
                            'steps': [
                                {'range': [0, 60], 'color': '#FEE2E2'},
                                {'range': [60, 80], 'color': '#FEF3C7'},
                                {'range': [80, 100], 'color': '#D1FAE5'}
                            ],
                            'threshold': {'line': {'color': "black", 'width': 4}, 'value': 75}
                        }
                    ))
                    fig.update_layout(height=260, margin=dict(l=20, r=20, t=40, b=20))
                    st.plotly_chart(fig, use_container_width=True)

                with r_col:
                    st.markdown("**Détail des 100 points :**")
                    for cat_k, cat_v in scoring["breakdown"].items():
                        st.write(f"• **{cat_k.replace('_', ' ').capitalize()}** : {cat_v['score']}/{cat_v['max']} pts")

                # Plan d'actions
                st.markdown("### 💡 Plan d'Action Recommandé")
                for rec in scoring["recommendations"]:
                    r_type = rec.get("type", "info")
                    if r_type == "danger":
                        st.error(rec["message"])
                    elif r_type == "warning":
                        st.warning(rec["message"])
                    else:
                        st.info(rec["message"])

                # Aperçu du texte extrait
                with st.expander("👁️ Ce que l'ATS lit réellement de votre CV (Texte brut)"):
                    st.text_area("Texte extrait", resume_audit["text"], height=200, disabled=True)

                # Export JSON
                audit_json = json.dumps({
                    "verdict": enterprise["verdict"],
                    "score": scoring["total_score"],
                    "knockout_checks": enterprise["knockout_checks"],
                    "candidate_profile": {
                        "degree": resume_audit["degree"],
                        "timeline": resume_audit["timeline"],
                        "layout": resume_audit.get("layout_info", {})
                    },
                    "skills_matrix": s_matrix,
                    "recommendations": scoring["recommendations"]
                }, indent=2, ensure_ascii=False)

                st.download_button(
                    label="📥 Télécharger le Rapport Entreprise (JSON)",
                    data=audit_json,
                    file_name="enterprise_ats_audit.json",
                    mime="application/json"
                )
