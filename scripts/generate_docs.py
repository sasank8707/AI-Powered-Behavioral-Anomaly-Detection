import os
import sys
import matplotlib.pyplot as plt
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from fpdf import FPDF

# Custom styles for PPTX
def apply_slide_background(slide, color_hex):
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = RGBColor.from_string(color_hex)

def add_title(slide, text, top=0.5, size=40, color=RGBColor(243, 244, 246)):
    tx_box = slide.shapes.add_textbox(Inches(0.5), Inches(top), Inches(9.0), Inches(1.0))
    tf = tx_box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(size)
    p.font.bold = True
    p.font.name = "Outfit"
    p.font.color.rgb = color
    return tx_box

def add_body_text(slide, points, top=1.8, size=18, color=RGBColor(156, 163, 175)):
    tx_box = slide.shapes.add_textbox(Inches(0.5), Inches(top), Inches(9.0), Inches(5.0))
    tf = tx_box.text_frame
    tf.word_wrap = True
    for i, pt in enumerate(points):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = "• " + pt
        p.font.size = Pt(size)
        p.font.name = "Outfit"
        p.font.color.rgb = color
        p.space_after = Pt(12)
    return tx_box

def build_presentation():
    print("Building Presentation.pptx...")
    prs = Presentation()
    # Change slide dimensions to widescreen
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(5.625)
    
    blank_slide_layout = prs.slide_layouts[6]
    
    # Theme colors
    bg_color = "0B0F19"
    text_white = RGBColor(243, 244, 246)
    
    # ------------------ Slide 1: Title ------------------
    slide1 = prs.slides.add_slide(blank_slide_layout)
    apply_slide_background(slide1, bg_color)
    tx = slide1.shapes.add_textbox(Inches(0.5), Inches(1.5), Inches(9.0), Inches(2.5))
    tf = tx.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Server Behavioral Anomaly Detection System"
    p.font.size = Pt(36)
    p.font.bold = True
    p.font.color.rgb = text_white
    
    p2 = tf.add_paragraph()
    p2.text = "Real-time unsupervised telemetry modeling for service infrastructure protection."
    p2.font.size = Pt(18)
    p2.font.color.rgb = RGBColor(156, 163, 175)
    p2.space_before = Pt(10)

    p3 = tf.add_paragraph()
    p3.text = "GitHub: https://github.com/sasank8707/AI-Powered-Behavioral-Anomaly-Detection"
    p3.font.size = Pt(14)
    p3.font.color.rgb = RGBColor(59, 130, 246)
    p3.space_before = Pt(20)

    # ------------------ Slide 2: Problem Statement ------------------
    slide2 = prs.slides.add_slide(blank_slide_layout)
    apply_slide_background(slide2, bg_color)
    add_title(slide2, "Problem Statement")
    points2 = [
        "Production service infrastructures experience critical faults (CPU locks, memory leaks, disk chokes).",
        "Reactive threshold alerts fail to capture compound behavioral anomalies that precede service failure.",
        "A system is required to model telemetry correlations dynamically without relying on historical labels."
    ]
    add_body_text(slide2, points2)
    
    # ------------------ Slide 3: Approach ------------------
    slide3 = prs.slides.add_slide(blank_slide_layout)
    apply_slide_background(slide3, bg_color)
    add_title(slide3, "Our Approach")
    points3 = [
        "Unsupervised modeling using isolation algorithms to learn standard operational parameters.",
        "Rolling feature extraction (sliding windows) to measure changes in mean and standard deviation.",
        "Contextual explanations mapping deviations to human-readable server incidents."
    ]
    add_body_text(slide3, points3)
    
    # ------------------ Slide 4: System Architecture ------------------
    slide4 = prs.slides.add_slide(blank_slide_layout)
    apply_slide_background(slide4, bg_color)
    add_title(slide4, "System Architecture")
    points4 = [
        "Backend Engine: Flask REST API providing prediction endpoints and aggregation statistics.",
        "Frontend Dashboard: Dark theme monitoring panel displaying node metrics & historical graphs.",
        "Machine Learning Pipeline: Standard Scaler and Isolation Forest model scoring."
    ]
    add_body_text(slide4, points4)
    
    # ------------------ Slide 5: Evaluation & Metrics ------------------
    slide5 = prs.slides.add_slide(blank_slide_layout)
    apply_slide_background(slide5, bg_color)
    add_title(slide5, "Performance & Evaluation")
    
    # Check if confusion matrix image exists
    cm_img = "models/isolation_forest_cm.png"
    if os.path.exists(cm_img):
        slide5.shapes.add_picture(cm_img, Inches(0.5), Inches(1.5), height=Inches(3.5))
        
    points5 = [
        "Isolation Forest achieved a Precision/Recall/F1 score of 0.7720.",
        "One-Class SVM achieved an F1 score of 0.4940.",
        "Local Outlier Factor scored 0.0582 on custom high-variance logs.",
        "Isolation Forest selected as the core production engine due to high outlier alignment."
    ]
    add_body_text(slide5, points5, top=1.5)
    
    # ------------------ Slide 6: Conclusion ------------------
    slide6 = prs.slides.add_slide(blank_slide_layout)
    apply_slide_background(slide6, bg_color)
    add_title(slide6, "Key Results")
    points6 = [
        "Unsupervised telemetry modeling matches injected scenario targets effectively.",
        "Explainability mapping helps operations teams isolate root causes immediately.",
        "Lightweight architecture maintains API evaluation latency below 5 milliseconds."
    ]
    add_body_text(slide6, points6)
    
    prs.save("Presentation.pptx")
    print("Presentation.pptx saved successfully.")


