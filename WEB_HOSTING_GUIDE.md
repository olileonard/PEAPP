# Web Hosting Deployment Guide

## Hosting Options for BTEC Sport Revision Web App

This guide covers multiple hosting options, from free platforms to professional cloud services.

---

## Option 1: Render (Recommended - Easy & Free)

**Best for**: Quick deployment, free hosting, automatic HTTPS

### Setup Steps:

1. **Prepare Your Files**
   ```bash
   # Make sure you have these files:
   # - web_app.py
   # - requirements_web.txt
   # - templates/index.html
   # - static/css/style.css
   # - static/js/app.js
   ```

2. **Create a GitHub Repository**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin https://github.com/yourusername/btec-revision.git
   git push -u origin main
   ```

3. **Deploy on Render**
   - Go to https://render.com
   - Sign up (free)
   - Click "New +" → "Web Service"
   - Connect your GitHub repository
   - Configure:
     - **Name**: btec-sport-revision
     - **Runtime**: Python 3
     - **Build Command**: `pip install -r requirements_web.txt`
     - **Start Command**: `gunicorn web_app:app`
     - **Environment Variables**:
       - `ANTHROPIC_API_KEY`: your_api_key_here
       - `FLASK_SECRET_KEY`: generate_random_string_here

4. **Deploy**
   - Click "Create Web Service"
   - Wait 5-10 minutes for deployment
   - Your app will be live at: `https://your-app-name.onrender.com`

**Free Tier Limitations:**
- Apps sleep after 15 minutes of inactivity
- 750 hours/month free
- Shared resources

---

## Option 2: Railway (Easy & Modern)

**Best for**: Modern deployment, easy scaling, generous free tier

### Setup Steps:

1. **Install Railway CLI**
   ```bash
   npm install -g railway
   # Or use: curl -fsSL https://railway.app/install.sh | sh
   ```

2. **Login and Initialize**
   ```bash
   railway login
   railway init
   ```

3. **Configure**
   Create `railway.json`:
   ```json
   {
     "build": {
       "builder": "NIXPACKS"
     },
     "deploy": {
       "startCommand": "gunicorn web_app:app",
       "restartPolicyType": "ON_FAILURE",
       "restartPolicyMaxRetries": 10
     }
   }
   ```

4. **Set Environment Variables**
   ```bash
   railway variables set ANTHROPIC_API_KEY=your_api_key_here
   railway variables set FLASK_SECRET_KEY=your_secret_key
   ```

5. **Deploy**
   ```bash
   railway up
   ```

**Access your app**: Railway provides a custom domain

---

## Option 3: Heroku (Traditional & Reliable)

**Best for**: Enterprise-grade hosting, extensive add-ons

### Setup Steps:

1. **Install Heroku CLI**
   ```bash
   # macOS
   brew tap heroku/brew && brew install heroku
   
   # Windows
   # Download from: https://devcenter.heroku.com/articles/heroku-cli
   
   # Linux
   curl https://cli-assets.heroku.com/install.sh | sh
   ```

2. **Create Procfile**
   ```bash
   echo "web: gunicorn web_app:app" > Procfile
   ```

3. **Create runtime.txt**
   ```bash
   echo "python-3.11.0" > runtime.txt
   ```

4. **Deploy**
   ```bash
   heroku login
   heroku create btec-sport-revision
   
   # Set environment variables
   heroku config:set ANTHROPIC_API_KEY=your_api_key_here
   heroku config:set FLASK_SECRET_KEY=your_secret_key
   
   # Deploy
   git push heroku main
   ```

5. **Open App**
   ```bash
   heroku open
   ```

**Free Tier**: 550-1000 dyno hours/month

---

## Option 4: PythonAnywhere (Beginner-Friendly)

**Best for**: Python-specific hosting, educational use

### Setup Steps:

1. **Sign Up**
   - Go to https://www.pythonanywhere.com
   - Create free account

2. **Upload Files**
   - Use "Files" tab to upload all your files
   - Or clone from GitHub

3. **Create Virtual Environment**
   ```bash
   mkvirtualenv --python=/usr/bin/python3.10 btec-env
   pip install -r requirements_web.txt
   ```

4. **Configure Web App**
   - Go to "Web" tab
   - Click "Add a new web app"
   - Choose "Manual configuration" → Python 3.10
   - Set source code directory
   - Edit WSGI file:
   
   ```python
   import sys
   path = '/home/yourusername/btec-revision'
   if path not in sys.path:
       sys.path.append(path)
   
   from web_app import app as application
   ```

