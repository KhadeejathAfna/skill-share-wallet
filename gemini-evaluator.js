// Gemini API Configuration
const GEMINI_API_KEY = "AIzaSyDX_example_key"; // Replace with your actual Gemini API key
const GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent";

// Content Credit Evaluation System
class ContentEvaluator {
  constructor(apiKey) {
    this.apiKey = apiKey;
    this.baseUrl = GEMINI_API_URL;
  }

  /**
   * Evaluate content and assign credit points
   * @param {File} file - The uploaded file
   * @param {Object} metadata - File metadata (duration, quality, etc.)
   * @returns {Promise<Object>} - Evaluation result with credit points
   */
  async evaluateContent(file, metadata = {}) {
    try {
      // Validate API key
      if (!this.apiKey || this.apiKey.includes("example")) {
        return this.fallbackEvaluation(file, metadata);
      }

      const fileType = this.getFileType(file.type);
      const fileSize = this.formatFileSize(file.size);
      const duration = metadata.duration || "Unknown";
      const quality = metadata.quality || "Standard";

      // Create prompt for Gemini
      const prompt = this.createEvaluationPrompt(
        file.name,
        fileType,
        fileSize,
        duration,
        quality,
        metadata
      );

      // Call Gemini API
      const response = await fetch(`${this.baseUrl}?key=${this.apiKey}`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          contents: [
            {
              parts: [
                {
                  text: prompt,
                },
              ],
            },
          ],
          generationConfig: {
            temperature: 0.7,
            maxOutputTokens: 500,
          },
        }),
      });

      if (!response.ok) {
        console.warn("Gemini API error, using fallback evaluation");
        return this.fallbackEvaluation(file, metadata);
      }

      const data = await response.json();
      const evaluationText = data.contents[0].parts[0].text;

      // Parse Gemini response
      return this.parseGeminiResponse(evaluationText, file, metadata);
    } catch (error) {
      console.error("Error evaluating content with Gemini:", error);
      return this.fallbackEvaluation(file, metadata);
    }
  }

  /**
   * Create evaluation prompt for Gemini
   */
  createEvaluationPrompt(fileName, fileType, fileSize, duration, quality, metadata) {
    return `You are a content credit evaluation expert for an educational platform. 

Evaluate the following content and assign credit points based on quality, duration, and type:

Content Details:
- File Name: ${fileName}
- File Type: ${fileType}
- File Size: ${fileSize}
- Duration: ${duration}
- Quality Level: ${quality}
- Additional Info: ${JSON.stringify(metadata)}

Credit Point Guidelines:
- Video: 10-100 points (based on length and quality)
  * <5 min: 10-20 points
  * 5-15 min: 20-40 points
  * 15-45 min: 40-70 points
  * >45 min: 70-100 points
  * HD/Premium quality: +20% bonus
  
- Audio/Podcast: 5-50 points
  * <10 min: 5-15 points
  * 10-30 min: 15-30 points
  * >30 min: 30-50 points
  * Studio quality: +15% bonus
  
- PDF/Document: 5-40 points
  * <10 pages: 5-10 points
  * 10-50 pages: 10-25 points
  * >50 pages: 25-40 points
  * Well-formatted/professional: +10% bonus
  
- Presentation (PPT/PPTX): 10-50 points
  * <10 slides: 10-20 points
  * 10-30 slides: 20-35 points
  * >30 slides: 35-50 points
  * Animated/interactive: +15% bonus
  
- Image/Illustration: 5-25 points
  * Small: 5-10 points
  * Medium: 10-15 points
  * Large/High-res: 15-25 points
  * Professional/artistic: +20% bonus
  
- Excel/Spreadsheet: 5-35 points
  * Simple: 5-15 points
  * Complex with formulas: 15-30 points
  * Data-rich with analysis: 30-35 points

Please respond with ONLY a JSON object in this exact format (no markdown, no extra text):
{
  "creditPoints": <number>,
  "category": "<type>",
  "quality": "<low/medium/high>",
  "reasoning": "<brief explanation>",
  "bonusPoints": <number>,
  "totalPoints": <number>
}`;
  }

  /**
   * Parse Gemini response
   */
  parseGeminiResponse(responseText, file, metadata) {
    try {
      // Extract JSON from response
      const jsonMatch = responseText.match(/\{[\s\S]*\}/);
      if (!jsonMatch) {
        return this.fallbackEvaluation(file, metadata);
      }

      const evaluation = JSON.parse(jsonMatch[0]);

      return {
        success: true,
        ...evaluation,
        fileName: file.name,
        fileType: this.getFileType(file.type),
        fileSize: this.formatFileSize(file.size),
        evaluationMethod: "Gemini AI",
        timestamp: new Date().toISOString(),
      };
    } catch (error) {
      console.error("Error parsing Gemini response:", error);
      return this.fallbackEvaluation(file, metadata);
    }
  }

  /**
   * Fallback evaluation without Gemini API
   */
  fallbackEvaluation(file, metadata = {}) {
    const fileType = this.getFileType(file.type);
    const fileSize = file.size;
    const duration = metadata.duration || 0;
    let creditPoints = 0;
    let bonusPoints = 0;
    let quality = "medium";

    // Base points calculation
    switch (fileType.toLowerCase()) {
      case "video":
        if (duration < 300) creditPoints = 15; // <5 min
        else if (duration < 900) creditPoints = 30; // 5-15 min
        else if (duration < 2700) creditPoints = 55; // 15-45 min
        else creditPoints = 85; // >45 min

        // Quality bonus
        if (metadata.quality === "HD" || metadata.quality === "high") {
          bonusPoints = Math.floor(creditPoints * 0.2);
          quality = "high";
        }
        break;

      case "audio":
        if (duration < 600) creditPoints = 10; // <10 min
        else if (duration < 1800) creditPoints = 20; // 10-30 min
        else creditPoints = 40; // >30 min

        if (metadata.quality === "studio" || metadata.quality === "high") {
          bonusPoints = Math.floor(creditPoints * 0.15);
          quality = "high";
        }
        break;

      case "pdf":
        const pages = metadata.pages || Math.ceil(fileSize / 50000); // Estimate
        if (pages < 10) creditPoints = 8;
        else if (pages < 50) creditPoints = 18;
        else creditPoints = 35;

        if (metadata.quality === "professional" || metadata.quality === "high") {
          bonusPoints = Math.floor(creditPoints * 0.1);
          quality = "high";
        }
        break;

      case "presentation":
        const slides = metadata.slides || 10;
        if (slides < 10) creditPoints = 15;
        else if (slides < 30) creditPoints = 28;
        else creditPoints = 45;

        if (metadata.animated || metadata.quality === "high") {
          bonusPoints = Math.floor(creditPoints * 0.15);
          quality = "high";
        }
        break;

      case "image":
        const resolution = metadata.resolution || "medium";
        if (resolution === "low") creditPoints = 7;
        else if (resolution === "medium") creditPoints = 12;
        else creditPoints = 20;

        if (metadata.quality === "professional" || metadata.quality === "high") {
          bonusPoints = Math.floor(creditPoints * 0.2);
          quality = "high";
        }
        break;

      case "excel":
        if (fileSize < 100000) creditPoints = 10;
        else if (fileSize < 500000) creditPoints = 20;
        else creditPoints = 32;

        if (metadata.complexity === "high" || metadata.hasFormulas) {
          bonusPoints = Math.floor(creditPoints * 0.15);
          quality = "high";
        }
        break;

      default:
        creditPoints = Math.min(Math.floor(fileSize / 100000) * 5, 25);
    }

    const totalPoints = creditPoints + bonusPoints;

    return {
      success: true,
      creditPoints,
      category: fileType,
      quality,
      bonusPoints,
      totalPoints,
      reasoning: `Content evaluated based on type (${fileType}) and metadata. ${bonusPoints > 0 ? "Quality bonus applied." : ""}`,
      fileName: file.name,
      fileType,
      fileSize: this.formatFileSize(fileSize),
      evaluationMethod: "Fallback Algorithm",
      timestamp: new Date().toISOString(),
    };
  }

  /**
   * Get file type from MIME type
   */
  getFileType(mimeType) {
    if (mimeType.includes("video")) return "Video";
    if (mimeType.includes("audio")) return "Audio";
    if (mimeType.includes("image")) return "Image";
    if (mimeType.includes("pdf")) return "PDF";
    if (
      mimeType.includes("presentation") ||
      mimeType.includes("powerpoint") ||
      mimeType.includes("officedocument.presentationml")
    ) {
      return "Presentation";
    }
    if (
      mimeType.includes("spreadsheet") ||
      mimeType.includes("excel") ||
      mimeType.includes("officedocument.spreadsheetml")
    ) {
      return "Excel";
    }
    if (mimeType.includes("word") || mimeType.includes("document")) {
      return "Document";
    }
    return "File";
  }

  /**
   * Format file size
   */
  formatFileSize(bytes) {
    if (bytes === 0) return "0 Bytes";
    const k = 1024;
    const sizes = ["Bytes", "KB", "MB", "GB"];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round((bytes / Math.pow(k, i)) * 100) / 100 + " " + sizes[i];
  }
}

// Export for use in other files
if (typeof module !== "undefined" && module.exports) {
  module.exports = ContentEvaluator;
}
