# AI Calling and Chatting Agent

A comprehensive AI-powered communication platform that integrates voice calling through Retell AI and WhatsApp messaging through Twilio. This application provides a complete solution for businesses to manage customer interactions across multiple channels with advanced analytics and CRM capabilities.

## 🌟 Features

### Core Functionality
- **Voice Calling**: AI-powered voice calls using Retell AI integration
- **WhatsApp Messaging**: Automated WhatsApp conversations using Twilio
- **Admin Panel**: Manage AI agent prompts and monitor system status
- **CRM Dashboard**: Comprehensive customer relationship management with analytics
- **Real-time Analytics**: Beautiful visualizations of call performance and metrics

### Key Capabilities
- **Multi-channel Communication**: Seamlessly switch between voice and text
- **AI Agent Management**: Dynamic prompt updates for Retell AI agents
- **Call Analytics**: Detailed insights into call performance, sentiment, and costs
- **Responsive Design**: Modern UI with dark/light theme support
- **Real-time Updates**: Live data refresh and monitoring
- **Secure Authentication**: Separate login systems for admin and CRM access

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- Retell AI account and API key
- Twilio account (for WhatsApp integration)
- OpenAI API key (for WhatsApp agent)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd retell-ai_caller
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   cp env_example.txt .env
   ```
   
   Edit `.env` file with your API keys:
   ```env
   # Retell AI Configuration
   RETELL_API_KEY=your_retell_api_key_here
   RETELL_AGENT_ID=your_agent_id_here
   
   # Twilio Configuration (for WhatsApp)
   TWILIO_ACCOUNT_SID=your_twilio_account_sid
   TWILIO_AUTH_TOKEN=your_twilio_auth_token
   TWILIO_WHATSAPP_NUMBER=your_twilio_whatsapp_number
   
   # OpenAI Configuration
   OPENAI_API_KEY=your_openai_api_key
   
   # Flask Configuration
   FLASK_SECRET_KEY=your_secret_key_here
   ```

4. **Run the application**
   ```bash
   python app.py
   ```

5. **Access the application**
   - Main Interface: http://localhost:5000
   - Admin Panel: http://localhost:5000/admin/login
   - CRM Dashboard: http://localhost:5000/crm/login

## 📁 Project Structure

```
retell-ai_caller/
├── app.py                          # Main Flask application
├── config.py                       # Configuration management
├── whatsapp_agent.py               # WhatsApp AI agent logic
├── twilio_handler.py               # Twilio API integration
├── csv_data_parser.py              # CSV data processing for CRM
├── test_retell_sdk.py              # Retell SDK testing
├── requirements.txt                # Python dependencies
├── .env                           # Environment variables (create from env_example.txt)
├── crm_data.json                  # CRM data storage
├── templates/                     # HTML templates
│   ├── landing.html              # Landing page
│   ├── index.html                # Call interface
│   ├── whatsapp.html             # WhatsApp interface
│   ├── admin_login.html          # Admin login page
│   ├── admin_dashboard.html      # Admin dashboard
│   ├── crm_login.html            # CRM login page
│   ├── crm.html                  # CRM main dashboard
│   ├── crm_analytics.html        # CRM analytics page
│   └── crm_calls.html            # CRM call details page
└── static/                       # Static assets (CSS, JS, images)
```

## 🔧 Configuration

### Retell AI Setup
1. Create a Retell AI account at [retellai.com](https://retellai.com)
2. Create an agent and get your API key and agent ID
3. Configure webhook URL: `http://your-domain.com/webhook`

