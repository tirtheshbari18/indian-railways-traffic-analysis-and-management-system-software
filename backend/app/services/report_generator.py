import io
import csv
from typing import List, Dict, Any
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

class ReportGenerator:
    """
    Railway Operations Analysis Report Generator.
    Produces high-fidelity CSV and PDF reports for official railway audit & planning.
    """

    @staticmethod
    def generate_csv_crossings(events: List[Dict[str, Any]]) -> str:
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow([
            "Crossing ID", "Corridor", "Train 1 Number", "Train 1 Name", "Train 1 Direction",
            "Train 2 Number", "Train 2 Name", "Train 2 Direction", "Location / Section",
            "Scheduled Time", "Verification Status", "Confidence", "Notes"
        ])
        for ev in events:
            writer.writerow([
                ev.get("id", ""),
                ev.get("corridor_name", ""),
                ev.get("train1_number", ""),
                ev.get("train1_name", ""),
                ev.get("train1_direction", ""),
                ev.get("train2_number", ""),
                ev.get("train2_name", ""),
                ev.get("train2_direction", ""),
                ev.get("location_name", ""),
                ev.get("scheduled_crossing_time", ""),
                ev.get("verification_status", ""),
                f"{int(ev.get('confidence_score', 0) * 100)}%",
                ev.get("notes", "")
            ])
        return output.getvalue()

    @staticmethod
    def generate_csv_overtakings(events: List[Dict[str, Any]]) -> str:
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow([
            "Overtake ID", "Corridor", "Overtaking Train No", "Overtaking Train Name", "Overtaking Category",
            "Overtaken Train No", "Overtaken Train Name", "Overtaken Category", "Location / Station",
            "Scheduled Time", "Overtaken Halt (Mins)", "Time Difference (Mins)", "Verification Status", "Confidence"
        ])
        for ev in events:
            writer.writerow([
                ev.get("id", ""),
                ev.get("corridor_name", ""),
                ev.get("overtaking_train_number", ""),
                ev.get("overtaking_train_name", ""),
                ev.get("overtaking_category", ""),
                ev.get("overtaken_train_number", ""),
                ev.get("overtaken_train_name", ""),
                ev.get("overtaken_category", ""),
                ev.get("location_name", ""),
                ev.get("scheduled_overtake_time", ""),
                ev.get("overtaken_halt_minutes", 0),
                ev.get("scheduled_time_diff_min", 0),
                ev.get("verification_status", ""),
                f"{int(ev.get('confidence_score', 0) * 100)}%"
            ])
        return output.getvalue()

    @staticmethod
    def generate_csv_intermediate(analysis: Dict[str, Any]) -> str:
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow([
            "Seq", "Station Code", "Station Name", "Distance From Origin (km)",
            "Inter-Station Distance (km)", "Platforms", "Loop Lines", "Stopping Trains",
            "Passing Trains", "Crossing Events", "Overtaking Events", "Yard Records"
        ])
        for st in analysis.get("intermediate_stations", []):
            writer.writerow([
                st.get("sequence", ""),
                st.get("station_code", ""),
                st.get("station_name", ""),
                st.get("distance_from_origin", 0.0),
                st.get("distance_from_previous", 0.0),
                st.get("platforms", 0),
                st.get("loop_lines", 0),
                st.get("trains_stopping_count", 0),
                st.get("trains_passing_count", 0),
                st.get("crossing_count", 0),
                st.get("overtaking_count", 0),
                st.get("yard_records_count", 0)
            ])
        return output.getvalue()

    @staticmethod
    def generate_pdf_report(
        title: str,
        subtitle: str,
        headers: List[str],
        data_rows: List[List[str]],
        summary_stats: Dict[str, Any] = None
    ) -> bytes:
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=landscape(letter),
            rightMargin=24,
            leftMargin=24,
            topMargin=24,
            bottomMargin=24
        )
        elements = []
        styles = getSampleStyleSheet()

        title_style = ParagraphStyle(
            'ReportTitle',
            parent=styles['Heading1'],
            fontSize=16,
            leading=20,
            textColor=colors.HexColor("#0f172a"),
            spaceAfter=4
        )
        subtitle_style = ParagraphStyle(
            'ReportSubtitle',
            parent=styles['Normal'],
            fontSize=10,
            leading=13,
            textColor=colors.HexColor("#475569"),
            spaceAfter=12
        )

        elements.append(Paragraph(f"INDIAN RAILWAYS TRAFFIC ANALYSIS & MANAGEMENT PLATFORM", ParagraphStyle('HeaderMeta', fontSize=8, textColor=colors.HexColor("#b91c1c"), fontName="Helvetica-Bold")))
        elements.append(Paragraph(title, title_style))
        elements.append(Paragraph(f"{subtitle} | Generated for Railway Operations Support & Decision Simulation", subtitle_style))

        if summary_stats:
            summary_text = "<b>Summary Indicators:</b> " + " | ".join(f"{k}: <b>{v}</b>" for k, v in summary_stats.items())
            elements.append(Paragraph(summary_text, ParagraphStyle('Summary', fontSize=9, textColor=colors.HexColor("#1e293b"), spaceAfter=10)))

        # Format Table
        table_content = [headers] + data_rows
        # Limit row height / wrap text if long
        wrapped_content = []
        for row in table_content:
            wrapped_row = []
            for item in row:
                wrapped_row.append(Paragraph(str(item), ParagraphStyle('CellText', fontSize=8, leading=10)))
            wrapped_content.append(wrapped_row)

        report_table = Table(wrapped_content, repeatRows=1)
        report_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#0284c7")),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.HexColor("#f8fafc"), colors.HexColor("#ffffff")]),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ]))
        elements.append(report_table)

        doc.build(elements)
        return buffer.getvalue()
