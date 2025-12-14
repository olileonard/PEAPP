# Local Testing Guide

## Running the Web App Locally

### Quick Start (5 Minutes)

1. **Install Dependencies**
   ```bash
   pip install -r requirements_web.txt
   ```

2. **Set Environment Variables**
   
   **Option A: Create .env file**
   ```bash
   # Create .env file in the same directory as web_app.py
   echo "ANTHROPIC_API_KEY=your_api_key_here" > .env
   echo "FLASK_SECRET_KEY=$(python -c 'import secrets; print(secrets.token_hex(32))')" >> .env
   ```
   
   **Option B: Export in terminal**
   ```bash
   # On Mac/Linux
   export ANTHROPIC_API_KEY=your_api_key_here
   export FLASK_SECRET_KEY=your_secret_key
   
   # On Windows
   set ANTHROPIC_API_KEY=your_api_key_here
   set FLASK_SECRET_KEY=your_secret_key
   ```

3. **Run the App**
   ```bash
   python web_app.py
   ```

4. **Open in Browser**
   - Navigate to: http://localhost:5000
   - Or: http://127.0.0.1:5000

### File Structure

Make sure you have this structure:

```
btec-revision-web/
├── web_app.py
├── requirements_web.txt
├── .env (create this)
├── templates/
│   └── index.html
└── static/
    ├── css/
    │   └── style.css
    └── js/
        └── app.js
```

### Testing Features

1. **Dashboard**
   - View stats (initially will be zero)
   - Click action buttons

2. **Browse Topics**
   - See all BTEC Unit 1 topics
   - Organized by category

3. **Quick Practice**
   - Random selection of topics
   - 5-15 questions

4. **Take a Quiz**
   - Select a topic
   - Answer questions
   - Get instant feedback

5. **View Progress**
   - Track mastery levels
   - Monitor accuracy
   - Build your streak

### Troubleshooting

**Port Already in Use?**
```bash
# Change port in web_app.py (last line):
app.run(debug=True, host='0.0.0.0', port=5001)  # Use 5001 instead of 5000
```

**API Key Issues?**
```bash
# Verify your key is set:
python -c "import os; print(os.getenv('ANTHROPIC_API_KEY'))"

# Should print your key, not None
```

**Database Errors?**
```bash
# Delete and recreate database:
rm btec_revision_web.db
python web_app.py  # Will recreate automatically
```

**No Questions Appearing?**
- Check internet connection
- Verify API key is valid
- Check API credits at console.anthropic.com
- App will use fallback questions if API unavailable

### Development Mode

The app runs in debug mode by default for local testing:
- Auto-reloads on code changes
- Shows detailed error messages
- Interactive debugger

**Disable for production:**
```python
# In web_app.py, change last line:
app.run(debug=False, host='0.0.0.0', port=5000)
```

### Testing with Multiple Users

Open multiple browser windows/tabs:
- Each tab = separate user session
- Progress tracked independently
- Test concurrent usage

Or use incognito/private windows for fresh sessions.

### Database Management

**View Database Contents:**
```bash
sqlite3 btec_revision_web.db

# Inside sqlite3:
.tables  # List all tables
SELECT * FROM users;  # View users
SELECT * FROM topics;  # View topics
SELECT * FROM responses;  # View all responses
.quit  # Exit
```

**Reset All Progress:**
```bash
# Delete database and restart app
rm btec_revision_web.db
python web_app.py
```

**Backup Database:**
```bash
cp btec_revision_web.db btec_revision_backup.db
```

### Performance Testing

**Test Load:**
```bash
# Install locust for load testing
pip install locust

# Create locustfile.py:
from locust import HttpUser, task, between

class RevisionUser(HttpUser):
    wait_time = between(1, 3)
    
    @task
    def load_dashboard(self):
        self.client.get("/")
    
    @task
    def load_stats(self):
        self.client.get("/api/stats")
    
    @task
    def load_topics(self):
        self.client.get("/api/topics")

# Run load test:
locust -f locustfile.py
# Then open: http://localhost:8089
```

### Accessing from Other Devices

**On Your Local Network:**

1. Find your IP address:
   ```bash
   # Mac/Linux
   ifconfig | grep "inet "
   
   # Windows
   ipconfig
   ```

2. Access from other devices:
   ```
   http://your_ip_address:5000
   # Example: http://192.168.1.100:5000
   ```

3. Make sure firewall allows port 5000

### Chrome DevTools Tips

**Open DevTools:** F12 or Cmd+Option+I (Mac) / Ctrl+Shift+I (Windows)

**Useful tabs:**
- **Console**: View JavaScript errors and logs
- **Network**: Monitor API calls
- **Application**: View session storage
- **Performance**: Profile loading times

### Common Development Tasks

**Add New Topic:**
```python
# In web_app.py, add to initialize_default_topics():
("Your New Topic", "Your Category", "Description")
```

**Modify Question Count:**
```python
# In web_app.py, change default count:
count = request.args.get('count', 10, type=int)  # Changed from 5 to 10
```

**Change Weak Topic Threshold:**
```python
# In get_weak_topics function:
threshold = request.args.get('threshold', 70, type=int)  # Changed from 60 to 70
```

### Browser Compatibility

Tested on:
- ✅ Chrome 90+
- ✅ Firefox 88+
- ✅ Safari 14+
- ✅ Edge 90+
- ✅ Mobile Safari (iOS 14+)
- ✅ Chrome Mobile (Android)

### Mobile Testing

**Chrome DevTools Device Mode:**
1. Open DevTools (F12)
2. Click device icon (Ctrl+Shift+M)
3. Select device to emulate

**Test on Real Device:**
1. Ensure device on same WiFi
2. Use your local IP: http://192.168.x.x:5000
3. Test all features

### Debug Mode Features

When running locally with debug=True:

- **Auto-reload**: Code changes apply automatically
- **Detailed errors**: See full stack traces
- **Interactive debugger**: Click to inspect code
- **Template debugging**: See which templates render

### Environment Variables Explained

**ANTHROPIC_API_KEY**
- Required for AI question generation
- Get from: https://console.anthropic.com/
- Format: `sk-ant-xxxxxxxxxxxxx`

**FLASK_SECRET_KEY**
- Required for session management
- Generate: `python -c "import secrets; print(secrets.token_hex(32))"`
- Keep secret, don't commit to git

**Optional Variables:**
```bash
FLASK_ENV=development  # Enables debug mode
DATABASE_PATH=custom_path.db  # Custom database location
```

### Git Setup (Recommended)

```bash
# Initialize git
git init

# Create .gitignore
echo "*.db" >> .gitignore
echo ".env" >> .gitignore
echo "__pycache__/" >> .gitignore
echo "*.pyc" >> .gitignore

# First commit
git add .
git commit -m "Initial commit"
```

### Next Steps

Once local testing is complete:
1. Review WEB_HOSTING_GUIDE.md
2. Choose hosting platform
3. Deploy to production
4. Share with students

### Support

If you encounter issues:
1. Check console for errors
2. Verify all files present
3. Confirm environment variables set
4. Review error messages carefully
5. Check API key validity

Happy testing! 🚀
