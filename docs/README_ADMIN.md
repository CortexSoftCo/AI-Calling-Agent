# AI Calling & Chatting Agent

A comprehensive AI-powered communication platform with a beautiful landing page and admin panel for managing Retell AI voice agent prompts and making intelligent calls.

## 🚀 Features

### Beautiful Landing Page
- **Modern Design**: Glassmorphism effects with gradient backgrounds
- **Smooth Animations**: Floating elements, parallax scrolling, and hover effects
- **Responsive Layout**: Perfect on desktop, tablet, and mobile devices
- **Interactive Elements**: Animated cards, smooth navigation, and engaging visuals
- **Professional Branding**: Modern AI agent branding with clean typography

### Admin Authentication
- Secure login/logout system
- Session management
- Password hashing with Werkzeug
- Protected admin routes

### Prompt Management
- **Current Prompt Editor**: Edit the AI agent's behavior and responses
- **Prompt History**: Track all previous prompt versions with timestamps
- **Reset to Default**: Restore the original booking-focused prompt
- **Real-time Updates**: Changes apply immediately to the Retell AI agent
- **Direct Agent Integration**: Updates the agent's LLM configuration via Retell AI API

### Call Management
- **AI Call Interface**: Make calls using the current prompt
- **Call Status Tracking**: Monitor call progress and results
- **Webhook Integration**: Receive real-time call updates

### Modern UI
- **Responsive Design**: Works on desktop and mobile
- **Glassmorphism Effects**: Modern, beautiful interface
- **Tabbed Interface**: Organized admin dashboard
- **Real-time Feedback**: Success/error messages and animations
- **Live Agent Status**: Real-time monitoring of agent configuration
- **Loading States**: Visual feedback during prompt updates

## 📋 Default AI Agent Prompt

The system comes with a comprehensive booking-focused prompt that includes:

- **Operating Hours**: Monday-Friday 8AM-6PM, Saturday 9AM-4PM, Sunday Closed
- **Services**: Live Music Concert, Theater Play, Business Seminar, Food Festival, Wedding Showcase, Art Exhibition
- **Insurance Providers**: Aetna, Blue Cross Blue Shield, Cigna, United Healthcare, Humana, Medicare, Medicaid, Anthem, Kaiser Permanente, Tricare
- **Caller Information Collection**: First Name, Last Name, Phone Number, Email Address, Insurance Provider
- **Conversation Flow**: 4-step process from greeting to booking confirmation

## 🔐 Admin Access

### Default Credentials
- **Username**: `admin`
- **Password**: `admin123`

⚠️ **Important**: Change these credentials in production!

### Access URLs
- **Landing Page**: `http://localhost:5000/` (Beautiful homepage)
- **Call Interface**: `http://localhost:5000/call`
- **Admin Login**: `http://localhost:5000/admin/login`
- **Admin Dashboard**: `http://localhost:5000/admin/dashboard`
- **Health Check**: `http://localhost:5000/health`

## 🛠️ Installation & Setup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Retell AI**:
   - Update `RETELL_API_KEY` in `app.py`
   - Update `RETELL_AGENT_ID` in `app.py`
   - Update `from_number` in the call payload

3. **Run the Application**:
   ```bash
   python app.py
   ```

4. **Access Admin Panel**:
   - Navigate to `http://localhost:5000`
   - Click "Admin Login" or go directly to `/admin/login`
   - Use default credentials to log in

## 📱 Usage Guide

### Admin Dashboard

1. **Manage Prompt Tab**:
   - Edit the current AI agent prompt
   - Click "Update Prompt" to save changes
   - Click "Reset to Default" to restore original prompt

2. **Prompt History Tab**:
   - View all previous prompt versions
   - See timestamps for each change
   - Preview prompt content

3. **Make Calls Tab**:
   - Access the call interface
   - Make AI calls using current prompt

### Making AI Calls

1. **From Admin Dashboard**:
   - Go to "Make Calls" tab
   - Click "Go to Call Interface"

2. **From Call Interface**:
   - Enter phone number (supports various formats)
   - Click "Initiate AI Call"
   - Monitor call status

3. **Call Status**:
   - View real-time call progress
   - Check duration and start time
   - Handle call results

## 🔧 Technical Details

### File Structure
```
retell-ai_caller/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── templates/
│   ├── index.html         # Call interface
│   ├── admin_login.html  # Admin login page
│   └── admin_dashboard.html # Admin dashboard
├── test_admin.py         # Test script
└── README_ADMIN.md       # This documentation
```

### Key Components

1. **Authentication System**:
   - Session-based authentication
   - Password hashing with Werkzeug
   - Protected routes with decorators

2. **Prompt Storage**:
   - In-memory storage (use database in production)
   - Version history tracking
   - Default prompt restoration

3. **Retell AI Integration**:
   - Dynamic prompt injection
   - Call status monitoring
   - Webhook handling

4. **UI Components**:
   - Responsive design
   - Modern animations
   - Tabbed interface
   - Real-time feedback

### Security Considerations

- Change default admin credentials
- Use environment variables for sensitive data
- Implement rate limiting for production
- Add HTTPS in production
- Consider database storage for prompts

## 🚀 Production Deployment

### Environment Variables
```bash
export FLASK_SECRET_KEY="your-secure-secret-key"
export RETELL_API_KEY="your-retell-api-key"
export RETELL_AGENT_ID="your-agent-id"
export ADMIN_USERNAME="your-admin-username"
export ADMIN_PASSWORD="your-secure-password"
```

### Database Integration
Replace in-memory storage with a proper database:
- PostgreSQL for production
- SQLAlchemy ORM
- Prompt versioning with timestamps
- User management system

### Security Enhancements
- HTTPS/SSL certificates
- Rate limiting
- Input validation
- SQL injection prevention
- XSS protection

## 🧪 Testing

### Test Admin Panel
Run the test script to verify functionality:
```bash
python test_admin.py
```

The test script checks:
- Endpoint accessibility
- Redirect functionality
- Health check status
- Admin panel features

### Test Retell AI Integration
Run the integration test to verify Retell AI connectivity:
```bash
python test_retell_integration.py
```

The integration test checks:
- Agent connection and LLM ID retrieval
- Prompt update functionality
- Agent information verification
- API authentication

## 📞 Support

For issues or questions:
1. Check the health endpoint: `/health`
2. Review application logs
3. Verify Retell AI configuration
4. Test with the provided test script

## 🔄 Updates & Maintenance

### Regular Tasks
- Monitor call success rates
- Review prompt effectiveness
- Update Retell AI configuration
- Backup prompt history
- Security updates

### Future Enhancements
- Multi-user admin system
- Advanced analytics
- Call recording integration
- Custom voice settings
- API documentation
- Mobile app integration

---

**Built with ❤️ using Flask, Retell AI, and modern web technologies**
