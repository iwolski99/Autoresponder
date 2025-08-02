# Deployment Guide

This guide provides step-by-step instructions for deploying the Email Marketing SAAS platform.

## 🌐 Live Demo

The platform is currently deployed and accessible at:
- **Frontend**: https://gxfqnjkj.manus.space
- **Backend API**: https://zmhqivcvld1e.manus.space

## 🚀 Quick Start

### Local Development

1. **Backend Setup**:
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python src/main.py
```

2. **Frontend Setup**:
```bash
cd frontend
npm install
npm run dev
```

### Production Deployment

#### Backend Deployment Options

**Option 1: Using Flask Development Server**
```bash
cd backend
python src/main.py
```

**Option 2: Using Gunicorn (Recommended for Production)**
```bash
cd backend
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 src.main:app
```

**Option 3: Using Docker**
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY backend/requirements.txt .
RUN pip install -r requirements.txt
COPY backend/ .
EXPOSE 5000
CMD ["python", "src/main.py"]
```

#### Frontend Deployment Options

**Option 1: Static File Hosting**
```bash
cd frontend
npm run build
# Upload dist/ folder to your hosting provider
```

**Option 2: Using Nginx**
```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    location / {
        root /path/to/frontend/dist;
        try_files $uri $uri/ /index.html;
    }
    
    location /api {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the backend directory:

```env
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///email_marketing.db
FLASK_ENV=production
CORS_ORIGINS=https://your-frontend-domain.com
```

### Frontend Configuration

Update `frontend/src/lib/api.js`:

```javascript
const API_BASE_URL = 'https://your-backend-domain.com/api';
```

## 🗄️ Database Setup

The application uses SQLite by default, which requires no additional setup. For production, consider upgrading to PostgreSQL:

### PostgreSQL Setup

1. Install PostgreSQL dependencies:
```bash
pip install psycopg2-binary
```

2. Update the database configuration in `backend/src/main.py`:
```python
import os
from sqlalchemy import create_engine

DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///email_marketing.db')
```

3. Set the DATABASE_URL environment variable:
```bash
export DATABASE_URL=postgresql://user:password@localhost/email_marketing
```

## 🔒 Security Considerations

### Production Security Checklist

- [ ] Change the default SECRET_KEY
- [ ] Enable HTTPS/SSL certificates
- [ ] Configure proper CORS origins
- [ ] Set up database backups
- [ ] Enable rate limiting
- [ ] Configure firewall rules
- [ ] Set up monitoring and logging

### SSL/HTTPS Setup

For production deployments, always use HTTPS:

```bash
# Using Let's Encrypt with Certbot
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

## 📊 Monitoring

### Health Check Endpoints

- Backend: `GET /api/health`
- Database: Check SQLite file existence or PostgreSQL connection

### Logging

The application includes basic logging. For production, consider:

```python
import logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s %(levelname)s %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)
```

## 🔄 Updates and Maintenance

### Backup Strategy

1. **Database Backup**:
```bash
# SQLite
cp backend/email_marketing.db backup_$(date +%Y%m%d).db

# PostgreSQL
pg_dump email_marketing > backup_$(date +%Y%m%d).sql
```

2. **Code Backup**:
```bash
git push origin main
```

### Update Process

1. **Backend Updates**:
```bash
cd backend
git pull origin main
pip install -r requirements.txt
# Restart the application
```

2. **Frontend Updates**:
```bash
cd frontend
git pull origin main
npm install
npm run build
# Deploy the new dist/ folder
```

## 🐛 Troubleshooting

### Common Issues

**Issue**: Database connection errors
**Solution**: Check database file permissions and path

**Issue**: CORS errors
**Solution**: Verify CORS configuration in backend

**Issue**: Frontend build failures
**Solution**: Clear node_modules and reinstall dependencies

**Issue**: API connection timeouts
**Solution**: Check backend server status and network connectivity

### Debug Mode

Enable debug mode for development:

```python
# In backend/src/main.py
app.run(host="0.0.0.0", port=5000, debug=True)
```

## 📈 Performance Optimization

### Backend Optimization

1. **Database Indexing**:
```sql
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_campaigns_user_id ON campaigns(user_id);
```

2. **Caching**:
```python
from flask_caching import Cache
cache = Cache(app, config={'CACHE_TYPE': 'simple'})
```

### Frontend Optimization

1. **Code Splitting**:
```javascript
const LazyComponent = lazy(() => import('./Component'));
```

2. **Bundle Analysis**:
```bash
npm run build -- --analyze
```

## 🌍 Scaling

### Horizontal Scaling

1. **Load Balancing**:
```nginx
upstream backend {
    server 127.0.0.1:5000;
    server 127.0.0.1:5001;
    server 127.0.0.1:5002;
}
```

2. **Database Scaling**:
- Read replicas for PostgreSQL
- Connection pooling
- Database sharding for large datasets

### Vertical Scaling

- Increase server resources (CPU, RAM)
- Optimize database queries
- Enable application-level caching

---

For additional support, refer to the main README.md file or check the application logs.

