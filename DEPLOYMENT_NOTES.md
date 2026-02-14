# Deployment Notes for palletflipapp.com

## ⚠️ IMPORTANT: Before Deploying to palletflipapp.com

### 1. eBay Developer Portal Updates
You **MUST** update your eBay RuName (OAuth Redirect URI) in your eBay Developer Account:

**Current (Development):**
- `https://emergency-fix-8.preview.emergentagent.com/api/ebay/callback`

**Production (Update to):**
- `https://palletflipapp.com/api/ebay/callback`

**Steps:**
1. Go to: https://developer.ebay.com/my/auth
2. Navigate to "User Tokens"
3. Update your OAuth RuName to: `https://palletflipapp.com/api/ebay/callback`
4. Save changes

### 2. Environment Variables for Production

Update your production `.env` file:

```env
# Production Domain
PRODUCTION_DOMAIN="palletflipapp.com"
PRODUCTION_URL="https://palletflipapp.com"

# eBay - Use production redirect URI
EBAY_REDIRECT_URI="https://palletflipapp.com/api/ebay/callback"

# CORS - Restrict to your domain
CORS_ORIGINS="https://palletflipapp.com,https://www.palletflipapp.com"

# Database - Use production MongoDB
MONGO_URL="your_production_mongodb_url"
DB_NAME="pallet_flip_app"
```

### 3. OAuth Providers

#### Google OAuth (for user authentication)
When setting up Google OAuth for production:
1. Go to: https://console.cloud.google.com
2. Create OAuth 2.0 Client ID
3. Add authorized redirect URIs:
   - `https://palletflipapp.com/auth/callback`
   - `https://www.palletflipapp.com/auth/callback`

#### eBay OAuth
Already configured above. Make sure redirect URI matches exactly in:
- Your eBay Developer Portal
- Your `.env` file
- Your backend OAuth code

### 4. SSL Certificate
Ensure your domain has a valid SSL certificate:
- eBay requires HTTPS for all OAuth callbacks
- Use Let's Encrypt, Cloudflare, or your hosting provider

### 5. DNS Configuration
Point your domain to your production server:
```
A Record: palletflipapp.com → Your Server IP
A Record: www.palletflipapp.com → Your Server IP
```

### 6. CORS Configuration
In production, restrict CORS to your domain only (not `*`):
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://palletflipapp.com", "https://www.palletflipapp.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### 7. Security Checklist
- [ ] HTTPS enabled on all endpoints
- [ ] CORS restricted to palletflipapp.com
- [ ] API keys stored securely (environment variables, not in code)
- [ ] MongoDB connection secured with authentication
- [ ] Session tokens using httpOnly cookies
- [ ] Rate limiting enabled on public endpoints

### 8. Deployment Architecture

**Recommended Setup:**
```
Frontend: palletflipapp.com (React app)
Backend API: palletflipapp.com/api (FastAPI)
Database: MongoDB (Atlas or self-hosted)
```

**Alternative Setup:**
```
Frontend: palletflipapp.com (React app)
Backend API: api.palletflipapp.com (FastAPI)
Database: MongoDB (Atlas or self-hosted)
```

If using subdomain for API, update:
- eBay redirect: `https://api.palletflipapp.com/ebay/callback`
- CORS: Include both domains
- Frontend API calls: Point to `https://api.palletflipapp.com`

### 9. Testing Before Go-Live
1. Test eBay OAuth flow on production domain
2. Test Google OAuth flow
3. Test image upload and processing
4. Test full listing creation flow
5. Create at least one real listing to verify end-to-end

### 10. Post-Deployment
- Monitor logs for errors
- Set up error tracking (Sentry, etc.)
- Monitor eBay API rate limits
- Set up automated backups for MongoDB
- Monitor OpenAI API usage and costs

---

## Current Development Environment

**Domain:** emergency-fix-8.preview.emergentagent.com (Emergent hosting)
**Purpose:** Development and testing
**Note:** Will be replaced with palletflipapp.com in production
