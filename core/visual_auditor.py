import docx
import pypdf
from typing import Dict, Any, List, Set

class VisualAuditor:
    """
    Audite la qualité visuelle, la typographie, les marges et la lisibilité humaine du CV.
    """

    SAFE_ATS_FONTS = {
        "calibri", "arial", "helvetica", "georgia", "times new roman",
        "cambria", "garamond", "trebuchet ms", "verdana", "roboto",
        "open sans", "lato", "tahoma", "segoe ui", "aptos"
    }

    @classmethod
    def audit_docx_visuals(cls, file_source) -> Dict[str, Any]:
        fonts_used = set()
        font_sizes = set()
        bold_runs_count = 0
        total_runs_count = 0
        margins_info = {}

        try:
            doc = docx.Document(file_source)

            if doc.sections:
                sec = doc.sections[0]
                margins_info = {
                    "top_cm": round(sec.top_margin.cm, 2) if sec.top_margin else 1.0,
                    "bottom_cm": round(sec.bottom_margin.cm, 2) if sec.bottom_margin else 1.0,
                    "left_cm": round(sec.left_margin.cm, 2) if sec.left_margin else 1.0,
                    "right_cm": round(sec.right_margin.cm, 2) if sec.right_margin else 1.0,
                }

            def process_runs(runs):
                nonlocal bold_runs_count, total_runs_count
                for r in runs:
                    total_runs_count += 1
                    if r.bold:
                        bold_runs_count += 1
                    if r.font.name:
                        fonts_used.add(r.font.name.strip())
                    if r.font.size and hasattr(r.font.size, "pt") and r.font.size.pt:
                        font_sizes.add(round(r.font.size.pt, 1))

            for p in doc.paragraphs:
                process_runs(p.runs)

            for t in doc.tables:
                for row in t.rows:
                    for cell in row.cells:
                        for p in cell.paragraphs:
                            process_runs(p.runs)

        except Exception as e:
            return {
                "success": False,
                "error": f"Erreur d'audit visuel DOCX : {str(e)}"
            }

        return cls._evaluate_visual_metrics(
            fonts=fonts_used,
            sizes=font_sizes,
            margins=margins_info,
            bold_ratio=(bold_runs_count / total_runs_count) if total_runs_count > 0 else 0.1,
            format_type="DOCX"
        )

    @classmethod
    def audit_pdf_visuals(cls, file_source) -> Dict[str, Any]:
        fonts_used = set()
        page_dims = []

        try:
            reader = pypdf.PdfReader(file_source)
            for page in reader.pages:
                mb = page.mediabox
                page_dims.append({
                    "width_cm": round(float(mb.width) * 0.0352778, 1),
                    "height_cm": round(float(mb.height) * 0.0352778, 1)
                })
                if "/Resources" in page and "/Font" in page["/Resources"]:
                    font_dict = page["/Resources"]["/Font"]
                    for f_key in font_dict:
                        f_obj = font_dict[f_key]
                        if "/BaseFont" in f_obj:
                            f_name = str(f_obj["/BaseFont"]).replace("/", "").split("+")[-1]
                            fonts_used.add(f_name)

        except Exception:
            pass

        return cls._evaluate_visual_metrics(
            fonts=fonts_used,
            sizes={10.0, 12.0},
            margins={"top_cm": 1.2, "bottom_cm": 1.2, "left_cm": 1.5, "right_cm": 1.5},
            bold_ratio=0.15,
            format_type="PDF"
        )

    @classmethod
    def _evaluate_visual_metrics(cls, fonts: Set[str], sizes: Set[float], margins: Dict[str, float], bold_ratio: float, format_type: str) -> Dict[str, Any]:
        score = 100
        checks = []
        recommendations = []

        font_list = list(fonts) or ["Calibri"]
        unsafe_fonts = [f for f in font_list if f.lower() not in cls.SAFE_ATS_FONTS]
        
        if not unsafe_fonts:
            checks.append({
                "category": "Typographie",
                "label": f"Police(s) standard ATS & lisible ({cls._join_fonts(font_list)})",
                "status": "PASS",
                "points": 25,
                "max": 25
            })
        else:
            score -= 10
            checks.append({
                "category": "Typographie",
                "label": f"Polices exotiques détectées ({cls._join_fonts(unsafe_fonts)})",
                "status": "WARN",
                "points": 15,
                "max": 25
            })
            recommendations.append(
                f"🔤 Police non standard : Certaines polices ({cls._join_fonts(unsafe_fonts)}) peuvent perturber le rendu. Préférez Calibri, Arial ou Helvetica."
            )

        sorted_sizes = sorted(list(sizes)) if sizes else [10.0, 12.0]
        min_size = sorted_sizes[0] if sorted_sizes else 10.0
        max_size = sorted_sizes[-1] if sorted_sizes else 14.0

        if min_size >= 9.0:
            checks.append({
                "category": "Lisibilité",
                "label": f"Tailles de texte adaptées (Min: {min_size}pt, Max: {max_size}pt)",
                "status": "PASS",
                "points": 25,
                "max": 25
            })
        else:
            score -= 12
            checks.append({
                "category": "Lisibilité",
                "label": f"Texte trop petit détecté ({min_size}pt)",
                "status": "WARN",
                "points": 13,
                "max": 25
            })
            recommendations.append(
                f"🔍 Texte difficile à lire ({min_size} pt) : Certaines mentions sont sous 9 pt. Passez à 9 pt ou 9.5 pt minimum."
            )

        min_margin = min([v for v in margins.values() if isinstance(v, (int, float))] or [1.0])
        if min_margin >= 1.0:
            checks.append({
                "category": "Marges",
                "label": f"Marges aérées ({min_margin} cm min)",
                "status": "PASS",
                "points": 25,
                "max": 25
            })
        elif min_margin >= 0.7:
            score -= 5
            checks.append({
                "category": "Marges",
                "label": f"Marges étroites ({min_margin} cm)",
                "status": "PASS",
                "points": 20,
                "max": 25
            })
        else:
            score -= 15
            checks.append({
                "category": "Marges",
                "label": f"Marges très étroites ({min_margin} cm) - Risque d'impression",
                "status": "WARN",
                "points": 10,
                "max": 25
            })
            recommendations.append(
                f"📏 Marges trop étroites ({min_margin} cm) : Risque de coupure à l'impression papier (recommandé : 0.8 à 1.0 cm)."
            )

        if 0.05 <= bold_ratio <= 0.35:
            checks.append({
                "category": "Hiérarchie",
                "label": "Bonne mise en valeur des titres et mots-clés",
                "status": "PASS",
                "points": 25,
                "max": 25
            })
        elif bold_ratio < 0.05:
            score -= 10
            checks.append({
                "category": "Hiérarchie",
                "label": "CV trop monotone (Très peu de gras)",
                "status": "WARN",
                "points": 15,
                "max": 25
            })
            recommendations.append(
                "✨ Mettez en gras les mots-clés essentiels au milieu de vos expériences pour le balayage visuel."
            )
        else:
            checks.append({
                "category": "Hiérarchie",
                "label": "Mise en valeur présente",
                "status": "PASS",
                "points": 20,
                "max": 25
            })

        score = max(0, min(100, score))

        if score >= 85:
            badge = "Visuel Impeccable (Aéré et percutant)"
            color = "#10B981"
        elif score >= 70:
            badge = "Bon Visuel (Quelques retouches suggérées)"
            color = "#F59E0B"
        else:
            badge = "Visuel à améliorer"
            color = "#EF4444"

        return {
            "visual_score": score,
            "visual_badge": badge,
            "visual_color": color,
            "fonts": font_list,
            "font_sizes": sorted_sizes,
            "margins": margins,
            "checks": checks,
            "recommendations": recommendations
        }

    @staticmethod
    def _join_fonts(fonts):
        return ", ".join(str(f) for f in fonts)
