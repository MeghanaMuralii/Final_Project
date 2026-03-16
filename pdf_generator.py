from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from datetime import datetime
import io

class PDFReportGenerator:
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.setup_custom_styles()
    
    def setup_custom_styles(self):
        """Setup custom styles for the PDF report."""
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            textColor=colors.darkblue,
            alignment=TA_CENTER,
            borderWidth=0,
            borderColor=colors.transparent
        ))
        
        # Subtitle style
        self.styles.add(ParagraphStyle(
            name='CustomSubtitle',
            parent=self.styles['Heading2'],
            fontSize=16,
            spaceAfter=20,
            textColor=colors.darkblue,
            alignment=TA_LEFT
        ))
        
        # Normal style
        self.styles.add(ParagraphStyle(
            name='CustomNormal',
            parent=self.styles['Normal'],
            fontSize=11,
            spaceAfter=12,
            textColor=colors.black,
            alignment=TA_LEFT
        ))
    
    def generate_user_report(self, user_data, analyses):
        """Generate PDF report for a single user."""
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=18)
        
        story = []
        
        # Title
        title = Paragraph("Intelligent Wellness Analysis - Personal Report", self.styles['CustomTitle'])
        story.append(title)
        story.append(Spacer(1, 20))
        
        # User Information
        user_info = f"""
        <b>User Information:</b><br/>
        Name: {user_data.get('full_name', 'N/A')}<br/>
        Username: {user_data.get('username', 'N/A')}<br/>
        Email: {user_data.get('email', 'N/A')}<br/>
        Role: {user_data.get('role', 'N/A')}<br/>
        Report Generated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}
        """
        user_para = Paragraph(user_info, self.styles['CustomNormal'])
        story.append(user_para)
        story.append(Spacer(1, 20))
        
        # Analysis Results
        subtitle = Paragraph("Analysis Results", self.styles['CustomSubtitle'])
        story.append(subtitle)
        
        if analyses:
            # Create table data
            table_data = [['Date', 'Age', 'Sleep Hours', 'Sleep Quality', 'Stress Level', 'Disorder', 'Risk Level']]
            
            for analysis in analyses:
                table_data.append([
                    analysis.created_at.strftime('%b %d, %Y'),
                    str(analysis.age),
                    f"{analysis.sleep_hours}h",
                    f"{analysis.sleep_quality}/10",
                    analysis.stress_level,
                    analysis.determine_sleep_disorder(),
                    analysis.determine_risk_level()
                ])
            
            # Create table
            table = Table(table_data, repeatRows=1)
            table.setStyle(TableStyle([
                # Header styling
                ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                
                # Data styling
                ('ALIGN', (0, 1), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 10),
                
                # Grid
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
                
                # Column widths
                ('COLWIDTHS', (0, 0), (-1, -1), [1.2*inch, 0.6*inch, 0.8*inch, 1*inch, 1*inch, 1.5*inch, 1*inch])
            ]))
            
            story.append(table)
        else:
            no_data = Paragraph("No analysis data available for this user.", self.styles['CustomNormal'])
            story.append(no_data)
        
        # Summary Statistics
        if analyses:
            story.append(Spacer(1, 30))
            subtitle = Paragraph("Summary Statistics", self.styles['CustomSubtitle'])
            story.append(subtitle)
            
            # Calculate statistics
            total_analyses = len(analyses)
            avg_sleep_hours = sum(a.sleep_hours for a in analyses) / total_analyses
            avg_sleep_quality = sum(a.sleep_quality for a in analyses) / total_analyses
            high_stress_count = len([a for a in analyses if a.stress_level == 'High'])
            disorder_count = len([a for a in analyses if a.determine_sleep_disorder() != 'Normal Sleep Pattern'])
            
            summary_text = f"""
            <b>Total Analyses:</b> {total_analyses}<br/>
            <b>Average Sleep Hours:</b> {avg_sleep_hours:.1f} hours<br/>
            <b>Average Sleep Quality:</b> {avg_sleep_quality:.1f}/10<br/>
            <b>High Stress Occurrences:</b> {high_stress_count}<br/>
            <b>Sleep Disorder Occurrences:</b> {disorder_count}
            """
            
            summary_para = Paragraph(summary_text, self.styles['CustomNormal'])
            story.append(summary_para)
        
        # Build PDF
        doc.build(story)
        buffer.seek(0)
        return buffer
    
    def generate_admin_report(self, users_with_disorders):
        """Generate PDF report for admin with all users having stress or sleep disorders."""
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=18)
        
        story = []
        
        # Title
        title = Paragraph("Intelligent Wellness Analysis - Admin Report", self.styles['CustomTitle'])
        story.append(title)
        story.append(Spacer(1, 20))
        
        # Report Information
        report_info = f"""
        <b>Report Information:</b><br/>
        Report Type: Users with Stress or Sleep Disorders<br/>
        Total Users in Report: {len(users_with_disorders)}<br/>
        Report Generated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}<br/>
        Generated by: System Administrator
        """
        report_para = Paragraph(report_info, self.styles['CustomNormal'])
        story.append(report_para)
        story.append(Spacer(1, 20))
        
        # Users with Disorders
        subtitle = Paragraph("Users Requiring Attention", self.styles['CustomSubtitle'])
        story.append(subtitle)
        
        if users_with_disorders:
            # Create table data
            table_data = [['User Name', 'Age', 'Sleep Hours', 'Sleep Quality', 'Stress Level', 'Disorder', 'Risk Level', 'Date']]
            
            for user_analysis in users_with_disorders:
                table_data.append([
                    user_analysis.get('full_name', 'N/A'),
                    str(user_analysis.get('age', 'N/A')),
                    f"{user_analysis.get('sleep_hours', 'N/A')}h",
                    f"{user_analysis.get('sleep_quality', 'N/A')}/10",
                    user_analysis.get('stress_level', 'N/A'),
                    user_analysis.get('disorder', 'N/A'),
                    user_analysis.get('risk_level', 'N/A'),
                    user_analysis.get('created_at', 'N/A').split('T')[0] if user_analysis.get('created_at') else 'N/A'
                ])
            
            # Create table
            table = Table(table_data, repeatRows=1)
            table.setStyle(TableStyle([
                # Header styling
                ('BACKGROUND', (0, 0), (-1, 0), colors.darkred),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                
                # Data styling
                ('ALIGN', (0, 1), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 9),
                
                # Grid
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
                
                # Column widths
                ('COLWIDTHS', (0, 0), (-1, -1), [1.2*inch, 0.5*inch, 0.7*inch, 0.8*inch, 0.8*inch, 1.2*inch, 0.8*inch, 0.8*inch])
            ]))
            
            story.append(table)
        else:
            no_data = Paragraph("No users with stress or sleep disorders found.", self.styles['CustomNormal'])
            story.append(no_data)
        
        # Summary Statistics
        if users_with_disorders:
            story.append(Spacer(1, 30))
            subtitle = Paragraph("Summary Statistics", self.styles['CustomSubtitle'])
            story.append(subtitle)
            
            # Calculate statistics
            total_users = len(set(u['user_id'] for u in users_with_disorders))
            high_stress_count = len([u for u in users_with_disorders if u.get('stress_level') == 'High'])
            disorder_types = {}
            risk_levels = {'Low': 0, 'Medium': 0, 'High': 0}
            
            for user_analysis in users_with_disorders:
                disorder = user_analysis.get('disorder', 'Unknown')
                disorder_types[disorder] = disorder_types.get(disorder, 0) + 1
                
                risk = user_analysis.get('risk_level', 'Low')
                risk_levels[risk] += 1
            
            summary_text = f"""
            <b>Total Unique Users:</b> {total_users}<br/>
            <b>Total Analyses with Issues:</b> {len(users_with_disorders)}<br/>
            <b>High Stress Cases:</b> {high_stress_count}<br/>
            <b>Risk Distribution:</b> Low: {risk_levels['Low']}, Medium: {risk_levels['Medium']}, High: {risk_levels['High']}<br/><br/>
            <b>Disorder Types:</b><br/>
            """
            
            for disorder, count in disorder_types.items():
                summary_text += f"• {disorder}: {count}<br/>"
            
            summary_para = Paragraph(summary_text, self.styles['CustomNormal'])
            story.append(summary_para)
        
        # Build PDF
        doc.build(story)
        buffer.seek(0)
        return buffer

    def generate_single_analysis_report(self, user_data, current_analysis):
        """Generate PDF report for a single analysis run with all details."""
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=36)
        
        story = []
        
        # Title
        title = Paragraph("Intelligent Wellness Analysis - Individual Report", self.styles['CustomTitle'])
        story.append(title)
        
        timestamp = datetime.now().strftime('%B %d, %Y at %I:%M %p')
        date_para = Paragraph(f"<i>Generated on {timestamp}</i>", self.styles['CustomNormal'])
        story.append(date_para)
        story.append(Spacer(1, 20))
        
        # User Information
        user_info = f"""
        <b>User Profile:</b><br/>
        Name: {user_data.get('full_name', 'N/A')}<br/>
        Email: {user_data.get('email', 'N/A')}<br/>
        """
        user_para = Paragraph(user_info, self.styles['CustomNormal'])
        story.append(user_para)
        story.append(Spacer(1, 15))
        
        # Input Data Summary
        subtitle_inputs = Paragraph("Your Health Inputs", self.styles['CustomSubtitle'])
        story.append(subtitle_inputs)
        
        # Formatting inputs as a small table or list
        inputs = current_analysis.get('inputs', {})
        input_text = f"""
        • <b>Age:</b> {inputs.get('age', 'N/A')} &nbsp; &nbsp; <b>BMI:</b> {inputs.get('bmi', 'N/A')}<br/>
        • <b>Total Sleep Duration:</b> {inputs.get('sleep_dur', 'N/A')} hours<br/>
        • <b>Sleep Quality (1-10):</b> {inputs.get('quality', 'N/A')}<br/>
        • <b>Daily Exercise:</b> {inputs.get('activity', 'N/A')} mins<br/>
        • <b>Screen Time:</b> {inputs.get('screen', 'N/A')} hours &nbsp; &nbsp; <b>Caffeine:</b> {inputs.get('caffeine', 'N/A')} cups<br/>
        """
        input_para = Paragraph(input_text, self.styles['CustomNormal'])
        story.append(input_para)
        story.append(Spacer(1, 15))
        
        # Predictions
        subtitle_predictions = Paragraph("Analysis Predictions", self.styles['CustomSubtitle'])
        story.append(subtitle_predictions)
        
        stress = current_analysis.get('stress_result', 'Unknown')
        disorder = current_analysis.get('sleep_disorder', 'Unknown')
        
        pred_text = f"""
        <b>Predicted Stress Level:</b> <font color="{'red' if 'High' in stress else 'darkorange' if 'Medium' in stress else 'green'}">{stress}</font><br/><br/>
        <b>Predicted Sleep Disorder:</b> <font color="{'green' if disorder == 'Normal Sleep Pattern' else 'purple'}">{disorder}</font>
        """
        pred_para = Paragraph(pred_text, self.styles['CustomNormal'])
        story.append(pred_para)
        story.append(Spacer(1, 15))
        
        # Health Insights
        subtitle_insight = Paragraph("Health Insight", self.styles['CustomSubtitle'])
        story.append(subtitle_insight)
        
        insight_text = current_analysis.get('insight', 'No specific insights generated.')
        insight_para = Paragraph(insight_text, self.styles['CustomNormal'])
        story.append(insight_para)
        story.append(Spacer(1, 15))
        
        # Personalized Tips
        subtitle_tips = Paragraph("Personalized Tips", self.styles['CustomSubtitle'])
        story.append(subtitle_tips)
        
        tips = current_analysis.get('tips', [])
        if tips:
            for t in tips:
                tip_para = Paragraph(f"• {t}", self.styles['CustomNormal'])
                story.append(tip_para)
        else:
            story.append(Paragraph("No tips available.", self.styles['CustomNormal']))
            
        story.append(Spacer(1, 20))
        
        # Medical Guidance
        medical_msg = current_analysis.get('medical_msg', '')
        if medical_msg:
            subtitle_med = Paragraph("Medical Guidance", self.styles['CustomSubtitle'])
            story.append(subtitle_med)
            med_para = Paragraph(medical_msg, self.styles['CustomNormal'])
            story.append(med_para)

        # Build PDF
        doc.build(story)
        buffer.seek(0)
        return buffer
