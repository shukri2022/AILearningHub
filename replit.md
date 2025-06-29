# AI Academy for Kids - Replit Development Guide

## Overview

AI Academy for Kids is a comprehensive educational platform designed for Kenyan children following the Competency-Based Curriculum (CBC). The application provides AI-powered tutoring with bilingual support (English/Kiswahili) and multi-channel access including web, SMS, and USSD for maximum accessibility across different device types.

## System Architecture

### Backend Architecture
- **Framework**: Flask (Python) with SQLAlchemy ORM
- **Database**: PostgreSQL with Flask-SQLAlchemy integration
- **AI Integration**: OpenAI GPT-4o with custom prompt engineering for child-friendly, bilingual tutoring
- **SMS/USSD**: Twilio integration for feature phone accessibility
- **Authentication**: Session-based authentication with secure password hashing

### Frontend Architecture
- **UI Framework**: Bootstrap 5 with custom CSS and responsive design
- **PWA Support**: Service Worker implementation for offline functionality
- **Mobile-First**: Optimized for smartphones and feature phones
- **Bilingual Interface**: English and Kiswahili language support throughout

### Data Architecture
- **User Management**: Hierarchical user system supporting both students and parents
- **Content Management**: CBC-aligned lessons with structured quizzes and progress tracking
- **Progress Tracking**: Comprehensive competency-based progress monitoring per CBC strand

## Key Components

### 1. User Management System
- **Student Accounts**: Age-appropriate profiles with grade level and language preferences
- **Parent Accounts**: Dashboard for monitoring multiple children's progress
- **Authentication**: Secure password hashing with session management
- **Privacy Controls**: GDPR-compliant data handling with parental oversight

### 2. Content Delivery System
- **CBC-Aligned Lessons**: Structured content following Kenya's curriculum standards
- **Multi-Modal Content**: Stories, drills, and assessments with bilingual support
- **Adaptive Learning**: Content difficulty adjusts based on student performance
- **Offline Access**: PWA caching enables learning without internet connectivity

### 3. AI Tutoring System (Mwalimu AI)
- **Personalized Feedback**: Context-aware responses based on quiz performance
- **Bilingual Support**: Natural code-switching between English and Kiswahili
- **Age-Appropriate Communication**: Prompt engineering ensures child-safe interactions
- **Cultural Relevance**: Responses incorporate Kenyan cultural context and values

### 4. Multi-Channel Access
- **Web Application**: Full-featured responsive web interface
- **SMS Interface**: Basic learning via text messages for feature phones
- **USSD Integration**: Menu-driven access for basic mobile phones
- **PWA Support**: Installable app with offline capabilities

### 5. Progress Tracking System
- **CBC Strand Monitoring**: Progress tracking aligned with curriculum competencies
- **Parent Dashboard**: Comprehensive view of children's learning journey
- **Performance Analytics**: Detailed insights into strengths and improvement areas
- **Achievement System**: Gamified elements to encourage continued learning

## Data Flow

### 1. Learning Path Flow
1. **User Registration**: Students/parents create accounts with preferences
2. **Content Discovery**: Browse lessons filtered by grade level and CBC strand
3. **Lesson Consumption**: Read story-based lessons with embedded learning objectives
4. **Assessment**: Complete quizzes with immediate AI feedback
5. **Progress Recording**: Performance data stored and analyzed for adaptive learning
6. **Parent Notification**: Progress updates shared with parent accounts

### 2. AI Feedback Loop
1. **Quiz Submission**: Student answers collected and analyzed
2. **Context Building**: AI receives lesson context, performance data, and user profile
3. **Prompt Engineering**: Culturally-aware, age-appropriate prompts generated
4. **OpenAI Processing**: GPT-4o generates personalized feedback
5. **Response Delivery**: Bilingual feedback presented to student
6. **Learning Adaptation**: AI insights influence future content recommendations

### 3. Multi-Channel Synchronization
1. **Web Learning**: Full-featured learning experience with progress tracking
2. **SMS Backup**: Basic learning activities accessible via text messages
3. **USSD Menu**: Simple navigation for feature phone users
4. **Data Synchronization**: All channels update central progress database
5. **Offline Sync**: PWA syncs data when connectivity returns

## External Dependencies

### Required Services
- **OpenAI API**: GPT-4o for AI tutoring functionality
- **Twilio**: SMS and USSD communication services
- **PostgreSQL Database**: Primary data storage
- **CDN Services**: Bootstrap 5 and Font Awesome icons

### Environment Variables
```
OPENAI_API_KEY=your-openai-api-key
TWILIO_ACCOUNT_SID=your-twilio-sid
TWILIO_AUTH_TOKEN=your-twilio-token
TWILIO_PHONE_NUMBER=your-twilio-phone
DATABASE_URL=postgresql://localhost/ai_academy
SESSION_SECRET=your-secure-session-key
```

### Python Dependencies
- Flask and Flask-SQLAlchemy for web framework
- OpenAI client library for AI integration
- Twilio client for SMS/USSD functionality
- Werkzeug for security utilities
- PostgreSQL adapter (psycopg2)

## Deployment Strategy

### Development Environment
- **Platform**: Replit with Python template
- **Database**: PostgreSQL database service
- **Environment Configuration**: `.env` file for sensitive configuration
- **Hot Reload**: Flask development server with debug mode

### Production Considerations
- **Process Management**: Procfile configured for web server deployment
- **Database**: PostgreSQL with connection pooling and health checks
- **Security**: HTTPS enforcement, secure session configuration
- **Performance**: Database query optimization, static file caching
- **Monitoring**: Logging configuration for debugging and monitoring

### PWA Deployment
- **Service Worker**: Comprehensive caching strategy for offline functionality
- **Manifest**: Web app manifest for installable experience
- **Icons**: SVG-based adaptive icons for various device sizes
- **Offline Strategy**: Cache-first for static resources, network-first for dynamic content

## Changelog

```
Changelog:
- June 29, 2025: Initial setup
- June 29, 2025: Successfully integrated authentic CBC books database
  * Added 50 official KICD-approved textbooks covering all subjects
  * Implemented grade-specific book filtering and display
  * Enhanced student dashboard with curriculum resources
  * Fixed AI tutor error handling with intelligent fallbacks
  * Resolved login authentication issues and form submission problems
- June 29, 2025: Implemented comprehensive offline lesson caching and sync capabilities
  * Enhanced service worker with intelligent lesson caching strategy
  * Added automatic lesson metadata extraction and storage
  * Implemented offline quiz submission with background sync
  * Created offline status dashboard with bilingual support
  * Added cache management with size limits and expiration
  * Enabled automatic sync when returning online
  * Built offline lesson viewer with cached content display
- June 29, 2025: Connected CBC knowledge base to Mwalimu AI chatbot
  * Integrated 15 authentic CBC curriculum Q&A entries covering all subjects
  * Enhanced AI tutor with curriculum-specific context and fallback responses
  * Added intelligent search functionality across subjects and grade levels
  * Implemented fallback system using authentic CBC content when OpenAI unavailable
  * Created test interface to verify knowledge base integration
  * Enriched AI responses with grade-appropriate curriculum context
```

## User Preferences

```
Preferred communication style: Simple, everyday language.
```