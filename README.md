# 🏢 OpenATS / EnterpriseATS : Simulateur ATS d'Entreprise & Audit Visuel

Une alternative open-source, locale et 100% transparente aux plateformes commerciales (Jobscan, Resume Worded, etc.) qui dégradent artificiellement vos notes pour forcer l'achat d'abonnements.

EnterpriseATS reproduit fidèlement le fonctionnement des **Applicant Tracking Systems (ATS)** utilisés par les grands groupes (**Workday, Taleo, Greenhouse, Lever, SAP SuccessFactors**), tout en évaluant l'ergonomie visuelle pour le recruteur humain.

---

## 🌟 Pourquoi ce simulateur ?

| Critère | Checkers en ligne payants | OpenATS |
| :--- | :--- | :--- |
| **Tarif** | 20€ à 35€ / mois | **100% Gratuit & Illimité** |
| **Confidentialité** | CV stockés sur le cloud | **100% Local (rien ne quitte votre machine)** |
| **Objectivité** | Scores artificiellement bas (fear-marketing) | **Barème mathématique public & transparent** |
| **Filtres Entreprise** | Simples correspondances de mots-clés | **Knockout Rules, Must-Have vs Nice-to-Have, Timeline** |
| **Audit Visuel** | Inexistant ou basique | **Vérification des polices, tailles (<9pt) et marges (<0.8cm)** |
| **Formats acceptés** | Souvent limité au PDF | **DOCX natif (Word) et PDF** |

---

## 🎯 Fonctionnalités Clés

### 1. Deux Modes d'Analyse Flexibles
- **Mode Audit Général (Fiche de poste optionnelle)** : Déposez simplement votre CV pour évaluer sa conformité structurelle, sa lisibilité machine, la richesse de ses compétences techniques et son ergonomie visuelle.
- **Mode Ciblé (Face à une offre)** : Collez une offre d'emploi pour activer les règles éliminatoires de l'entreprise et la matrice des compétences.

### 2. Filtres Éliminatoires d'Entreprise (*Knockout Rules*)
- **Années d'expérience professionnelle** : Reconstitution automatique du parcours, calcul de la séniorité cumulée face au seuil requis (distinction stages/alternances vs emplois).
- **Niveau de diplôme** : Extraction et standardisation européenne (Bac+5 Ingénieur/Master, Bac+3 Licence, etc.).
- **Niveau de langue** : Contrôle des exigences linguistiques (ex: Anglais courant).

### 3. Matrice des Compétences Entreprise
- **Must-Have (70%)** : Détection des compétences impératives indispensables pour obtenir un entretien.
- **Nice-to-Have (30%)** : Compétences atouts secondaires valorisantes.

### 4. Audit Visuel & Typographique (Œil du Recruteur)
- Contrôle des polices universelles compatibles ATS (Calibri, Arial, Helvetica, etc.).
- Alerte de confort visuel sur les polices trop petites (< 9 pt).
- Détection des marges d'impression étroites (< 0.8 cm).
- Alerte préventive sur les mises en page Word utilisant des tableaux/colonnes (risque d'écrasement sur Taleo/iCIMS).

---

## 🚀 Lancement

### Interface Web Streamlit (Recommandé)
```bash
./run.sh
```
*(Ou : `./venv/bin/streamlit run app.py`)*

### Ligne de Commande (CLI)
```bash
# Audit général du CV :
./venv/bin/python cli.py --cv samples/cv_exemple_jean_dupont.docx

# Audit ciblé face à une offre d'emploi :
./venv/bin/python cli.py --cv samples/cv_exemple_jean_dupont.docx --job samples/offre_fullstack.txt
```

---

## 📁 Structure du Projet

```text
ATS/
├── app.py                     # Dashboard Web Streamlit (3 onglets)
├── cli.py                     # Interface Terminal CLI
├── run.sh                     # Script de démarrage rapide
├── requirements.txt           # Dépendances Python
├── core/
│   ├── analyzer.py            # Orchestrateur du pipeline d'analyse
│   ├── enterprise_scorer.py   # Moteur de décision & Knockout Rules
│   ├── job_parser.py          # Analyseur d'offres (Must-Have vs Nice-to-Have)
│   ├── matcher.py             # Matching de compétences & TF-IDF sémantique
│   ├── parser.py              # Parseur de documents PDF & DOCX (Word)
│   ├── scorer.py              # Barème transparent de 100 points
│   ├── skills_db.py           # Dictionnaire normalisé de compétences & alias
│   ├── timeline_parser.py     # Reconstitution de l'historique de carrière & diplômes
│   └── visual_auditor.py      # Audit visuel, typographie et marges
├── samples/                   # Exemples de CVs et d'offres de test
└── tests/                     # Suite de tests unitaires (unittest)
```

---

## 🧪 Tests

Exécuter la suite complète de tests unitaires :
```bash
./venv/bin/python -m unittest discover tests
```

---

## 📄 Licence
Open-Source sous licence MIT.
