# AI Academy for Kids 🎓

An AI-powered educational platform for Kenyan children featuring CBC-aligned lessons, bilingual AI tutoring, and multi-channel access (web, SMS, USSD). Built with Flask, OpenAI, and designed for maximum accessibility.

## 🌟 Features

### 🎯 Core Learning Features
- **CBC-Aligned Content**: Lessons following Kenya's Competency-Based Curriculum
- **AI Tutor (Mwalimu AI)**: Personalized feedback in English and Kiswahili
- **Adaptive Learning**: Content adjusts to student progress and performance
- **Multi-Modal Access**: Web app, SMS learning, and USSD menu support
- **Offline-First**: PWA with service worker for learning without internet

### 📱 Accessibility & Mobile Support
- **Feature Phone Support**: SMS and USSD interfaces for basic phones
- **Progressive Web App**: Installable, works offline, push notifications
- **Responsive Design**: Optimized for smartphones and tablets
- **Low Bandwidth**: Efficient data usage for limited connectivity

### 👨‍👩‍👧‍👦 Family Features
- **Parent Dashboard**: Monitor children's learning progress
- **Privacy by Design**: Secure data handling and parental controls
- **Progress Tracking**: Detailed CBC strand progress visualization
- **Multi-Child Support**: Parents can manage multiple children's accounts

### 🌍 Kenyan Context
- **Bilingual Support**: English and Kiswahili throughout
- **Cultural Relevance**: Stories and examples from Kenyan context
- **Mobile-First**: Designed for Kenya's mobile-dominant landscape
- **Community Focus**: Emphasizes Ubuntu and Harambee values

## 🏗️ Technology Stack

### Backend
- **Framework**: Flask (Python)
- **Database**: PostgreSQL with Flask-SQLAlchemy
- **AI Integration**: OpenAI GPT-4o with LangChain
- **SMS/USSD**: Twilio integration
- **Authentication**: Session-based with secure password hashing

### Frontend
- **UI Framework**: Bootstrap 5 with custom CSS
- **Icons**: Font Awesome
- **PWA**: Service Worker, Web App Manifest
- **Offline Support**: Cache API, Local Storage
- **Responsive**: Mobile-first design

### Infrastructure
- **Deployment**: Replit-ready with Procfile
- **Environment**: Python 3.9+
- **Caching**: In-memory and localStorage
- **Monitoring**: Built-in logging and error handling

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- PostgreSQL
- OpenAI API key
- Twilio account (for SMS/USSD)

### 1. Clone and Setup
```bash
git clone <repository-url>
cd ai-academy-for-kids