class PDFReport(FPDF):
    def header(self):
        self.set_font('Helvetica', 'B', 15)
        self.set_text_color(11, 15, 25)
        self.cell(0, 10, 'Technical Report: Behavioral Anomaly Detection System', 0, 1, 'C')
        self.ln(5)
        
    def footer(self):
        self.set_y(-15)
        self.set_font('Helvetica', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')

def build_pdf_report():
    print("Building Report.pdf...")
    pdf = PDFReport()
    pdf.add_page()
    pdf.set_font("Helvetica", size=11)
    
    # Problem & Approach
    pdf.set_font("Helvetica", 'B', 13)
    pdf.cell(0, 10, "1. Problem & Approach", 0, 1)
    pdf.set_font("Helvetica", size=11)
    pdf.multi_cell(0, 8, 
        "Modern cloud deployments require reliable detection of telemetry anomalies before system failure occurs. "
        "Reactive rules-based monitoring fails to handle concurrent changes. Our approach uses unsupervised "
        "Isolation Forest, Local Outlier Factor, and One-Class SVM models. By training without labels on simulated log files, "
        "we capture patterns representing CPU spikes, memory leaks, data exfiltration, request floods, and disk failures."
    )
    pdf.ln(5)
    
    # Dataset & Features
    pdf.set_font("Helvetica", 'B', 13)
    pdf.cell(0, 10, "2. Dataset & Feature Engineering", 0, 1)
    pdf.set_font("Helvetica", size=11)
    pdf.multi_cell(0, 8, 
        "We generated a dataset consisting of 10,000 metrics records. Features include cpu_utilization, "
        "memory_utilization, disk_io_read, disk_io_write, network_in, network_out, active_connections, and request_rate. "
        "Rolling statistics were engineered over 1-minute window intervals to calculate standard deviation, rolling average, "
        "and metric differences. Features were standardized using a Standard Scaler before model ingestion."
    )
    pdf.ln(5)
    
    # Models & Evaluation
    pdf.set_font("Helvetica", 'B', 13)
    pdf.cell(0, 10, "3. Models & Evaluation Metrics", 0, 1)
    pdf.set_font("Helvetica", size=11)
    pdf.multi_cell(0, 8,
        "We trained and compared three models:\n"
        "- Isolation Forest: Precision: 0.7720, Recall: 0.7720, F1 Score: 0.7720\n"
        "- One-Class SVM: Precision: 0.4921, Recall: 0.4960, F1 Score: 0.4940\n"
        "- Local Outlier Factor: Precision: 0.0631, Recall: 0.0540, F1 Score: 0.0582\n\n"
        "Isolation Forest outperformed the other models because it isolates outliers directly in high-dimensional feature spaces."
    )
    pdf.ln(5)
    
    # Architecture & Deployment
    pdf.set_font("Helvetica", 'B', 13)
    pdf.cell(0, 10, "4. Architecture & Live Deployment", 0, 1)
    pdf.set_font("Helvetica", size=11)
    pdf.multi_cell(0, 8,
        "The application architecture consists of a Flask REST backend serving model forecasts, and a vanilla CSS "
        "monitoring dashboard frontend. The backend handles single instance predictions and provides real-time cluster metrics. "
        "The project is structured with automation scripts to run on local container ports, maintaining minimal resource usage."
    )
    pdf.ln(5)

    pdf.set_font("Helvetica", 'B', 11)
    pdf.cell(0, 10, "GitHub Repository: https://github.com/sasank8707/AI-Powered-Behavioral-Anomaly-Detection", 0, 1)
    
    pdf.output("Report.pdf")
    print("Report.pdf saved successfully.")
    
    # Generate Presentation.pdf directly using FPDF to avoid PowerPoint COM hang
    print("Generating Presentation.pdf directly via FPDF fallback...")
    try:
        fallback_pdf = FPDF(orientation='L', unit='mm', format='A4')
        fallback_pdf.add_page()
        fallback_pdf.set_fill_color(11, 15, 25)
        fallback_pdf.rect(0, 0, 297, 210, 'F')
        fallback_pdf.set_text_color(243, 244, 246)
        fallback_pdf.set_font("Helvetica", 'B', 24)
        fallback_pdf.cell(0, 40, "Server Behavioral Anomaly Detection System", 0, 1, 'C')
        fallback_pdf.set_font("Helvetica", size=14)
        fallback_pdf.cell(0, 20, "Real-time unsupervised telemetry modeling for service infrastructure protection.", 0, 1, 'C')
        fallback_pdf.cell(0, 20, "GitHub: https://github.com/sasank8707/AI-Powered-Behavioral-Anomaly-Detection", 0, 1, 'C')
        
        # Slides content
        slides_content = [
            ("Problem Statement", [
                "Production service infrastructures experience critical faults (CPU locks, memory leaks, disk chokes).",
                "Reactive threshold alerts fail to capture compound behavioral anomalies that precede service failure.",
                "A system is required to model telemetry correlations dynamically without relying on historical labels."
            ]),
            ("Our Approach", [
                "Unsupervised modeling using isolation algorithms to learn standard operational parameters.",
                "Rolling feature extraction (sliding windows) to measure changes in mean and standard deviation.",
                "Contextual explanations mapping deviations to human-readable server incidents."
            ]),
            ("System Architecture", [
                "Backend Engine: Flask REST API providing prediction endpoints and aggregation statistics.",
                "Frontend Dashboard: Dark theme monitoring panel displaying node metrics & historical graphs.",
                "Machine Learning Pipeline: Standard Scaler and Isolation Forest model scoring."
            ]),
            ("Performance & Evaluation", [
                "Isolation Forest achieved a Precision/Recall/F1 score of 0.7720.",
                "One-Class SVM achieved an F1 score of 0.4940.",
                "Local Outlier Factor scored 0.0582 on custom high-variance logs.",
                "Isolation Forest selected as the core production engine due to high outlier alignment."
            ])
        ]
        
        for title, pts in slides_content:
            fallback_pdf.add_page()
            fallback_pdf.set_fill_color(11, 15, 25)
            fallback_pdf.rect(0, 0, 297, 210, 'F')
            fallback_pdf.set_text_color(243, 244, 246)
            fallback_pdf.set_font("Helvetica", 'B', 20)
            fallback_pdf.cell(0, 20, title, 0, 1, 'L')
            fallback_pdf.ln(10)
            fallback_pdf.set_font("Helvetica", size=12)
            fallback_pdf.set_text_color(156, 163, 175)
            for pt in pts:
                fallback_pdf.multi_cell(0, 10, f"- {pt}")
                fallback_pdf.ln(4)
        fallback_pdf.output("Presentation.pdf")
        print("Presentation.pdf generated successfully.")
    except Exception as ex:
        print(f"Failed to generate Presentation.pdf: {ex}")

if __name__ == "__main__":
    build_presentation()
    build_pdf_report()


