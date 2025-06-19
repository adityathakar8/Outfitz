# Get That Look - AI Fashion Finder

## Overview

Get That Look is a Flask-based web application that allows users to upload outfit photos and discover similar fashion items from Indian e-commerce platforms. The app leverages AI-powered image analysis to identify clothing items and accessories, then searches for similar products using web scraping APIs.

## System Architecture

### Backend Architecture
- **Framework**: Flask (Python 3.11)
- **Web Server**: Gunicorn for production deployment
- **API Integration**: OpenAI GPT-4o Vision API for image analysis
- **Search Integration**: SerpAPI for product discovery
- **Deployment**: Replit with autoscale deployment target

### Frontend Architecture
- **Template Engine**: Jinja2 (Flask's built-in templating)
- **Styling**: Bootstrap with dark theme
- **JavaScript**: Vanilla JS with modern ES6+ features
- **File Upload**: Drag-and-drop interface with image preview
- **UI Components**: Font Awesome icons, responsive design

## Key Components

### Core Application Files
1. **`main.py`** - Application entry point and WSGI interface
2. **`app.py`** - Main Flask application with route handlers (incomplete)
3. **`templates/index.html`** - Frontend interface with upload functionality
4. **`static/script.js`** - Client-side JavaScript for file handling and API calls
5. **`static/style.css`** - Custom styling and responsive design

### Configuration Files
- **`.replit`** - Replit environment configuration with Python 3.11, PostgreSQL, and OpenSSL
- **`pyproject.toml`** - Python dependencies and project metadata
- **`uv.lock`** - Dependency lock file for reproducible builds

## Data Flow

1. **Image Upload**: User uploads outfit photo via drag-and-drop or file picker
2. **Image Processing**: Frontend converts image to base64 and sends to Flask backend
3. **AI Analysis**: Backend sends image to OpenAI GPT-4o Vision API for fashion item identification
4. **Product Search**: Identified items are searched using SerpAPI on Indian e-commerce sites
5. **Results Display**: Frontend displays product cards with images, titles, and purchase links

## External Dependencies

### AI and Search APIs
- **OpenAI API**: GPT-4o Vision model for image analysis and fashion item identification
- **SerpAPI**: Google Shopping search for product discovery (pre-configured API key included)

### Python Libraries
- **Flask**: Web framework and template rendering
- **OpenAI**: Official OpenAI Python client
- **Requests**: HTTP client for API calls
- **Gunicorn**: WSGI HTTP server for production
- **psycopg2-binary**: PostgreSQL adapter (prepared for future database integration)

### Frontend Libraries
- **Bootstrap**: CSS framework with dark theme
- **Font Awesome**: Icon library
- **Vanilla JavaScript**: No framework dependencies for lightweight performance

## Deployment Strategy

### Development Environment
- **Platform**: Replit with Python 3.11 module
- **Development Server**: Flask development server with auto-reload
- **Environment Variables**: OpenAI API key and SerpAPI key configuration

### Production Deployment
- **Server**: Gunicorn with autoscale deployment
- **Port Binding**: 0.0.0.0:5000 for external access
- **Process Management**: Replit's workflow system for application lifecycle

### Security Considerations
- Environment variable management for API keys
- File upload validation (image types only)
- Session secret key configuration
- Input sanitization for API calls

## Changelog

```
Changelog:
- June 19, 2025. Initial setup
```

## User Preferences

```
Preferred communication style: Simple, everyday language.
```

## Technical Notes

### Current Implementation Status
- Frontend interface is complete with drag-and-drop functionality
- Backend route structure is established with complete image analysis logic
- API integration is fully implemented with OpenAI GPT-4o and SerpAPI
- File upload system with validation and preview functionality
- Product search across Myntra and Ajio e-commerce platforms

### Future Enhancements
- Database integration using prepared PostgreSQL setup
- User session management and history
- Enhanced product filtering and categorization
- Mobile-responsive optimizations
- Caching layer for repeated searches