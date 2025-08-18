# HeartCheck - Sistema de Detecção de Doenças Cardíacas

## Overview

HeartCheck is a web-based heart disease risk assessment system that uses machine learning to evaluate cardiovascular health. The application allows users to register, complete health questionnaires, and receive AI-powered risk assessments based on their medical data. It provides a complete health tracking solution with historical data visualization and personalized recommendations.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Web Framework Architecture
- **Flask-based MVC Pattern**: Uses Flask as the primary web framework with clear separation between models, views (templates), and controllers (routes)
- **Modular Design**: Application components are split across multiple files (app.py, routes.py, models.py, forms.py) for maintainability
- **Blueprint Pattern**: While not fully implemented, the structure suggests preparation for Flask blueprints for scalable route organization

### Database Architecture
- **SQLAlchemy ORM**: Uses Flask-SQLAlchemy with a declarative base class for database operations
- **User-Centric Data Model**: Central User model with relationships to health assessment results
- **Health Data Storage**: Comprehensive user profile including personal information, health metrics, and lifestyle factors
- **Assessment Results Tracking**: Separate Result model (referenced but not fully visible) for storing ML predictions and historical data

### Authentication & Security
- **Flask-Login Integration**: Handles user session management with remember-me functionality
- **Password Security**: Uses Flask-Bcrypt for secure password hashing and verification
- **Session Management**: Environment-based secret key configuration with fallback for development

### Machine Learning Integration
- **Scikit-learn Framework**: Random Forest classifier for heart disease prediction
- **Synthetic Data Training**: Creates artificial training data when real datasets aren't available
- **Model Persistence**: Uses joblib for saving/loading trained models
- **Feature Engineering**: Processes user health data into ML-compatible features

### Frontend Architecture
- **Bootstrap 5 Framework**: Responsive UI with modern design components
- **Template Inheritance**: Jinja2 templates with base template for consistent layout
- **Progressive Enhancement**: JavaScript enhancements for form validation and user interactions
- **Responsive Design**: Mobile-first approach with gradient-based visual design

### Form Handling & Validation
- **WTForms Integration**: Server-side form validation with custom validators
- **Multi-step Registration**: Comprehensive user onboarding with personal and health information
- **Real-time Validation**: Client-side validation enhancement for better user experience

### Configuration Management
- **Environment Variables**: Database URLs and secret keys managed through environment variables
- **Development Fallbacks**: SQLite database and default keys for local development
- **Connection Pooling**: Database connection optimization with pool recycling and pre-ping

## External Dependencies

### Core Framework Dependencies
- **Flask Ecosystem**: Flask, Flask-SQLAlchemy, Flask-Login, Flask-Bcrypt, Flask-WTF
- **WTForms**: Form handling and validation with email, password, and custom validators

### Machine Learning Stack
- **Scikit-learn**: Random Forest classifier, StandardScaler, train_test_split
- **Pandas & NumPy**: Data manipulation and numerical operations
- **Joblib**: Model serialization and persistence

### Frontend Dependencies
- **Bootstrap 5**: CSS framework via CDN for responsive UI components
- **Font Awesome 6**: Icon library via CDN for visual enhancements
- **JavaScript**: Native ES6+ for form validation and interactive features

### Database Options
- **SQLite**: Default development database (file-based)
- **PostgreSQL**: Production database support via DATABASE_URL environment variable
- **Connection Pooling**: SQLAlchemy engine options for production optimization

### Deployment Infrastructure
- **WSGI Compatibility**: Flask application ready for production WSGI deployment
- **Proxy Support**: ProxyFix middleware for reverse proxy deployments
- **Environment Configuration**: Flexible configuration for different deployment environments