5. **Set Environment Variables**
   - In web app settings, add variables in virtualenv section

6. **Reload**
   - Click green "Reload" button
   - Your app is live at: `yourusername.pythonanywhere.com`

---

## Option 5: Vercel (Serverless)

**Best for**: Serverless deployment, global CDN

### Setup Steps:

1. **Install Vercel CLI**
   ```bash
   npm install -g vercel
   ```

2. **Create vercel.json**
   ```json
   {
     "version": 2,
     "builds": [
       {
         "src": "web_app.py",
         "use": "@vercel/python"
       }
     ],
     "routes": [
       {
         "src": "/(.*)",
         "dest": "web_app.py"
       }
     ]
   }
   ```

3. **Deploy**
   ```bash
   vercel login
   vercel
   ```

4. **Set Environment Variables**
   - Go to Vercel dashboard
   - Project Settings → Environment Variables
   - Add your API keys

---

## Option 6: AWS (Production-Grade)

**Best for**: Full control, scalability, professional deployment

### Setup with AWS Elastic Beanstalk:

1. **Install EB CLI**
   ```bash
   pip install awsebcli
   ```

2. **Initialize**
   ```bash
   eb init -p python-3.11 btec-sport-revision
   eb create btec-sport-env
   ```

3. **Configure**
   Create `.ebextensions/python.config`:
   ```yaml
   option_settings:
     aws:elasticbeanstalk:application:environment:
       ANTHROPIC_API_KEY: "your_key_here"
       FLASK_SECRET_KEY: "your_secret"
     aws:elasticbeanstalk:container:python:
       WSGIPath: web_app:app
   ```

4. **Deploy**
   ```bash
   eb deploy
   eb open
   ```

**Cost**: ~$5-20/month depending on usage

---

## Option 7: DigitalOcean App Platform

**Best for**: Developer-friendly, predictable pricing

### Setup Steps:

1. **Create Account**
   - Go to https://cloud.digitalocean.com
   - Sign up (get $200 credit with referral)

2. **Create App**
   - Click "Create" → "Apps"
   - Connect GitHub repository
   - Configure:
     - **Runtime**: Python
     - **Build Command**: `pip install -r requirements_web.txt`
     - **Run Command**: `gunicorn --bind :8080 web_app:app`

3. **Set Environment Variables**
   - Add in App settings

4. **Deploy**
   - Click "Launch App"

**Cost**: $5/month for basic plan

---

## Option 8: Google Cloud Run (Serverless)

**Best for**: Pay-per-use, automatic scaling

### Setup Steps:

1. **Install gcloud CLI**
   ```bash
   # Download from: https://cloud.google.com/sdk/docs/install
   ```

2. **Create Dockerfile**
   ```dockerfile
   FROM python:3.11-slim
   WORKDIR /app
   COPY requirements_web.txt .
   RUN pip install -r requirements_web.txt
   COPY . .
   CMD ["gunicorn", "--bind", ":8080", "web_app:app"]
   ```

3. **Build and Deploy**
   ```bash
   gcloud auth login
   gcloud config set project your-project-id
   
   gcloud builds submit --tag gcr.io/your-project-id/btec-revision
   
   gcloud run deploy btec-revision \
     --image gcr.io/your-project-id/btec-revision \
     --platform managed \
     --region us-central1 \
     --allow-unauthenticated \
     --set-env-vars ANTHROPIC_API_KEY=your_key
   ```

**Free Tier**: 2 million requests/month

---

## Configuration for All Platforms

### Environment Variables Required:

```bash
ANTHROPIC_API_KEY=sk-ant-xxxxx  # Your Anthropic API key
FLASK_SECRET_KEY=random_secret  # Generate with: python -c "import secrets; print(secrets.token_hex(32))"
```

### Generate Secret Key:

```python
import secrets
print(secrets.token_hex(32))
```

---

## Custom Domain Setup

### General Steps:

1. **Buy Domain** (Namecheap, Google Domains, etc.)

2. **Configure DNS**
   - Add A record or CNAME to your host
   - Example for Render:
     ```
     Type: CNAME
     Name: www (or @)
     Value: your-app.onrender.com
     ```

3. **Enable SSL** (Usually automatic on most platforms)

---

## Database Considerations

