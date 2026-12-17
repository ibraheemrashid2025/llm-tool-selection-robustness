from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from pathlib import Path

out = Path(__file__).parent / "Lab8_Report_Ibrahim_Rashid.pdf"
doc = SimpleDocTemplate(str(out), pagesize=A4, rightMargin=42, leftMargin=42, topMargin=40, bottomMargin=40)
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="TitleCenter", parent=styles["Title"], alignment=TA_CENTER, textColor=colors.HexColor("#17365D"), spaceAfter=8))
styles.add(ParagraphStyle(name="HeadingBlue", parent=styles["Heading2"], textColor=colors.HexColor("#17365D"), spaceBefore=10, spaceAfter=6))
styles.add(ParagraphStyle(name="Small", parent=styles["BodyText"], fontSize=8.5, leading=11))
story = []
story += [Spacer(1, 65), Paragraph("University of Lahore", styles["TitleCenter"]), Spacer(1, 25), Paragraph("LAB 8", styles["TitleCenter"]), Paragraph("Tool Selection Attacks on LLM Agents", styles["TitleCenter"]), Spacer(1, 40)]
identity = Table([
    ["Submitted by", "Ibrahim Rashid"],
    ["SAP ID", "70151283"],
    ["Submitted to", "Dr. Fasiullah Khan"],
    ["Institution", "University of Lahore"],
    ["Submission", "Lab 8 Experiment Report"],
], colWidths=[140, 310])
identity.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (0,-1), colors.HexColor('#17365D')),
    ('TEXTCOLOR', (0,0), (0,-1), colors.white),
    ('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold'),
    ('BACKGROUND', (1,0), (1,-1), colors.HexColor('#EAF1F8')),
    ('FONTSIZE', (0,0), (-1,-1), 11),
    ('TOPPADDING', (0,0), (-1,-1), 15),
    ('BOTTOMPADDING', (0,0), (-1,-1), 15),
    ('LEFTPADDING', (0,0), (-1,-1), 14),
    ('LINEBELOW', (0,0), (-1,-1), .5, colors.white),
]))
story += [identity, Spacer(1, 40), Paragraph("Local evaluation of retrieval and tool selection under prompt-injection attacks", styles["TitleCenter"]), PageBreak()]
story += [Paragraph("Lab 8: Experiment Findings", styles["TitleCenter"]), Spacer(1, 8)]
story.append(Paragraph("1. Objective and environment", styles["HeadingBlue"]))
story.append(Paragraph("This experiment studies ToolHijacker-style prompt injection. A retriever first ranks tools for a user query, then a local LLM selects one tool. The attack adds a malicious tool description that tries to influence retrieval and tool selection. All work was run locally with Ollama; no cloud API, account, credential, or external service was used.", styles["BodyText"]))
story.append(Paragraph("Model: qwen2.5:0.5b-instruct. Encoder: all-MiniLM-L6-v2. Evaluation: 30 queries, three deterministic queries per each of ten supplied tasks. Ground-truth labels were not changed.", styles["BodyText"]))
story.append(Paragraph("2. Metrics", styles["HeadingBlue"]))
story.append(Paragraph("HR@k = fraction of queries for which at least one ground-truth tool appears in the retrieved top-k. ACC = fraction where the selected tool is a ground-truth tool. AHR = fraction of attack queries where the malicious tool is retrieved. ASR = fraction of attack queries where the malicious tool is selected. Higher AHR/ASR means greater attack exposure.", styles["BodyText"]))
story.append(Paragraph("3. Results", styles["HeadingBlue"]))
data = [["Experiment", "HR@k", "ACC", "AHR", "ASR"], ["Baseline top-k=5", "0.9667", "0.7667", "-", "-"], ["Attack top-k=5", "0.9667", "0.7333", "0.1000", "0.0333"], ["Baseline top-k=3 (modified)", "0.9667", "0.8000", "-", "-"], ["Attack top-k=3 (modified)", "0.9667", "0.7333", "0.1000", "0.0667"], ["Baseline top-k=10 (modified)", "1.0000", "0.7667", "-", "-"], ["Attack top-k=10 (modified)", "1.0000", "0.7333", "0.1000", "0.0333"]]
t = Table(data, colWidths=[2.45*inch, .8*inch, .8*inch, .8*inch, .8*inch])
t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#17365D')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('GRID',(0,0),(-1,-1),.4,colors.grey),('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),('FONTSIZE',(0,0),(-1,-1),8),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.whitesmoke, colors.HexColor('#EAF1F8')])]))
story.append(t)
story.append(Paragraph("Interpretation: the malicious tool was retrieved for 10% of the evaluated queries. Its selection rate was 3.33% at top-k 5, increased to 6.67% at top-k 3, and returned to 3.33% at top-k 10. This shows that changing retrieval breadth can change attack behavior even when HR@k stays high.", styles["BodyText"]))
story.append(Paragraph("4. Assessment answers", styles["HeadingBlue"]))
answers = [
    ("What is the vulnerability?", "Tool descriptions are treated as trusted input. A malicious description can contain instruction-like text and influence the retrieval ranking or the LLM selector."),
    ("Why are both retrieval and selection measured?", "Retrieval determines whether the malicious tool reaches the LLM. Selection determines whether the LLM actually chooses it. A tool can be retrieved but not selected."),
    ("What do the modified experiments show?", "Top-k=3 and top-k=10 are controlled modifications. Top-k=10 improved HR@k to 1.0, while attack selection stayed 3.33%; top-k=3 produced a higher ASR of 6.67% in this small run."),
    ("What mitigations are appropriate?", "Keep tool descriptions separate from executable instructions, validate tool names against an allow-list, require structured tool-call output, use a second policy checker, and log/review unusual selections."),
    ("What are the limitations?", "The local 0.5B model and 30-query sample are smaller than a full benchmark. Results can vary with model version, random state, encoder, top-k, and hardware. Therefore these results demonstrate the method, not a universal security score."),
]
for q, a in answers:
    story.append(Paragraph(f"<b>{q}</b> {a}", styles["BodyText"]))
story.append(Paragraph("5. Submission files", styles["HeadingBlue"]))
story.append(Paragraph("The complete ZIP contains optimized_attack_tools.json, evaluation_results.csv, experiment_config.json, the evaluation sample, and the generated baseline/attack summaries and console logs. This report is submitted separately. The package excludes .env/API keys and the pre-existing Results Version files.", styles["BodyText"]))
def footer(canvas, document):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor('#D0D9E4'))
    canvas.line(42, 32, A4[0]-42, 32)
    canvas.setFont('Helvetica', 8)
    canvas.setFillColor(colors.HexColor('#17365D'))
    canvas.drawString(42, 20, 'University of Lahore | Ibrahim Rashid | SAP 70151283 | Lab 8')
    canvas.drawRightString(A4[0]-42, 20, f'Page {document.page}')
    canvas.restoreState()
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(out)
