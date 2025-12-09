
# AI Calling and Chatting Agent

## Overview

A comprehensive AI-powered communication platform integrating voice calling via Retell AI and WhatsApp messaging via Twilio. It enables businesses to manage customer interactions across multiple channels with advanced analytics and CRM capabilities.

## Features

### Core Functionality
- AI-powered voice calls using Retell AI
- Automated WhatsApp conversations using Twilio
- Admin panel to manage AI agent prompts and monitor system status
- CRM dashboard with analytics and customer insights
- Real-time performance metrics and visualizations

### Key Capabilities
- Multi-channel communication: voice and text
- Dynamic AI agent management
- Detailed call analytics and sentiment tracking
- Modern, responsive UI with dark/light themes
- Live data updates and secure authentication

## Quick Start

### Prerequisites
- Python 3.8 or higher
- Retell AI account and API key
- Twilio account for WhatsApp integration
- OpenAI API key for AI agent responses

### Installation
1. Clone the repository:
```bash
git clone <repository-url>
cd retell-ai_caller
```
2. Install dependencies:
```bash
pip install -r requirements.txt
```
3. Set up environment variables:
```bash
cp env_example.txt .env
```
Edit `.env` with your API keys.

4. Run the application:
```bash
python app.py
```
5. Access the application:
- Main interface: http://localhost:5000
- Admin panel: http://localhost:5000/admin/login
- CRM dashboard: http://localhost:5000/crm/login

## Project Structure

```
retell-ai_caller/
├── app.py
├── config.py
├── whatsapp_agent.py
├── twilio_handler.py
├── csv_data_parser.py
├── test_retell_sdk.py
├── requirements.txt
├── .env
├── crm_data.json
├── templates/
└── static/
```

## Configuration

### Retell AI Setup
1. Create account at [retellai.com](https://retellai.com)
2. Create an agent and get API key and agent ID
3. Set webhook URL to production domain

### Twilio WhatsApp Setup
1. Create Twilio account and configure sandbox or Business API
2. Set webhook URL for WhatsApp

### OpenAI Setup
1. Obtain API key from [OpenAI](https://platform.openai.com)
2. Ensure access to GPT-3.5-turbo model

## Usage Guide

- Voice calling: Enter phone number and start call
- WhatsApp messaging: Send messages; AI agent handles conversations
- Admin panel: Manage AI prompts and monitor system
- CRM dashboard: View analytics and call details

## Analytics & CRM

- Call statistics, cost analysis, sentiment analysis, performance metrics
- Real-time API, CSV import, SDK integration for data

## Authentication & Security

- Default admin and CRM credentials
- Password hashing, session management, protected routes, secure API storage

## UI/UX Features

- Modern glassmorphism design, responsive layout, dark/light themes, smooth animations

## API Endpoints

- `POST /make_call` - Initiate voice call
- `POST /webhook` - Retell AI webhook
- `POST /whatsapp/webhook` - Twilio webhook
- `GET /admin/dashboard` - Admin dashboard
- `GET /crm` - CRM dashboard
- Analytics endpoints for calls and transcripts

## Testing

Run test scripts for Retell SDK, CRM, and admin functionality.

## Deployment

- Set environment variables, configure database, update webhook URLs, enable HTTPS
- Optional Docker deployment provided

## Performance Optimization

- Caching, database optimization, CDN for static assets, monitoring, load balancing

## Troubleshooting

- Retell AI integration: verify API endpoint and agent ID
- WhatsApp issues: verify Twilio credentials
- CRM data loading: check API keys and network connectivity
- Enable debug mode in `.env` with DEBUG=True

## Documentation

- [Retell AI Docs](https://docs.retellai.com)
- [Twilio WhatsApp API](https://www.twilio.com/docs/whatsapp)
- [OpenAI API Reference](https://platform.openai.com/docs)
- Flask documentation and support files included

## Contributing

- Fork repository, create feature branch, make changes, test, submit PR
- Follow PEP 8 guidelines and write tests

## License

MIT License

## Acknowledgments

- Retell AI, Twilio, OpenAI, Flask, Bootstrap

## Support

- Create GitHub issue, review documentation, or contact development team
