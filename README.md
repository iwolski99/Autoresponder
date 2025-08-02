# Email Marketing SAAS Platform

A complete email marketing automation platform with advanced features including email campaigns, automation funnels, landing page builder, template editor, and comprehensive analytics.

## 🚀 Features

- **User Authentication**: Secure JWT-based authentication system
- **Email Campaigns**: Create, schedule, and manage email campaigns
- **Contact Management**: Advanced contact segmentation and management
- **Email Templates**: Pre-built and custom email templates
- **Automation Builder**: Visual email funnel and automation workflows
- **Landing Page Builder**: Drag-and-drop landing page creation
- **Analytics Dashboard**: Comprehensive performance tracking and reporting
- **Responsive Design**: Mobile-first responsive user interface

## 📁 Project Structure

```
email_marketing_saas_package/
├── backend/                 # Flask backend API
│   ├── src/                # Main application files
│   │   └── main.py         # Optimized main application
│   ├── app.py              # Original Flask application
│   ├── models.py           # Database models
│   ├── auth.py             # Authentication logic
│   ├── requirements.txt    # Python dependencies
│   └── config.py           # Configuration settings
├── frontend/               # React frontend application
│   ├── src/                # React source code
│   │   ├── components/     # React components
│   │   ├── hooks/          # Custom React hooks
│   │   └── lib/            # Utility libraries
│   ├── package.json        # Node.js dependencies
│   └── index.html          # Main HTML template
└── README.md              # This file
```

## 🛠️ Installation & Setup

### Backend Setup (Flask)

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run the backend server:
```bash
python src/main.py
```

The backend will be available at `http://localhost:5000`

### Frontend Setup (React)

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
# or
pnpm install
```

3. Start the development server:
```bash
npm run dev
# or
pnpm dev
```

The frontend will be available at `http://localhost:5173`

## 🔧 Configuration

### Backend Configuration

- **Database**: Uses SQLite for data persistence
- **Authentication**: JWT tokens with 30-day expiration
- **CORS**: Configured to allow all origins for development

### Frontend Configuration

- **API Base URL**: Configure in `src/lib/api.js`
- **Build Output**: `dist/` directory for production builds

## 🚀 Deployment

### Backend Deployment

The backend is designed to work with various deployment platforms:

1. **Local Development**: Run with `python src/main.py`
2. **Production**: Use WSGI server like Gunicorn
3. **Cloud Platforms**: Compatible with Heroku, AWS, Google Cloud, etc.

### Frontend Deployment

1. Build the production version:
```bash
npm run build
```

2. Deploy the `dist/` folder to your hosting provider

## 📊 Database Schema

The application uses SQLite with the following main tables:

- **users**: User accounts and authentication
- **contacts**: Email contact management
- **campaigns**: Email campaign data
- **templates**: Email template storage
- **automations**: Email automation workflows
- **landing_pages**: Landing page configurations
- **analytics**: Performance tracking data

## 🔐 Security Features

- **Password Hashing**: Secure password storage using Werkzeug
- **JWT Authentication**: Stateless authentication tokens
- **CORS Protection**: Configurable cross-origin request handling
- **Input Validation**: Server-side data validation
- **SQL Injection Prevention**: Parameterized database queries

## 🎨 UI Components

The frontend includes a comprehensive set of UI components:

- **Dashboard**: Analytics and overview
- **Campaign Manager**: Email campaign creation and management
- **Contact Manager**: Contact list and segmentation
- **Template Editor**: Visual email template builder
- **Automation Builder**: Drag-and-drop workflow creator
- **Landing Page Builder**: Visual page builder
- **Analytics**: Performance charts and reports

## 📈 Performance Features

- **Persistent Database**: SQLite for reliable data storage
- **Optimized Queries**: Efficient database operations
- **Responsive Design**: Fast loading on all devices
- **Caching**: Strategic caching for improved performance
- **Error Handling**: Comprehensive error management

## 🧪 Testing

### Backend Testing
```bash
cd backend
python -m pytest tests/
```

### Frontend Testing
```bash
cd frontend
npm test
```

## 📝 API Documentation

### Authentication Endpoints
- `POST /api/auth/register` - User registration
- `POST /api/auth/login` - User login
- `GET /api/auth/me` - Get current user

### Campaign Endpoints
- `GET /api/campaigns` - List campaigns
- `POST /api/campaigns` - Create campaign
- `PUT /api/campaigns/:id` - Update campaign
- `DELETE /api/campaigns/:id` - Delete campaign

### Contact Endpoints
- `GET /api/contacts` - List contacts
- `POST /api/contacts` - Add contact
- `PUT /api/contacts/:id` - Update contact
- `DELETE /api/contacts/:id` - Delete contact

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 🆘 Support

For support and questions:
- Check the documentation
- Review the code comments
- Test the API endpoints
- Verify database connections

## 🔄 Version History

- **v1.0.0**: Initial release with core features
- **v1.1.0**: Added persistent database and performance optimizations
- **v1.2.0**: Enhanced UI/UX and additional features

---

**Built with ❤️ using Flask, React, and modern web technologies**

