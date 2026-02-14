# Pallet Flipping Listing Automation App - Product Requirements

## Reference Job
d68fkac (Emergency Fix - E-1 fired, E-2 taking over)

## Production Domain
**palletflipapp.com**
- App will be deployed independently (not on Emergent)
- Owned by user's company

## Overview
Mobile/Web application that streamlines the process of listing pallet flip items on eBay by automating photography, pricing analysis, and listing creation.

## Core User Flow
1. **Image Upload**: User takes 2-6 pictures with their cell phone and uploads to app
2. **Product Details**: User enters product condition and optional amplifying information
3. **Click Analyze**: App performs:
   - eBay API call to research and recommend sell price
   - AI background removal on images
   - Option to keep original photos if preferred
4. **Review & Edit**: User reviews all generated content and can edit anything
5. **Post to eBay**: User clicks post and listing goes live on their linked eBay account

## Future Features (Phase 2+)
- Facebook Marketplace integration
- Additional marketplace integrations as needed

## Technical Requirements

### Integrations Needed
- **eBay API**: 
  - Search/research for pricing recommendations
  - Post listings to user's eBay account
  - OAuth for account linking
- **Background Removal**: AI-powered background removal service
- **Image Processing**: Upload, storage, and manipulation

### Key Features
- Multi-image upload (2-6 images)
- Product condition dropdown/selection
- Free-form text field for additional details
- AI-powered price recommendation
- Background removal with original option toggle
- Edit interface for all generated content
- Direct posting to eBay

## User Personas
**Primary**: Pallet flippers who need to quickly list multiple items for resale

## Success Metrics
- Time from photo to live listing < 5 minutes
- Accurate price recommendations
- Clean, professional-looking product photos
- Successful eBay posting rate

## Technical Decisions (User Confirmed)

### 1. eBay Integration
- User has eBay Developer API credentials (App ID, Cert ID, Dev ID)
- Will use eBay Browse/Finding API for price research
- Will use eBay Sell/Trading API for listing creation
- OAuth for account linking

### 2. Background Removal
- Use **rembg** library (open-source Python, high quality, fast)
- Good balance of quality and speed (no external API costs)
- Processes images locally

### 3. Image Storage
- **Temporary storage** during processing (MongoDB GridFS or filesystem)
- Upload processed images to eBay
- Clean up after successful eBay upload
- No long-term storage needed

### 4. AI/LLM Integration
- User has **OpenAI API key available**
- Use OpenAI Vision for:
  - Analyzing uploaded product images
  - Identifying products automatically
  - Generating product titles and descriptions
  - Enhancing listing content
- Model: GPT-4 Vision or GPT-5 with vision capabilities

### 5. Authentication
- **Google OAuth** for user login (primary)
- **Apple OAuth** for iOS users (future)
- **Facebook OAuth** for additional option (future)
- Link Google account to eBay OAuth tokens
- Session management with MongoDB

### 6. User Flow
Primary authentication: Google OAuth (Emergent managed)
eBay account linking: eBay OAuth (separate flow)
User logs in with Google → Links eBay account → Can post listings
