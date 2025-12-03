# 🚀 InsightEngine: The Automated Data Storyteller

**Track:** Data Engineering & Analytics (H-001)  
**Tagline:** A Multi-Agentic System that converts raw CSV/Excel logs into executive-ready Strategic PDF Reports in under 60 seconds.

![Project Status](https://img.shields.io/badge/Status-Complete-success) ![Python](https://img.shields.io/badge/Backend-FastAPI-blue) ![React](https://img.shields.io/badge/Frontend-React_TypeScript-cyan) ![AI](https://img.shields.io/badge/AI-Gemini_2.5_Flash-orange)

---

## 1. The Context & Problem
**The Pain Point:**  
Marketing and Sales teams currently waste 4-6 hours every week manually downloading CSVs, cleaning them in Excel, and taking screenshots to paste into PowerPoint decks. This process is:
1.  **Slow:** Insights lag behind real-time data.
2.  **Bias-Prone:** Humans cherry-pick data that looks good rather than what is statistically significant.
3.  **Unscalable:** Manually analyzing correlations across 20+ columns (e.g., Demographics vs. Loyalty) is impossible for humans to do quickly.

**The Solution:**  
**InsightEngine** is an event-driven pipeline. You simply drop a raw file (`customers.csv`, Excel, JSON) into the interface. Our system uses a **2-Stage Agentic Workflow** to mathematically identify hidden trends, select the most relevant visualizations, and write a "Senior Analyst" level report automatically.

---

## 2. Expected End Result
**For the User:**
1.  **Input:** Upload a raw dataset (e.g., `customers.csv`).
2.  **Action:** The system automatically profiles the data.
3.  **Output:** 
    *   A **Strategic PDF Report** containing Executive Summaries, Deep-Dive Insights, and Strategic Recommendations.
    *   **Smart Visualizations:** Charts are automatically generated and aligned with the text.
    *   **Highlighted Insights:** Key impact metrics are **bolded** for readability.

---

## 3. Technical Approach (The "Secret Sauce")

We moved beyond simple LLM wrapping to build a robust **Deterministic + Probabilistic** pipeline.

### 🏗 System Architecture Flow:

#### 1. Universal Ingestion & One-Hot Encoding
*   **Logic:** We built a `UniversalIngestor` class that standardizes inputs into a strict Pandas DataFrame.
*   **The Math:** Before sending data to the AI, we perform **One-Hot Encoding** on categorical variables (e.g., `Country`, `Gender`, `Loyalty Tier`).
*   **Why?** This allows us to calculate a mathematical **Correlation Matrix** across mixed data types, revealing hidden patterns (e.g., "Gender" vs "Churn") that standard tools miss.

#### 2. The 2-Stage Agentic Pipeline (Gemini 2.5 Flash)

*   **Stage 1: The Strategist (Selector Agent)**
    *   *Input:* The One-Hot Correlation Matrix + Metadata of 20+ pre-generated charts.
    *   *Task:* "Analyze the correlations. Select the Top 4-6 charts that explain the most critical business variance."
    *   *Output:* A JSON list of Shortlisted Chart IDs (filtering out noise).

*   **Stage 2: The Storyteller (Report Agent)**
    *   *Input:* The Shortlisted Charts + Statistical Summary.
    *   *Task:* "Write a narrative report. Assign specific charts to specific insights. Use **bold** formatting for impact."
    *   *Output:* Structured JSON content with specific Chart IDs linked to text sections.

#### 3. The Smart PDF Engine (Layout Algorithm)
We built a custom `PDFReport` class in Python to solve common generation issues:
*   **Lookahead Logic:** Before printing a section, the engine calculates the vertical space required (`Heading + Chart + Text`). If the cursor `y > 220mm`, it forces a page break. This prevents "Orphan Headings" (titles at the bottom of a page with the graph on the next).
*   **Insight Tracking:** A monitoring variable tracks the number of generated insights to dynamically number them ("Insight 1", "Insight 2") while keeping static headers like "Executive Summary" clean.

---

## 4. Tech Stack
*   **Frontend:** React.js, TypeScript, Vite, Material UI (MUI).
*   **Backend:** Python 3.9+, FastAPI.
*   **Data Processing:** Pandas, NumPy, Scikit-Learn (One-Hot Encoding).
*   **AI Model:** Google Gemini 2.5 Flash (via LangChain).
*   **Visualization:** Matplotlib, Seaborn.
*   **Reporting:** FPDF (Custom Class).

---

## 5. Visual Proof

### 1. The Dashboard Interface
*Clean, Modern UI with Drag-and-Drop capability.*
![Home Page](screenshots/home_page.png)

### 2. The AI Analyst Agent
*Real-time processing updates. The user uploads `customers.csv` and the Agent begins the statistical profiling.*
![Chat Interface](screenshots/chat_interface.png)

### 3. Shortlisted Visuals & Correlation Matrix
*The "Strategist Agent" automatically curated these specific charts from the raw data based on the One-Hot Correlation Matrix shown.*
![Shortlisted Visuals](screenshots/shortlisted_visuals.png)

### 4. The Final Strategic Report (PDF)
*The final output. Note the **Bolded Text**, the perfect alignment of the Chart under "Insight 5", and the "Strategic Recommendations" section.*
![PDF Report](screenshots/pdf_report.png)

---

## 6. How to Run Locally

### Prerequisites
*   Python 3.9+
*   Node.js & npm
*   A Google Gemini API Key

### Step 1: Backend Setup
```bash
cd backend
python -m venv venv
# Activate Venv (Windows: venv\Scripts\activate | Mac: source venv/bin/activate)
pip install -r requirements.txt

# Create a .env file with your key
echo "GOOGLE_API_KEY=AIzaSy..." > .env

# Run Server
python main.py

### Step 2: Frontend Setup
```bash
cd frontend
npm install
npm run dev


