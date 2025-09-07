# Overview

This is a Flask-based vintage sports card marketplace application focused on cards from the golden era (1957-1970). The system allows users to browse, search, and purchase vintage baseball and basketball cards, with support for both graded and ungraded cards. It includes an admin interface for inventory management and a shopping cart system for customers.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Frontend Architecture
- **Template Engine**: Jinja2 templates with Bootstrap 5 for responsive UI
- **Static Assets**: CSS and JavaScript files served from static directory
- **User Interface**: Card-focused design with vintage sports theme, featuring hero sections, card galleries, and filtering capabilities
- **Forms**: WTForms integration for form handling and validation
- **Image Handling**: File upload support with validation for card images

## Backend Architecture
- **Framework**: Flask web framework with modular route organization
- **Database ORM**: SQLAlchemy with declarative base model approach
- **Session Management**: Flask sessions with configurable secret keys
- **File Uploads**: Werkzeug secure filename handling with configurable upload folders
- **Middleware**: ProxyFix middleware for deployment behind reverse proxies

## Data Storage
- **Primary Database**: SQLite for development (configurable to other databases via DATABASE_URL)
- **Connection Management**: SQLAlchemy with connection pooling and ping checks
- **Schema Design**: Enum-based categorization for sports, grading companies, and card conditions
- **File Storage**: Local filesystem storage for uploaded card images

## Core Data Models
- **Card Model**: Central entity storing player information, card details, grading data, and pricing
- **Enums**: SportType (baseball/basketball), GradingCompany (PSA/BGS/SGC/Ungraded), CardCondition (Mint to Poor)
- **Cart System**: Session-based shopping cart with order processing capabilities
- **Admin Features**: Card inventory management with CRUD operations

## Authentication & Authorization
- **Admin Access**: Basic admin interface for card management (authentication mechanism to be implemented)
- **Session Management**: Flask sessions for cart persistence and user state

# External Dependencies

## Core Framework Dependencies
- **Flask**: Web framework and core application structure
- **SQLAlchemy & Flask-SQLAlchemy**: Database ORM and Flask integration
- **WTForms & Flask-WTF**: Form handling and validation
- **Werkzeug**: WSGI utilities and security features

## Frontend Dependencies
- **Bootstrap 5**: CSS framework via CDN
- **Font Awesome 6**: Icon library via CDN
- **Custom CSS**: Vintage-themed styling with CSS variables

## File & Image Processing
- **Werkzeug File Handling**: Secure file uploads and filename processing
- **PIL/Pillow**: Image processing capabilities (implied by file upload features)

## Development Dependencies
- **Environment Variables**: Configuration through DATABASE_URL and SESSION_SECRET
- **Logging**: Python logging module for debugging and monitoring

## Potential Future Integrations
- **Payment Processing**: Stripe or PayPal integration for checkout functionality
- **Email Services**: SMTP or third-party email services for order confirmations
- **Cloud Storage**: AWS S3 or similar for image storage in production
- **Search Enhancement**: Elasticsearch for advanced card search capabilities