The app uses SQLite by default. For production with multiple users:

### Upgrade to PostgreSQL:

1. **Install psycopg2**
   ```bash
   pip install psycopg2-binary
   ```

2. **Update web_app.py**
   ```python
   import os
   DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///btec_revision_web.db')
   ```

3. **Add Database on Host**
   - Most platforms offer PostgreSQL add-ons
   - Set `DATABASE_URL` environment variable

---

## Performance Optimization

### 1. Enable Caching

```python
from flask_caching import Cache

cache = Cache(app, config={'CACHE_TYPE': 'simple'})

@app.route('/api/topics')
@cache.cached(timeout=300)
def get_topics():
    # ... existing code
```

### 2. Use CDN for Static Files

Upload static files to:
- Cloudflare CDN
- AWS CloudFront
- DigitalOcean Spaces

### 3. Enable Compression

```python
from flask_compress import Compress
Compress(app)
```

---

## Monitoring & Maintenance

### Set Up Monitoring:

1. **Application Monitoring**
   - Sentry (error tracking)
   - New Relic (performance)
   - LogRocket (user sessions)

2. **Uptime Monitoring**
   - UptimeRobot (free)
   - Pingdom
   - StatusCake

3. **Analytics**
   - Google Analytics
   - Plausible (privacy-focused)

### Automatic Backups:

```bash
# Cron job for database backup
0 2 * * * pg_dump your_database > backup.sql
```

---

## Cost Comparison

| Platform | Free Tier | Paid Plan | Best For |
|----------|-----------|-----------|----------|
| Render | 750 hrs/mo | $7/mo | Hobby/School |
| Railway | $5 credit/mo | Pay-as-go | Modern apps |
| Heroku | 1000 hrs/mo | $7/mo | Traditional |
| PythonAnywhere | Limited | $5/mo | Education |
| Vercel | Unlimited | $20/mo | Serverless |
| DigitalOcean | - | $5/mo | Predictable |
| AWS | 12mo free | Variable | Enterprise |
| GCP | $300 credit | Pay-as-go | Scalable |

---

## Quick Start Recommendation

**For Students/Teachers (Free):**
1. Use Render or Railway
2. Deploy from GitHub
3. Use free PostgreSQL addon if needed

**For Schools/Institutions:**
1. Use DigitalOcean or AWS
2. Set up custom domain
3. Configure backups
4. Add monitoring

---

## Troubleshooting

### App Won't Start

**Check logs:**
```bash
# Render
render logs

# Heroku
heroku logs --tail

# Railway
railway logs
```

**Common Issues:**
- Missing environment variables
- Wrong Python version
- Dependencies not installed

### Database Issues

**Reset database:**
```bash
# Delete old database
rm btec_revision_web.db

# Restart app (will recreate)
```

### Performance Issues

- Enable caching
- Upgrade to paid tier
- Use CDN for static files
- Optimize database queries

---

## Security Checklist

- [ ] HTTPS enabled (SSL certificate)
- [ ] Environment variables not in code
- [ ] CORS properly configured
- [ ] Rate limiting implemented
- [ ] Database encrypted
- [ ] Regular backups scheduled
- [ ] Dependencies updated
- [ ] Security headers configured

---

## Next Steps

1. Choose your hosting platform
2. Set up GitHub repository
3. Configure environment variables
4. Deploy application
5. Test thoroughly
6. Set up monitoring
7. Configure custom domain (optional)
8. Share with students!

---

## Support Resources

- **Render Docs**: https://render.com/docs
- **Railway Docs**: https://docs.railway.app
- **Heroku Docs**: https://devcenter.heroku.com
- **Flask Deployment**: https://flask.palletsprojects.com/en/2.3.x/deploying/

---

## Example: Complete Render Deployment

```bash
# 1. Create GitHub repo
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/yourusername/btec-revision.git
git push -u origin main

# 2. Go to render.com and sign up

# 3. Click "New +" → "Web Service"

# 4. Connect GitHub repo

# 5. Configure:
#    Name: btec-sport-revision
#    Build: pip install -r requirements_web.txt
#    Start: gunicorn web_app:app
#    
#    Environment:
#    ANTHROPIC_API_KEY=your_key
#    FLASK_SECRET_KEY=your_secret

# 6. Click "Create Web Service"

# 7. Wait for deployment

# 8. Visit your app at the provided URL!
```

Your app is now live and accessible worldwide! 🚀
