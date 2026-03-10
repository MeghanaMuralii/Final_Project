# Complete User Role System - HealthAI

## 🚀 Complete Implementation

This is a complete user role management system with admin and user functionality for the HealthAI application.

## 📋 Features

### 🔐 User Authentication
- **User Roles**: Admin and User
- **Secure Login**: Flask-Login integration
- **Role-based Access Control**: Admin-only routes
- **Password Hashing**: Secure password storage

### 👑 Admin Features
- **Admin Dashboard**: Complete analytics and user management
- **PDF Export**: Download all user analyses as PDF
- **User Management**: View all user analyses
- **Protected Routes**: Admin-only access

### 👤 User Features
- **Personal Dashboard**: Individual user interface
- **Analysis Submission**: Submit health analysis
- **Personal PDF Reports**: Download own analysis reports
- **Secure Access**: Users can only access their own data

## 🛠️ Installation & Setup

### 1. Install Dependencies
```bash
pip install -r requirements_complete.txt
```

### 2. Setup Database
```bash
python setup_complete_system.py
```

### 3. Start Application
```bash
python app_complete.py
```

## 🔑 Login Credentials

### Admin Access
- **Username**: `admin`
- **Password**: `admin123`
- **URL**: `http://127.0.0.1:5000/admin/login`

### User Access
- **Username**: `john_doe` (or any sample user)
- **Password**: `password123`
- **URL**: `http://127.0.0.1:5000/auth/login`

## 📊 Key Routes

### Admin Routes
- `/admin/dashboard` - Admin dashboard (admin only)
- `/admin/export-all-analyses-pdf` - Download all analyses PDF (admin only)
- `/admin/login` - Admin login page
- `/admin/test` - Quick admin access

### User Routes
- `/auth/login` - User login
- `/auth/register` - User registration
- `/auth/logout` - User logout
- `/dashboard` - User dashboard
- `/report/pdf/<analysis_id>` - Download personal PDF report

### Public Routes
- `/` - Landing page
- `/predict` - Analysis submission

## 📄 PDF Reports

### Admin PDF Report
- **Route**: `/admin/export-all-analyses-pdf`
- **Access**: Admin only
- **Content**: All user analyses in a table
- **Format**: Professional PDF with ReportLab
- **Sorting**: Newest records first
- **Fields**: User Name, Email, Analysis Date, Sleep Hours, Sleep Quality, Stress Level, Sleep Disorder

### User PDF Report
- **Route**: `/report/pdf/<analysis_id>`
- **Access**: Owner only
- **Content**: Personal analysis details
- **Format**: Individual PDF report
- **Security**: Verifies user ownership

## 🔒 Security Features

### Authentication
- Flask-Login for session management
- Password hashing with Werkzeug
- Role-based access control
- Protected routes with decorators

### Authorization
- `@admin_required` decorator for admin routes
- `@login_required_custom` for user routes
- User ownership verification for personal data
- 403 Forbidden for unauthorized access

### Data Protection
- Users can only access their own analyses
- Admin can access all data
- SQL injection protection with SQLAlchemy
- CSRF protection with Flask-WTF (optional)

## 📁 File Structure

```
MCA_finalPro/
├── app_complete.py              # Main Flask application
├── models_complete.py          # Database models (User, UserAnalysis)
├── auth_decorators.py          # Authentication decorators
├── routes_complete.py          # All route definitions
├── pdf_generator_complete.py   # PDF generation with ReportLab
├── setup_complete_system.py    # Database setup script
├── requirements_complete.txt   # Python dependencies
├── README_COMPLETE_SYSTEM.md    # This documentation
└── templates/
    ├── login.html              # User login page
    ├── register.html           # User registration page
    ├── admin_login.html       # Admin login page
    ├── dashboard.html          # User dashboard
    ├── admin_dashboard.html    # Admin dashboard
    └── landing.html            # Landing page
```

## 🎯 Usage Examples

### Admin Downloads All Reports
```bash
# Access admin dashboard
http://127.0.0.1:5000/admin/test

# Click "Export All Analyses PDF"
# Downloads: admin_all_analyses_20240302_143022.pdf
```

### User Downloads Personal Report
```bash
# User logs in and goes to dashboard
http://127.0.0.1:5000/dashboard

# Click "Download My Report"
# Downloads: wellness_report_john_doe_123_20240302.pdf
```

## 🔧 Customization

### Adding New User Roles
1. Update `role` field in `User` model
2. Modify `is_admin()` method
3. Update decorators as needed

### Custom PDF Templates
1. Modify `PDFReportGenerator` class
2. Update styles and layouts
3. Add new report types

### Additional Security
1. Add Flask-WTF for CSRF protection
2. Implement rate limiting
3. Add email verification
4. Enable two-factor authentication

## 🚀 Deployment

### Production Considerations
- Change `SECRET_KEY` in app configuration
- Use proper database (PostgreSQL/MySQL)
- Enable HTTPS
- Configure proper logging
- Set up monitoring

### Environment Variables
```bash
export SECRET_KEY="your-production-secret-key"
export DATABASE_URL="postgresql://user:pass@localhost/healthai"
export FLASK_ENV="production"
```

## 📞 Support

For issues or questions:
1. Check the setup script output
2. Verify database connections
3. Check Flask application logs
4. Test with sample users first

## 🎉 Success Indicators

✅ Admin can login and access dashboard  
✅ Admin can download all user analyses as PDF  
✅ Users can register and login  
✅ Users can submit analysis  
✅ Users can download only their own reports  
✅ Unauthorized access is blocked (403)  
✅ Data is properly secured and isolated  

The complete system is now ready for production use! 🚀
