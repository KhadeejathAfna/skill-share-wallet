# Gemini AI Credit Evaluation System - Setup Guide

## 🎯 Overview
The credit evaluation system uses Google's Gemini AI to automatically assess educational content and assign credit points based on:
- **Content Type**: Video, Audio, PDF, Presentation, Images, Excel sheets
- **Duration**: Length of video/audio content
- **Quality**: HD/Studio quality, professional formatting
- **Size**: File size and complexity
- **Metadata**: Additional parameters

## 🔑 Getting Your Gemini API Key

### Step 1: Visit Google AI Studio
1. Go to [Google AI Studio](https://aistudio.google.com/)
2. Click "Get API key" button
3. Create a new API key (it's FREE!)

### Step 2: Add Your API Key
1. Open `upload.html` in your editor
2. Find this line (around line 330):
```javascript
const evaluator = new ContentEvaluator("AIzaSyDX_YOUR_API_KEY_HERE");
```

3. Replace `AIzaSyDX_YOUR_API_KEY_HERE` with your actual API key

### Step 3: Test It Out
1. Go to the upload page
2. Select a file
3. You should see credit points being evaluated automatically!

## 💡 How Credit Points Work

### Video Content
- **< 5 minutes**: 10-20 points
- **5-15 minutes**: 20-40 points
- **15-45 minutes**: 40-70 points
- **> 45 minutes**: 70-100 points
- **Bonus**: +20% for HD/Premium quality

### Audio/Podcast
- **< 10 minutes**: 5-15 points
- **10-30 minutes**: 15-30 points
- **> 30 minutes**: 30-50 points
- **Bonus**: +15% for studio quality

### PDF/Documents
- **< 10 pages**: 5-10 points
- **10-50 pages**: 10-25 points
- **> 50 pages**: 25-40 points
- **Bonus**: +10% for professional formatting

### Presentations (PPT/PPTX)
- **< 10 slides**: 10-20 points
- **10-30 slides**: 20-35 points
- **> 30 slides**: 35-50 points
- **Bonus**: +15% for animated/interactive content

### Images/Illustrations
- **Small**: 5-10 points
- **Medium**: 10-15 points
- **Large/High-res**: 15-25 points
- **Bonus**: +20% for professional/artistic quality

### Excel/Spreadsheets
- **Simple data**: 5-15 points
- **Complex with formulas**: 15-30 points
- **Data-rich with analysis**: 30-35 points

## 🚀 Features

### Real-time Evaluation
- Credits are calculated as soon as files are selected
- No need to wait for upload to see earned credits
- Fallback algorithm if Gemini API is unavailable

### Quality Bonuses
- Automatic detection of quality levels
- Extra points for professional/high-quality content
- Clear breakdown of base points vs bonus

### Fallback System
- If API key is invalid or unavailable, uses algorithm-based evaluation
- Ensures credits are always calculated
- No disruption to user experience

## 📊 Evaluation Methods

### Method 1: Gemini AI (When API Key is Valid)
- Advanced AI-based evaluation
- Considers nuanced factors
- Provides detailed reasoning
- Most accurate results

### Method 2: Fallback Algorithm (Backup)
- Uses file type, size, and metadata
- Instant calculation
- Reliable and consistent
- Guaranteed to work offline

## 🔒 Security Notes

- API key is used only for content evaluation
- No file contents are sent to Gemini
- Only metadata is analyzed
- Free tier available with rate limits

## 🛠️ Customization

### Modify Point Values
Edit the `createEvaluationPrompt()` method in `gemini-evaluator.js` to change point allocations.

### Add New File Types
Add evaluation logic for new file types in the `fallbackEvaluation()` method.

### Change Bonus Percentages
Adjust bonus multipliers in the `fallbackEvaluation()` method (e.g., 0.2 = 20% bonus).

## 📱 Integration

The system is integrated into:
- **upload.html**: Main upload interface with credit display
- **gemini-evaluator.js**: Core evaluation engine
- **dashboard.html**: Future: Display earned credits in user profile

## ❓ Troubleshooting

### "Evaluating credits..." stays forever
- Check if API key is valid
- Fallback algorithm should activate within a few seconds
- Check browser console for errors

### No credit points showing
- Verify API key is set correctly
- Check that gemini-evaluator.js is loaded
- Ensure file type is supported

### Credits seem too low/high
- Different file types have different scales
- Check quality metadata (HD vs standard)
- Gemini AI may evaluate based on content quality

## 📚 Learn More

- [Google Gemini API Docs](https://ai.google.dev/)
- [Supported File Types](https://support.google.com/generativeai/)
- [Credit Point System Design](./gemini-evaluator.js)

---

**Made with ❤️ for Skill Share Wallet**
