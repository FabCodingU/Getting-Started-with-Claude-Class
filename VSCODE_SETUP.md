# VS Code Setup for Flask Territory Manager

## Quick Setup Guide

### 1. Open in VS Code

```bash
# If in terminal
code /home/user/Getting-Started-with-Claude-Class

# Or open VS Code and:
# File > Open Folder > Select Getting-Started-with-Claude-Class
```

### 2. Install Recommended Extensions

VS Code will prompt you to install recommended extensions. Click **Install All**.

**Required Extensions:**
- Python (ms-python.python)
- Pylance (ms-python.vscode-pylance)
- Jinja (wholroyd.jinja)

### 3. Set Up Python Environment

**Open VS Code Terminal:** `Ctrl + ` ` (backtick) or `View > Terminal`

```bash
# Create virtual environment
python3 -m venv venv

# Activate it (VS Code should do this automatically, but if not:)
# On Linux/Mac:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# You should see (venv) in your terminal prompt
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Set Up Environment Variables

```bash
# Copy example file
cp .env.example .env

# Generate secret key and add to .env
python3 -c "import secrets; print('SECRET_KEY=' + secrets.token_hex(32))" >> .env

# Open .env file in VS Code and verify it looks good
code .env
```

Your `.env` should have at minimum:
```
SECRET_KEY=<long-random-string>
FLASK_ENV=development
```

### 6. Initialize Database

```bash
# Initialize Flask-Migrate
flask db init

# Create migration
flask db migrate -m "Initial migration"

# Apply migration
flask db upgrade
```

### 7. Create Admin User

```bash
flask create-admin

# Enter when prompted:
# - Email: admin@example.com
# - Password: admin123
# - Username: admin
```

### 8. Run the Application

**Option A: Using VS Code Debugger (Recommended)**

1. Press `F5` or click Run > Start Debugging
2. Select "Flask: Run App"
3. Application starts with debugging enabled
4. Visit http://localhost:5000

**Option B: Terminal**

```bash
flask run
# or
python app.py
```

### 9. Start Coding!

Open files in VS Code:
- `app/routes/territories.py` - Territory management
- `app/models.py` - Database models
- `app/templates/` - HTML templates

## VS Code Features Configured

### IntelliSense & Auto-completion
- Python path configured to virtual environment
- Auto-imports
- Code suggestions

### Debugging
- Press `F5` to start Flask with debugger
- Set breakpoints by clicking left of line numbers
- Inspect variables during execution

### Jinja Templates
- Syntax highlighting in `.html` files
- Emmet abbreviations work in templates

### Terminal
- Virtual environment auto-activates
- Multiple terminals with `Ctrl+Shift+` `

## Useful VS Code Shortcuts

| Action | Shortcut |
|--------|----------|
| Open Terminal | `` Ctrl + ` `` |
| Command Palette | `Ctrl+Shift+P` |
| Quick Open File | `Ctrl+P` |
| Start Debugging | `F5` |
| Toggle Sidebar | `Ctrl+B` |
| Search Files | `Ctrl+Shift+F` |
| Go to Definition | `F12` |
| Peek Definition | `Alt+F12` |

## Troubleshooting

### "Python interpreter not found"
1. `Ctrl+Shift+P` > "Python: Select Interpreter"
2. Choose `./venv/bin/python`

### "Module not found"
```bash
# Make sure virtual environment is activated
source venv/bin/activate
pip install -r requirements.txt
```

### Port already in use
```bash
# Find and kill process on port 5000
lsof -ti:5000 | xargs kill -9
# Or use different port
flask run --port 5001
```

### Database errors
```bash
# Reset database
rm instance/app.db
flask db upgrade
flask create-admin
```

## File Structure in VS Code

```
Getting-Started-with-Claude-Class/
├── 📁 .vscode/              VS Code configuration
│   ├── settings.json        Editor settings
│   ├── launch.json          Debug configurations
│   └── extensions.json      Recommended extensions
├── 📁 app/                  Flask application
│   ├── 📄 __init__.py      App factory
│   ├── 📄 models.py        Database models
│   ├── 📄 forms.py         WTForms
│   ├── 📁 routes/          Route blueprints
│   ├── 📁 templates/       Jinja2 templates
│   └── 📁 static/          CSS, JS, images
├── 📁 deployment/           Deployment files
├── 📄 app.py               Entry point
├── 📄 config.py            Configuration
├── 📄 requirements.txt     Dependencies
├── 📄 .env                 Environment variables (create this)
└── 📄 README.md            Documentation
```

## Development Workflow

1. **Make changes** in VS Code
2. **Save** (`Ctrl+S`) - Flask auto-reloads
3. **Refresh browser** to see changes
4. **Debug** if needed (`F5` to start debugger)
5. **Test** in browser
6. **Commit** changes (`Source Control` tab or `Ctrl+Shift+G`)

## Tips

- Use `Ctrl+P` to quickly open files by name
- Use `Ctrl+Shift+F` to search across all files
- Hover over functions/variables to see documentation
- Right-click > "Go to Definition" to navigate code
- Use integrated terminal instead of external terminal
- Install "SQLite Viewer" extension to view database

## Next Steps

1. Open VS Code in this directory
2. Follow setup steps above
3. Press `F5` to run with debugger
4. Visit http://localhost:5000
5. Login with admin@example.com
6. Start developing!