### Twilio WhatsApp Setup
1. Create a Twilio account at [twilio.com](https://twilio.com)
2. Set up WhatsApp sandbox or get WhatsApp Business API
3. Configure webhook URL: `http://your-domain.com/whatsapp/webhook`

### OpenAI Setup
1. Get API key from [OpenAI](https://platform.openai.com)
2. Ensure you have access to GPT-3.5-turbo model

## 🎯 Usage Guide

### Voice Calling
1. Navigate to the Call Interface
2. Enter phone number (with country code)
3. Click "Start Call" to initiate AI-powered call
4. Monitor call status and view call logs

### WhatsApp Messaging
1. Access WhatsApp interface
2. Send messages to WhatsApp numbers
3. AI agent handles conversations automatically
4. View conversation history and analytics

### Admin Panel
1. Login with admin credentials (default: admin/admin123)
2. Update AI agent prompts
3. Monitor agent status and call statistics
4. Manage system configuration

### CRM Dashboard
1. Login with CRM credentials (default: crm/crm123)
2. View comprehensive analytics
3. Browse call details and transcripts
4. Monitor performance metrics

## 📊 Analytics & CRM

### Available Metrics
- **Call Statistics**: Total calls, success rate, duration
- **Cost Analysis**: Call costs and spending trends
- **Sentiment Analysis**: Customer satisfaction tracking
- **Performance Metrics**: Latency, pickup rates, disconnection reasons
- **Channel Analytics**: Inbound vs outbound call analysis

### Data Sources
- **Real-time API**: Live data from Retell AI
- **CSV Import**: Bulk data import from exports
- **SDK Integration**: Advanced data fetching via Retell SDK

## 🔐 Authentication

### Default Credentials
- **Admin Panel**: 
  - Username: `admin`
  - Password: `admin123`
- **CRM Dashboard**: 
  - Username: `crm`
  - Password: `crm123`

### Security Features
- Password hashing with Werkzeug
- Session management
- Protected routes
- Secure API key storage

## 🎨 UI/UX Features

### Design System
- **Modern Glassmorphism**: Beautiful glass-like effects
- **Dark/Light Themes**: Toggle between themes
- **Responsive Design**: Works on all device sizes
- **Smooth Animations**: Engaging user interactions
- **Intuitive Navigation**: Easy-to-use interface

### Theme Support
- Automatic theme detection
- Persistent theme preferences
- Consistent styling across all pages
- Accessibility-friendly color schemes

## 🔌 API Endpoints

### Core Endpoints
- `POST /make_call` - Initiate voice call
- `POST /webhook` - Retell AI webhook handler
- `POST /whatsapp/webhook` - Twilio WhatsApp webhook
- `GET /admin/dashboard` - Admin dashboard
- `GET /crm` - CRM dashboard

### Analytics Endpoints
- `GET /crm/api/analytics` - Get analytics data
- `GET /crm/api/calls` - Get call data
- `POST /crm/api/update` - Update CRM data
- `GET /crm/api/transcript/<call_id>` - Get call transcript

## 🧪 Testing

### Test Scripts
- `test_retell_sdk.py` - Test Retell SDK integration
- `test_retell_crm.py` - Test CRM data fetching
- `test_admin.py` - Test admin functionality

### Running Tests
```bash
python test_retell_sdk.py
python test_retell_crm.py
python test_admin.py
```

## 🚀 Deployment

### Production Setup
1. **Environment Variables**: Set all required API keys
2. **Database**: Configure persistent storage (optional)
3. **Webhooks**: Update webhook URLs to production domain
4. **SSL**: Enable HTTPS for secure webhook handling
5. **Monitoring**: Set up logging and monitoring

### Docker Deployment (Optional)
```dockerfile
FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["python", "app.py"]
```

## 📈 Performance Optimization

### Best Practices
- **Caching**: Implement Redis for session storage
- **Database**: Use PostgreSQL for production data
- **CDN**: Serve static assets via CDN
- **Monitoring**: Set up application monitoring
- **Scaling**: Use load balancers for high traffic

## 🔧 Troubleshooting

### Common Issues

#### Retell AI Integration
- **Issue**: "Failed to initiate call. Status: 404"
- **Solution**: Check API endpoint URL and agent ID

#### WhatsApp Integration
- **Issue**: Messages not sending
- **Solution**: Verify Twilio credentials and webhook configuration

#### CRM Data Loading
- **Issue**: "Failed to update CRM data"
- **Solution**: Check Retell API key and network connectivity

### Debug Mode
Enable debug mode in `.env`:
```env
DEBUG=True
```

## 📚 Documentation

### Additional Resources
- [Retell AI Documentation](https://docs.retellai.com)
- [Twilio WhatsApp API](https://www.twilio.com/docs/whatsapp)
- [OpenAI API Reference](https://platform.openai.com/docs)
- [Flask Documentation](https://flask.palletsprojects.com)

### Support Files
- `WHATSAPP_INTEGRATION.md` - WhatsApp setup guide
- `CRM_INTEGRATION.md` - CRM configuration guide
- `CRM_LOGIN_GUIDE.md` - CRM authentication guide

## 🤝 Contributing

### Development Setup
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

### Code Style
- Follow PEP 8 guidelines
- Use meaningful variable names
- Add comments for complex logic
- Write comprehensive tests

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **Retell AI** for voice AI capabilities
- **Twilio** for WhatsApp messaging infrastructure
- **OpenAI** for AI conversation handling
- **Flask** for the web framework
- **Bootstrap** for UI components

## 📞 Support

For support and questions:
- Create an issue in the repository
- Check the troubleshooting section
- Review the documentation files
- Contact the development team

---

**Built with ❤️ for seamless AI-powered communication**
