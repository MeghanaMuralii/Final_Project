# Admin Dashboard Implementation

## Overview
Complete admin dashboard with user analytics, charts, and authentication for the HealthAI application.

## Features Implemented

### 1. Database Model (`models.py`)
- **UserAnalysis** table with fields:
  - `id` (Primary Key)
  - `user_id` (Optional string identifier)
  - `age` (Integer)
  - `sleep_hours` (Float)
  - `sleep_quality` (Integer, 1-10 scale)
  - `stress_level` (String: Low/Medium/High)
  - `created_at` (DateTime)

### 2. Admin Authentication
- **Login Route**: `/admin/login`
- **Credentials**: admin / admin123
- **Session Management**: Secure admin sessions
- **Protection**: `@admin_required` decorator for admin-only routes

### 3. Admin Dashboard (`/admin/dashboard`)
#### Summary Cards:
- Total analyses count
- High stress users count
- Low sleep quality count
- Average sleep hours

#### Charts (Chart.js):
1. **Bar Chart**: Users by stress level (Low/Medium/High)
2. **Pie Chart**: Sleep quality distribution (≤4 vs >4)
3. **Line Chart**: Last 7 days submissions trend

### 4. Navigation Integration
- Admin Dashboard link appears in sidebar only for admin users
- Conditional rendering using `{% if session.get('is_admin') %}`
- Styled with shield icon

### 5. API Endpoint
- **Route**: `/api/analysis` (POST)
- **Purpose**: Submit user analysis data
- **Response**: JSON success/error messages

## File Structure

```
c:\MCA_finalPro\
├── models.py                    # UserAnalysis database model
├── templates\
│   ├── admin_login.html        # Admin login page
│   ├── admin_dashboard.html     # Admin dashboard with charts
│   └── sidebar.html             # Updated with admin navigation
├── app.py                       # Main Flask app with admin routes
└── create_sample_data.py        # Script to populate sample data
```

## Usage Instructions

### 1. Setup Database
```bash
cd c:\MCA_finalPro
python create_sample_data.py
```

### 2. Start Application
```bash
python app.py
```

### 3. Access Admin Dashboard
1. Navigate to: `http://127.0.0.1:5000/admin/login`
2. Login with: `admin` / `admin123`
3. Redirected to admin dashboard

### 4. View Analytics
- Summary cards show key metrics
- Interactive charts display data visualizations
- Real-time data from UserAnalysis table

## Security Features

1. **Session-based Authentication**: Secure admin sessions
2. **Route Protection**: `@admin_required` decorator
3. **Automatic Redirect**: Non-admin users redirected to login
4. **Logout Functionality**: Clear admin sessions

## Technical Implementation

### Flask Routes
- `@app.route('/admin/login')` - Admin authentication
- `@app.route('/admin/logout')` - Admin logout
- `@app.route('/admin/dashboard')` - Main dashboard
- `@app.route('/api/analysis')` - Data submission API

### Database Queries
- Stress level distribution aggregation
- Sleep quality classification
- 7-day trend analysis
- Summary statistics calculation

### Frontend Technologies
- **Chart.js**: Interactive data visualizations
- **Bootstrap 5**: Responsive UI framework
- **Font Awesome**: Icon library
- **Custom CSS**: Matching application design

## Sample Data
The `create_sample_data.py` script generates:
- 30 sample analysis records
- Random data over last 7 days
- Realistic age, sleep, and stress distributions
- Proper datetime formatting

## Future Enhancements
1. User management functionality
2. Export data to CSV/Excel
3. Date range filtering
4. Real-time data updates
5. More detailed analytics

## Notes
- Admin credentials should be changed in production
- Database automatically creates tables on first run
- Charts are responsive and mobile-friendly
- All routes are properly protected with authentication
