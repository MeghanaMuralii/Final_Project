from flask import Blueprint, render_template, request, redirect, url_for, flash, make_response, abort
from flask_login import login_required, current_user
from models_complete import db, User, UserAnalysis
from auth_decorators import admin_required, login_required_custom
from pdf_generator_complete import PDFReportGenerator
from datetime import datetime

# Create blueprint
main_bp = Blueprint('main', __name__)
auth_bp = Blueprint('auth', __name__)
admin_bp = Blueprint('admin', __name__)

# Initialize PDF generator
pdf_generator = PDFReportGenerator()

# Authentication Routes
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Handle user login."""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password) and user.is_active:
            from flask_login import login_user
            login_user(user)
            
            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)
            
            if user.is_admin():
                return redirect(url_for('admin.admin_dashboard'))
            else:
                return redirect(url_for('main.dashboard'))
        else:
            flash('Invalid username or password!', 'error')
    
    return render_template('login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """Handle user registration."""
    if request.method == 'POST':
        try:
            # Get form data
            full_name = request.form.get('full_name', '').strip()
            username = request.form.get('username', '').strip()
            email = request.form.get('email', '').strip()
            password = request.form.get('password', '')
            confirm_password = request.form.get('confirm_password', '')
            terms = request.form.get('terms')
            
            # Validation
            if not all([full_name, username, email, password, confirm_password]):
                return render_template('register.html', error='All fields are required!')
            
            if password != confirm_password:
                return render_template('register.html', error='Passwords do not match!')
            
            if len(password) < 8:
                return render_template('register.html', error='Password must be at least 8 characters long!')
            
            if not terms:
                return render_template('register.html', error='You must agree to the Terms of Service!')
            
            # Check if user already exists
            if User.query.filter_by(username=username).first():
                return render_template('register.html', error='Username already exists!')
            
            if User.query.filter_by(email=email).first():
                return render_template('register.html', error='Email already registered!')
            
            # Create new user with 'user' role (force regular user role)
            new_user = User(
                username=username,
                email=email,
                full_name=full_name,
                role='user'  # Force regular user role
            )
            new_user.set_password(password)
            
            # Save to database
            db.session.add(new_user)
            db.session.commit()
            
            flash(f'Account created successfully! You can now login with your username: {username}', 'success')
            return redirect(url_for('auth.login'))
            
        except Exception as e:
            print(f"Registration Error: {e}")
            return render_template('register.html', error='An error occurred during registration. Please try again.')
    
    return render_template('register.html')

@auth_bp.route('/logout')
@login_required_custom
def logout():
    """Handle user logout."""
    from flask_login import logout_user
    logout_user()
    flash('You have been logged out successfully!', 'info')
    return redirect(url_for('auth.login'))

# Main Routes
@main_bp.route('/')
def index():
    """Landing page."""
    return render_template('landing.html')

@main_bp.route('/dashboard')
@login_required_custom
def dashboard():
    """User dashboard."""
    return render_template('dashboard.html')

@main_bp.route('/predict', methods=['POST'])
@login_required_custom
def predict():
    """Handle analysis prediction."""
    try:
        # Collect all inputs from form
        form_keys = ['age', 'sleep_dur', 'activity', 'bmi', 'caffeine', 'screen', 'quality', 'latency', 'waso']
        input_data = [float(request.form[k]) for k in form_keys]
        
        # ML Prediction or fallback
        from app import model
        if model is not None:
            code = int(model.predict([__import__('numpy').array(input_data)])[0])
        else:
            # Fallback: simple rule-based prediction
            age, sleep_dur, activity, bmi, caffeine, screen, quality, latency, waso = input_data
            
            # Simple scoring system
            score = 0
            if sleep_dur < 7: score += 1
            if quality < 5: score += 1
            if caffeine > 2: score += 1
            if screen > 6: score += 1
            if latency > 30: score += 1
            
            code = min(2, score)  # 0, 1, or 2
        
        # Get analysis details
        def get_analysis_details(code):
            analysis = {
                0: ("Healthy / Low Stress", "Excellent patterns! Keep maintaining this routine.", ["General Physician"]),
                1: ("Fair / Medium Stress", "Moderate stress detected. Consider reducing screen time.", ["Wellness Coach", "General Physician"]),
                2: ("Poor / High Stress", "Warning: High stress levels. Consultation recommended.", ["Dr. R. Nair (Neurologist)", "Psychologist"])
            }
            return analysis.get(code, ("Unknown", "N/A", []))
        
        status, advice, docs = get_analysis_details(code)
        
        # Save analysis to database
        stress_level = "Low" if code == 0 else ("Medium" if code == 1 else "High")
        
        new_analysis = UserAnalysis(
            user_id=current_user.id,
            age=input_data[0],
            sleep_hours=input_data[1],
            sleep_quality=input_data[6],
            stress_level=stress_level,
            bmi=input_data[3],
            caffeine=input_data[4],
            screen_time=input_data[5],
            sleep_latency=input_data[7],
            waso=input_data[8]
        )
        
        db.session.add(new_analysis)
        db.session.commit()
        
        flash('Analysis completed successfully!', 'success')
        return render_template('dashboard.html', result=status, recommendation=advice, doctors=docs)
        
    except Exception as e:
        print(f"Prediction Error: {e}")
        flash(f"Error during analysis: {e}", 'error')
        return redirect(url_for('main.dashboard'))

# Admin Routes
@admin_bp.route('/admin/dashboard')
@admin_required
def admin_dashboard():
    """Admin dashboard with analytics."""
    
    # Get all analysis records
    analyses = UserAnalysis.query.all()
    
    # Calculate summary statistics
    total_analyses = len(analyses)
    high_stress_count = len([a for a in analyses if a.stress_level == 'High'])
    sleep_disorder_count = len([a for a in analyses if a.determine_sleep_disorder() != 'Normal Sleep Pattern'])
    low_sleep_quality_count = len([a for a in analyses if a.sleep_quality <= 4])
    
    # Prepare data for charts
    stress_level_data = [
        len([a for a in analyses if a.stress_level == 'Low']),
        len([a for a in analyses if a.stress_level == 'Medium']),
        len([a for a in analyses if a.stress_level == 'High'])
    ]
    
    sleep_disorder_data = [
        len([a for a in analyses if a.determine_sleep_disorder() == 'Normal Sleep Pattern']),
        len([a for a in analyses if a.determine_sleep_disorder() != 'Normal Sleep Pattern'])
    ]
    
    sleep_quality_data = [
        len([a for a in analyses if a.sleep_quality <= 4]),
        len([a for a in analyses if a.sleep_quality > 4])
    ]
    
    # Last 7 days data
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=7)
    recent_analyses = [a for a in analyses if a.created_at >= start_date]
    
    # Generate last 7 days labels and data
    last_7_days_labels = []
    last_7_days_data = []
    
    for i in range(7):
        date = end_date - timedelta(days=6-i)
        date_str = date.strftime('%b %d')
        last_7_days_labels.append(date_str)
        
        # Count analyses for this date
        day_count = len([a for a in recent_analyses 
                       if a.created_at.date() == date.date()])
        last_7_days_data.append(day_count)
    
    # Enhanced user details with disorders and risk levels
    user_details = []
    for analysis in analyses:
        try:
            user_details.append(analysis.to_dict())
        except Exception as e:
            print(f"Error processing analysis {analysis.id}: {e}")
            continue
    
    return render_template('admin_dashboard.html',
                       total_analyses=total_analyses,
                       high_stress_count=high_stress_count,
                       sleep_disorder_count=sleep_disorder_count,
                       low_sleep_quality_count=low_sleep_quality_count,
                       stress_level_data=stress_level_data,
                       sleep_disorder_data=sleep_disorder_data,
                       sleep_quality_data=sleep_quality_data,
                       last_7_days_labels=last_7_days_labels,
                       last_7_days_data=last_7_days_data,
                       user_details=user_details)

@admin_bp.route('/admin/export-all-analyses-pdf')
@admin_required
def export_all_analyses_pdf():
    """Export all user analyses as PDF (admin only)."""
    try:
        # Get all analyses with user info
        all_analyses = UserAnalysis.query.all()
        all_users_data = []
        
        for analysis in all_analyses:
            try:
                # Create user data manually
                user_data = {
                    'id': analysis.id,
                    'user_id': analysis.user_id,
                    'username': analysis.user.username if analysis.user else 'Anonymous',
                    'full_name': analysis.user.full_name if analysis.user else 'Anonymous User',
                    'email': analysis.user.email if analysis.user else 'unknown@example.com',
                    'age': analysis.age,
                    'sleep_hours': analysis.sleep_hours,
                    'sleep_quality': analysis.sleep_quality,
                    'stress_level': analysis.stress_level,
                    'disorder': analysis.determine_sleep_disorder(),
                    'risk_level': analysis.determine_risk_level(),
                    'created_at': analysis.created_at.isoformat() if analysis.created_at else None
                }
                
                all_users_data.append(user_data)
                
            except Exception as e:
                print(f"Error processing analysis {analysis.id}: {e}")
                continue
        
        print(f"Generating PDF for {len(all_users_data)} user analyses")
        
        # Generate PDF
        pdf_buffer = pdf_generator.generate_admin_report(all_users_data)
        
        # Create response
        response = make_response(pdf_buffer.getvalue())
        response.headers['Content-Type'] = 'application/pdf'
        response.headers['Content-Disposition'] = f'attachment; filename=admin_all_analyses_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf'
        
        print("Admin PDF generated successfully")
        return response
        
    except Exception as e:
        print(f"Admin PDF generation error: {e}")
        flash('Error generating admin report. Please try again.', 'error')
        return redirect(url_for('admin.admin_dashboard'))

# User PDF Report Route
@main_bp.route('/report/pdf/<int:analysis_id>')
@login_required_custom
def download_user_report(analysis_id):
    """Download individual user analysis PDF."""
    try:
        # Get analysis
        analysis = UserAnalysis.query.get_or_404(analysis_id)
        
        # Verify ownership
        if analysis.user_id != current_user.id:
            abort(403)  # Forbidden
        
        # Get analysis data
        analysis_data = analysis.to_dict()
        
        # Generate PDF
        pdf_buffer = pdf_generator.generate_user_report(analysis_data)
        
        # Create response
        response = make_response(pdf_buffer.getvalue())
        response.headers['Content-Type'] = 'application/pdf'
        response.headers['Content-Disposition'] = f'attachment; filename wellness_report_{current_user.username}_{analysis_id}_{datetime.now().strftime("%Y%m%d")}.pdf'
        
        return response
        
    except Exception as e:
        print(f"User PDF generation error: {e}")
        flash('Error generating your report. Please try again.', 'error')
        return redirect(url_for('main.dashboard'))

# Error handlers
@main_bp.app_errorhandler(403)
def forbidden(error):
    """Handle 403 Forbidden error."""
    flash('Access denied. You do not have permission to view this page.', 'error')
    return redirect(url_for('main.dashboard'))

@main_bp.app_errorhandler(404)
def not_found(error):
    """Handle 404 Not Found error."""
    flash('Page not found.', 'error')
    return redirect(url_for('main.dashboard'))

# Helper function to register all blueprints
def register_blueprints(app):
    """Register all blueprints with the Flask app."""
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(admin_bp)
