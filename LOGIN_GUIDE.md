# Login Guide - TAI Evexia Application

## Access the Application
Navigate to: **http://localhost:4200/login**

## Language Fixed
✅ Changed from Spanish to English:
- "Entrar" → "Sign In"
- "e-mail:" → "Email:"
- "password:" → "Password:"

## Test Users Available

### Option 1: Use Quick Login Buttons
The login page has two buttons for quick access:

1. **"Simulate Admin"** - Logs you in as admin automatically
2. **"Simulate User"** - Logs you in as standard user automatically

### Option 2: Manual Login
Use these test credentials:

| Email | Password | Role |
|-------|----------|------|
| admin@evexia.com | admin123 | Admin |
| user@evexia.com | user123 | User |
| test@evexia.com | test123 | User |

## How to Test

### Quick Test (Recommended):
1. Go to http://localhost:4200/login
2. Click **"Simulate Admin"** button
3. You'll be logged in and redirected to the app

### Manual Test:
1. Go to http://localhost:4200/login
2. Enter email: `admin@evexia.com`
3. Enter password: `admin123`
4. Click **"Sign In"**

## After Login - Test the Compass Flow

Once logged in:

1. **Navigate to Compass**
2. **Create New Compass**
3. **Click sync buttons** to trigger data extraction
4. **Generate AI Topics** using the button in Meeting Topics panel
5. **Test calculations** - RMD, Tax, etc.

## API Endpoints Available

The mock auth system provides:
- `/api/v1/auth/login` - Login endpoint
- `/api/v1/auth/verify` - Token verification
- `/api/v1/auth/me` - Get current user info

## Troubleshooting

### If login fails:
1. Check backend is running: `curl http://localhost:8000/api/v1/health`
2. Check frontend compiled: Look for errors in terminal running `npm start`
3. Check browser console for errors (F12)

### Backend Test:
```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@evexia.com", "password": "admin123"}'
```

Should return a JWT token if working correctly.

## Security Note
⚠️ This is a mock authentication system for development only. 
Do not use in production!