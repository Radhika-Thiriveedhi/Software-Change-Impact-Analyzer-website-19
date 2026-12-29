"""Report generation service using ReportLab (PDF) and Pandas (CSV/JSON)."""

import json
import uuid
from pathlib import Path
from typing import Any, Optional

from flask import current_app
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from graph.graph_exporter import export_dependencies_csv
from models.report_model import ReportModel
from services.analysis_service import AnalysisService
from utils.helpers import slugify, utc_now_str

# Strictly zero-blue palette for PDF styling matching the ImpactScope UI
PDF_CHARCOAL = colors.HexColor("#1B1917")
PDF_TERRACOTTA = colors.HexColor("#B84A27")
PDF_SAGE = colors.HexColor("#2C5E44")
PDF_OCHRE = colors.HexColor("#A86414")
PDF_CRIMSON = colors.HexColor("#9D2B2B")
PDF_SAND = colors.HexColor("#F6F4EF")
PDF_STONE_BORDER = colors.HexColor("#D4CDC0")
PDF_MUTED = colors.HexColor("#6B6358")


class ReportService:
    """Generates downloadable PDF impact reports and structured dependency exports."""

    @staticmethod
    def generate_pdf_report(
        project_id: int,
        impact_summary: Optional[dict[str, Any]] = None,
        custom_title: str = "",
    ) -> dict[str, Any]:
        """Generate a polished multi-section ReportLab PDF report for a project."""
        overview = AnalysisService.get_project_overview(project_id)
        project = overview["project"]
        files = overview["files"]
        risk_results = overview["risk_results"]
        cycles = overview["cycles"]
        recs = overview["recommendations"]
        latest = overview["latest_analysis"]

        reports_dir = Path(current_app.config["REPORTS_FOLDER"])
        reports_dir.mkdir(parents=True, exist_ok=True)
        filename = f"impactscope_{slugify(project['name'])}_{uuid.uuid4().hex[:8]}.pdf"
        out_path = (reports_dir / filename).resolve()

        title = custom_title.strip() or f"ImpactScope Analysis Report - {project['name']} ({project['version_label']})"

        doc = SimpleDocTemplate(
            str(out_path),
            pagesize=letter,
            leftMargin=0.65 * inch,
            rightMargin=0.65 * inch,
            topMargin=0.65 * inch,
            bottomMargin=0.65 * inch,
            title=title,
        )

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "IS_Title",
            parent=styles["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=19,
            textColor=PDF_CHARCOAL,
            spaceAfter=4,
        )
        subtitle_style = ParagraphStyle(
            "IS_Subtitle",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=9.5,
            textColor=PDF_MUTED,
            spaceAfter=14,
        )
        section_style = ParagraphStyle(
            "IS_Section",
            parent=styles["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=12.5,
            textColor=PDF_TERRACOTTA,
            spaceBefore=12,
            spaceAfter=6,
        )
        body_style = ParagraphStyle(
            "IS_Body",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=9.5,
            leading=13.5,
            textColor=PDF_CHARCOAL,
            spaceAfter=6,
        )

        story: list[Any] = [
            Paragraph(title, title_style),
            Paragraph(
                f"Generated {utc_now_str()} UTC &nbsp;|&nbsp; Source: {project['source_type'].upper()} &nbsp;|&nbsp; "
                f"Static AST &amp; NetworkX Analysis (Zero Code Execution)",
                subtitle_style,
            ),
        ]

        # 1. Executive Summary Metrics Table
        story.append(Paragraph("1. Project Architecture Summary", section_style))
        total_local_deps = len(overview["local_dependencies"])
        total_ext_deps = len(overview["external_dependencies"])
        avg_risk = latest["avg_risk_score"] if latest else 0.0
        high_risk = latest["high_risk_count"] if latest else 0

        summary_rows = [
            ["Metric", "Value", "Metric", "Value"],
            ["Source Files", str(project["file_count"]), "Local Module Imports", str(total_local_deps)],
            ["Total Lines of Code", str(project["total_loc"]), "External / Stdlib Imports", str(total_ext_deps)],
            ["Functions / Methods", str(project["total_functions"]), "Circular Import Cycles", str(cycles["cycle_count"])],
            ["Classes Defined", str(project["total_classes"]), "High / Critical Risk Modules", f"{high_risk} (avg {avg_risk})"],
        ]
        summary_table = Table(summary_rows, colWidths=[1.9 * inch, 1.5 * inch, 2.0 * inch, 1.5 * inch])
        summary_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), PDF_CHARCOAL),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 9),
                    ("BACKGROUND", (0, 1), (-1, -1), PDF_SAND),
                    ("FONTNAME", (0, 1), (0, -1), "Helvetica-Bold"),
                    ("FONTNAME", (2, 1), (2, -1), "Helvetica-Bold"),
                    ("GRID", (0, 0), (-1, -1), 0.5, PDF_STONE_BORDER),
                    ("PADDING", (0, 0), (-1, -1), 6),
                ]
            )
        )
        story.append(summary_table)
        story.append(Spacer(1, 10))

        # 2. Risk & Hotspot Table
        story.append(Paragraph("2. Module Risk & Coupling Breakdown", section_style))
        if risk_results:
            risk_rows = [["Module Path", "Score", "Level", "Fan-In", "Fan-Out", "Complexity", "Cycle"]]
            for item in risk_results[:18]:
                risk_rows.append(
                    [
                        item["file_path"],
                        f"{item['risk_score']:.1f}",
                        item["risk_level"],
                        str(item["fan_in"]),
                        str(item["fan_out"]),
                        str(item["complexity_score"]),
                        "Yes" if item["cycle_involvement"] else "No",
                    ]
                )
            risk_table = Table(
                risk_rows,
                colWidths=[2.35 * inch, 0.65 * inch, 0.85 * inch, 0.65 * inch, 0.7 * inch, 0.9 * inch, 0.6 * inch],
            )
            risk_table.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, 0), PDF_CHARCOAL),
                        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PDF_SAND]),
                        ("GRID", (0, 0), (-1, -1), 0.5, PDF_STONE_BORDER),
                        ("ALIGN", (1, 1), (-1, -1), "CENTER"),
                        ("PADDING", (0, 0), (-1, -1), 5),
                    ]
                )
            )
            story.append(risk_table)
        else:
            story.append(Paragraph("No risk records available yet for this project.", body_style))

        # 3. Circular Dependencies
        story.append(Paragraph("3. Circular Import Detection", section_style))
        if cycles["cycles"]:
            for cyc in cycles["cycles"][:12]:
                story.append(
                    Paragraph(
                        f"<b>[{cyc['severity']}]</b> {cyc['cycle_type']}: <font name='Courier'>{cyc['display']}</font>",
                        body_style,
                    )
                )
        else:
            story.append(Paragraph("No circular imports were detected across local project modules.", body_style))

        # 4. Impact Summary (if provided or stored)
        story.append(Paragraph("4. Recent Change Impact Observations", section_style))
        recent_impacts = overview["recent_impacts"]
        if impact_summary and impact_summary.get("impact_records"):
            for rec in impact_summary["impact_records"][:15]:
                story.append(
                    Paragraph(
                        f"<b>[{rec['impact_level'].upper()}]</b> {rec['affected_file_path']} — {rec['reason']}",
                        body_style,
                    )
                )
        elif recent_impacts:
            for rec in recent_impacts[:12]:
                story.append(
                    Paragraph(
                        f"<b>[{rec['impact_level'].upper()}]</b> {rec['affected_file_path']} "
                        f"(from {rec['target_file_path']}) — {rec['reason']}",
                        body_style,
                    )
                )
        else:
            story.append(
                Paragraph(
                    f"Project contains {len(files)} scanned modules. Run an Impact Simulation to capture specific blast-radius paths.",
                    body_style,
                )
            )

        # 5. Engineering Recommendations
        story.append(Paragraph("5. Prioritized Testing & Refactoring Recommendations", section_style))
        for rec in recs[:10]:
            story.append(
                Paragraph(
                    f"<b>[{rec['priority']} - {rec['category']}] {rec['title']}</b><br/>"
                    f"<i>Why:</i> {rec['rationale']}<br/>"
                    f"<i>Action:</i> {rec['action']}",
                    body_style,
                )
            )

        doc.build(story)
        file_size = out_path.stat().st_size if out_path.exists() else 0
        summary_text = (
            f"{project['file_count']} files, {total_local_deps} local deps, "
            f"{cycles['cycle_count']} cycle(s), {high_risk} high-risk module(s)."
        )
        report_id = ReportModel.create(
            project_id=project_id,
            analysis_id=int(latest["id"]) if latest else None,
            title=title,
            report_type="impact_pdf",
            file_path=str(out_path),
            file_size=file_size,
            summary_text=summary_text,
        )
        return {
            "report_id": report_id,
            "title": title,
            "file_path": str(out_path),
            "file_size": file_size,
            "summary_text": summary_text,
        }

    @staticmethod
    def export_dependencies_as_csv(project_id: int) -> tuple[str, str]:
        """Export project dependencies as CSV text and recommended filename."""
        overview = AnalysisService.get_project_overview(project_id)
        csv_text = export_dependencies_csv(overview["dependencies"])
        filename = f"{slugify(overview['project']['name'])}_dependencies.csv"
        return csv_text, filename

    @staticmethod
    def export_overview_as_json(project_id: int) -> tuple[str, str]:
        """Export project dependency and risk analysis as JSON."""
        overview = AnalysisService.get_project_overview(project_id)
        payload = {
            "project": overview["project"],
            "stats": overview["graph_metrics"],
            "cycles": overview["cycles"],
            "risk_results": overview["risk_results"],
            "dependencies": overview["dependencies"],
            "recommendations": overview["recommendations"],
        }
        filename = f"{slugify(overview['project']['name'])}_analysis.json"
        return json.dumps(payload, indent=2, default=str), filename
