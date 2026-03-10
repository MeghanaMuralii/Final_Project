from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from io import BytesIO
from datetime import datetime

class PDFReportGenerator:
    """Complete PDF report generator using ReportLab."""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.title_style = ParagraphStyle(
            'CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=18,
            spaceAfter=30,
            alignment=1,  # Center
            textColor=colors.darkblue
        )
        self.heading_style = ParagraphStyle(
            'CustomHeading',
            parent=self.styles['Heading2'],
            fontSize=14,
            spaceAfter=12,
            textColor=colors.darkblue
        )
    
    def generate_admin_report(self, analyses_data):
        """Generate admin PDF report with all user analyses."""
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, 
                               rightMargin=72, leftMargin=72,
                               topMargin=72, bottomMargin=18)
        
        story = []
        
        # Title
        title = Paragraph("Complete User Analysis Report", self.title_style)
        story.append(title)
        story.append(Spacer(1, 12))
        
        # Report info
        report_date = datetime.now().strftime("%B %d, %Y")
        info_text = f"Generated on: {report_date}<br/>Total Analyses: {len(analyses_data)}"
        info = Paragraph(info_text, self.styles['Normal'])
        story.append(info)
        story.append(Spacer(1, 20))
        
        # Table data
        table_data = [['User Name', 'Email', 'Analysis Date', 'Sleep Hours', 
                      'Sleep Quality', 'Stress Level', 'Sleep Disorder']]
        
        # Sort by newest first
        sorted_analyses = sorted(analyses_data, 
                              key=lambda x: x.get('created_at', ''), 
                              reverse=True)
        
        for analysis in sorted_analyses:
            table_data.append([
                analysis.get('full_name', 'N/A'),
                analysis.get('email', 'N/A'),
                self.format_date(analysis.get('created_at')),
                f"{analysis.get('sleep_hours', 0):.1f}",
                f"{analysis.get('sleep_quality', 0)}/10",
                analysis.get('stress_level', 'N/A'),
                analysis.get('disorder', 'N/A')
            ])
        
        # Create table
        table = Table(table_data, repeatRows=1)
        
        # Style table
        table_style = TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ])
        
        table.setStyle(table_style)
        story.append(table)
        
        # Build PDF
        doc.build(story)
        buffer.seek(0)
        return buffer
    
    def generate_user_report(self, analysis_data):
        """Generate individual user PDF report."""
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4,
                               rightMargin=72, leftMargin=72,
                               topMargin=72, bottomMargin=18)
        
        story = []
        
        # Title
        title = Paragraph("Personal Health Analysis Report", self.title_style)
        story.append(title)
        story.append(Spacer(1, 12))
        
        # User info
        user_info = f"""
        <b>Name:</b> {analysis_data.get('full_name', 'N/A')}<br/>
        <b>Email:</b> {analysis_data.get('email', 'N/A')}<br/>
        <b>Analysis Date:</b> {self.format_date(analysis_data.get('created_at'))}<br/>
        <b>Age:</b> {analysis_data.get('age', 'N/A')} years
        """
        user_para = Paragraph(user_info, self.styles['Normal'])
        story.append(user_para)
        story.append(Spacer(1, 20))
        
        # Results section
        results_heading = Paragraph("Analysis Results", self.heading_style)
        story.append(results_heading)
        
        results_data = [
            ['Metric', 'Value', 'Status'],
            ['Sleep Hours', f"{analysis_data.get('sleep_hours', 0):.1f} hours", 
             self.get_sleep_status(analysis_data.get('sleep_hours', 0))],
            ['Sleep Quality', f"{analysis_data.get('sleep_quality', 0)}/10", 
             self.get_quality_status(analysis_data.get('sleep_quality', 0))],
            ['Stress Level', analysis_data.get('stress_level', 'N/A'), 
             self.get_stress_status(analysis_data.get('stress_level', 'N/A'))],
            ['Sleep Disorder', analysis_data.get('disorder', 'N/A'), 
             'See Doctor' if analysis_data.get('disorder') != 'Normal Sleep Pattern' else 'Normal'],
            ['Risk Level', analysis_data.get('risk_level', 'N/A'), 
             self.get_risk_status(analysis_data.get('risk_level', 'N/A'))]
        ]
        
        results_table = Table(results_data)
        results_table_style = TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ])
        results_table.setStyle(results_table_style)
        story.append(results_table)
        
        # Build PDF
        doc.build(story)
        buffer.seek(0)
        return buffer
    
    def format_date(self, date_str):
        """Format date string."""
        if not date_str:
            return 'N/A'
        try:
            date_obj = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
            return date_obj.strftime("%Y-%m-%d %H:%M")
        except:
            return date_str
    
    def get_sleep_status(self, hours):
        """Get sleep status based on hours."""
        if hours >= 7 and hours <= 9:
            return "Good"
        elif hours < 6:
            return "Poor"
        else:
            return "Fair"
    
    def get_quality_status(self, quality):
        """Get quality status based on score."""
        if quality >= 7:
            return "Good"
        elif quality <= 4:
            return "Poor"
        else:
            return "Fair"
    
    def get_stress_status(self, stress_level):
        """Get stress status."""
        if stress_level == 'Low':
            return "Good"
        elif stress_level == 'High':
            return "Concerning"
        else:
            return "Moderate"
    
    def get_risk_status(self, risk_level):
        """Get risk status."""
        if risk_level == 'Low':
            return "Low Risk"
        elif risk_level == 'High':
            return "High Risk"
        else:
            return "Moderate Risk"
