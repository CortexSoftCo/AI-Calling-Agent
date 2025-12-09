# CRM Dashboard Integration

## Overview

The CRM Dashboard provides comprehensive call analytics and customer relationship management functionality by integrating with Retell AI's API to fetch real-time call data, transcripts, and recordings.

## Features

### 📊 **Call Analytics Dashboard**
- **Real-time Statistics**: Total calls, successful calls, failed calls, total cost, average duration, and sentiment analysis
- **Interactive Table**: Sortable and filterable call data with detailed information
- **Auto-refresh**: Data updates automatically every 5 minutes
- **Manual Update**: Button to manually refresh data from Retell AI

### 📞 **Call Data Management**
- **Call Details**: Time, duration, type, from/to numbers, status, sentiment, cost
- **Transcript Access**: View full conversation transcripts for each call
- **Recording Links**: Access to call recordings (when available)
- **Status Tracking**: Real-time call status monitoring

### 🎨 **User Interface**
- **Dark/Light Theme**: Consistent theming with the rest of the application
- **Responsive Design**: Works perfectly on desktop, tablet, and mobile
- **Modern UI**: Glassmorphism design with smooth animations
- **Navigation**: Integrated with existing navigation system

## Technical Implementation

### 🔧 **Backend (Flask)**

#### Routes
- `/crm` - Main CRM dashboard (requires admin login)
- `/crm/api/calls` - API endpoint to get call data
- `/crm/api/update` - API endpoint to manually update data
- `/crm/api/transcript/<call_id>` - API endpoint to get call transcript

#### Functions
- `load_crm_data()` - Load CRM data from JSON file
- `save_crm_data()` - Save CRM data to JSON file
- `fetch_retell_calls()` - Fetch call data from Retell AI API
- `fetch_call_transcript()` - Fetch transcript for specific call
- `update_crm_data()` - Update CRM data with latest calls

#### Data Storage
- **Format**: JSON file (`crm_data.json`)
- **Structure**: Array of call objects with metadata
- **Persistence**: Data persists across server restarts
- **Limits**: Keeps last 1000 calls to prevent file bloat

### 🎯 **Frontend (HTML/CSS/JavaScript)**

#### Components
- **Stats Cards**: Display key metrics
- **Data Table**: Interactive table with call data
- **Transcript Modal**: Popup for viewing call transcripts
- **Update Button**: Manual data refresh functionality

#### Features
- **Real-time Updates**: AJAX calls for data refresh
- **Theme Support**: Dark/light theme toggle
- **Responsive Design**: Mobile-friendly layout
- **Error Handling**: Graceful error handling and user feedback

## API Integration

### 🔌 **Retell AI API Endpoints**

#### List Calls
```
GET /list-calls
Parameters:
- start_timestamp: Unix timestamp (start date)
- end_timestamp: Unix timestamp (end date)
- limit: Number of calls to fetch
```

#### Get Call Details
```
GET /get-call/{call_id}
Returns: Full call data including transcript and recording URL
```

### 📋 **Data Structure**

#### Call Object
```json
{
  "call_id": "unique_call_identifier",
  "timestamp": "unix_timestamp",
  "duration": "seconds",
  "status": "ended|failed|active",
  "from_number": "+1234567890",
  "to_number": "+923035758636",
  "cost": 0.007,
  "sentiment": "Positive|Negative|Neutral|Unknown",
  "transcript": "Full conversation transcript",
  "recording_url": "https://...",
  "disconnection_reason": "user_hangup|agent_hangup|error",
  "end_to_end_latency": 1841.99951171875,
  "call_type": "phone_call|web_call",
  "successful": true|false
}
```

## Usage

### 🚀 **Accessing CRM Dashboard**

1. **Login**: Access admin panel at `/admin/login`
2. **Navigate**: Click "CRM Dashboard" button in admin panel
3. **View Data**: Browse call statistics and detailed call information
4. **Update**: Click "Update Data" to fetch latest calls from Retell AI
5. **Transcripts**: Click "Transcript" button to view conversation details

### 📱 **Mobile Usage**

The CRM dashboard is fully responsive and works seamlessly on mobile devices:
- **Touch-friendly**: Large buttons and touch targets
- **Responsive Table**: Horizontal scrolling for wide tables
- **Mobile Navigation**: Collapsible navigation menu
- **Theme Support**: Dark/light theme works on all devices

## Configuration

### ⚙️ **Environment Variables**

Ensure these are set in your `.env` file:
```
RETELL_API_KEY=your_retell_api_key
RETELL_AGENT_ID=your_agent_id
RETELL_BASE_URL=https://api.retellai.com
RETELL_NUMBER=your_retell_phone_number
```

### 🔧 **Customization**

#### Data Retention
- Modify `update_crm_data()` function to change retention period
- Adjust the limit in `fetch_retell_calls()` to fetch more/fewer calls

#### UI Styling
- Update CSS variables in `templates/crm.html` for custom theming
- Modify table columns by editing the table headers and data population

#### API Limits
- Adjust the `limit` parameter in API calls based on your Retell AI plan
- Modify the time range for data fetching (currently 30 days)

## Testing

### 🧪 **Test Script**

Run the test script to verify API integration:
```bash
python test_retell_crm.py
```

This will test:
- Retell AI API connectivity
- Call data fetching
- Transcript retrieval
- Configuration validation

### 📊 **Sample Data**

Use `sample_crm_data.json` to test the dashboard with sample data:
1. Copy the sample data to `crm_data.json`
2. Access the CRM dashboard
3. Verify all features work with sample data

## Security

### 🔒 **Access Control**
- **Admin Only**: CRM dashboard requires admin authentication
- **Session Management**: Uses Flask sessions for authentication
- **API Protection**: All API endpoints require admin login

### 🛡️ **Data Protection**
- **Local Storage**: Data stored locally in JSON format
- **No External Sharing**: Data not shared with third parties
- **Secure API**: Uses HTTPS for all Retell AI API calls

## Future Enhancements

### 🚀 **Planned Features**
- **Database Integration**: Replace JSON storage with proper database
- **Advanced Analytics**: Charts and graphs for call trends
- **Export Functionality**: Export call data to CSV/Excel
- **Search & Filter**: Advanced search and filtering capabilities
- **Call Recording Playback**: In-browser audio player for recordings
- **Customer Profiles**: Track customer interaction history
- **Automated Reports**: Scheduled email reports

### 🔧 **Technical Improvements**
- **Caching**: Implement Redis caching for better performance
- **Background Jobs**: Use Celery for background data updates
- **Real-time Updates**: WebSocket integration for live updates
- **API Rate Limiting**: Implement rate limiting for API calls

## Troubleshooting

### ❌ **Common Issues**

#### API Connection Errors
- Verify `RETELL_API_KEY` is correct
- Check `RETELL_BASE_URL` is accessible
- Ensure network connectivity

#### Data Not Updating
- Check Retell AI API limits
- Verify call data exists in Retell AI
- Check server logs for errors

#### UI Issues
- Clear browser cache
- Check JavaScript console for errors
- Verify CSS/JS files are loading

### 📞 **Support**

For technical support:
1. Check server logs for error messages
2. Run the test script to verify API connectivity
3. Verify environment variables are set correctly
4. Check Retell AI dashboard for call data

## License

This CRM integration is part of the AI Calling Agent project and follows the same licensing terms.
