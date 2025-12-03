# 🚀 InsightEngine: The Automated Data Storyteller

**Track:** Data Engineering & Analytics (H-001)  
**Tagline:** Converting raw chaotic data into executive-ready PDF & PPT narratives in under 60 seconds using GenAI.

![Project Status](https://img.shields.io/badge/Status-Prototype-green) ![Python](https://img.shields.io/badge/Backend-FastAPI-blue) ![React](https://img.shields.io/badge/Frontend-React-cyan) ![AI](https://img.shields.io/badge/AI-Gemini_1.5-orange)

---

## 1. Context & Problem (The "Why")
**The Pain Point:**  
Marketing and Sales teams currently waste 4-6 hours every week manually downloading CSVs, cleaning them in Excel, and taking screenshots to paste into PowerPoint decks. This process is:
1.  **Slow:** Insights lag behind real-time data.
2.  **Error-Prone:** Manual copy-pasting leads to wrong numbers.
3.  **Boring:** High-value analysts spend time on low-value formatting.

**The Solution:**  
**InsightEngine** is an automated pipeline. You simply drop a raw file (CSV, Excel, JSON) into the interface, and our "Universal Ingestion Engine" processes it, while our "AI Agent" writes the strategic narrative. The result is a downloadable, pixel-perfect PDF/PPT report.

---

## 2. Expected End Result
**For the User:**
1.  **Input:** Upload a raw marketing campaign CSV (or any structured data).
2.  **Process:** The system auto-detects schema, generates trend charts, and uses Google Gemini to write an "Executive Summary."
3.  **Output:** 
    *   📄 A **PDF Report** with charts and AI commentary.
    *   📊 A **PowerPoint (PPTX)** slide deck for meetings.

---

## 3. Technical Approach & Architecture
We moved beyond simple scripting to a modular **FastAPI + React** architecture.

### 🏗 System Architecture:
1.  **Universal Ingestion Layer:** A Python-based adapter pattern that standardizes inputs (`.csv`, `.xlsx`, `.json`) into a unified Pandas DataFrame.
2.  **Statistical Engine:** Uses `Pandas` and `Matplotlib` to mathematically identify trends (Peaks, Troughs, Correlations) before the AI sees the data.
3.  **The AI Analyst (Brain):** 
    *   We pass statistical summaries (not raw PII) to **Google Gemini 1.5 Flash**.
    *   System Prompt: *"Act as a Senior Data Analyst. Find the anomalies and suggest 3 actionable steps."*
4.  **Reporting Engine:** 
    *   `FPDF` for generating document layouts.
    *   `python-pptx` for generating native editable slides.

---

## 4. Tech Stack
*   **Frontend:** React.js + Vite + Material UI (MUI)
*   **Backend:** Python (FastAPI)
*   **Data Processing:** Pandas, NumPy
*   **AI Model:** Google Gemini 1.5 Flash (via LangChain)
*   **Visualization:** Matplotlib (Agg backend)
*   **Reporting:** FPDF (PDF), python-pptx (PowerPoint)

---

## 5. Challenges & Solutions
**Challenge 1: AI Hallucinations**  
*Issue:* The LLM would sometimes invent numbers if we just asked "How did we do?".  
*Solution:* We implemented a **"Strict Context" pipeline**. We calculate the math *deterministically* using Python first, and force the LLM to only interpret those specific numbers, preventing it from doing its own math.

**Challenge 2: Universal File Parsing**  
*Issue:* Users upload messy Excel files with different headers.  
*Solution:* Built a `UniversalIngestor` class that performs basic schema detection to standardize column names before processing.

---

## 6. Visual Proof
*(Screenshots to be added after first build)*

*   **Ingestion Interface:** React-based drag-and-drop.
*   **AI Chat Analysis:** Real-time conversation with the data.
*   **Final Artifact:** The generated PDF Report.

---

## 7. How to Run Locally

### Backend
```bash
cd backend
pip install -r requirements.txt
# Add GOOGLE_API_KEY to .env file
python main.py