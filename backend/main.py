import os
import glob
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from langchain_google_genai import ChatGoogleGenerativeAI
from fpdf import FPDF
from dotenv import load_dotenv
import json
import re

# --- SETUP ---
load_dotenv()
app = FastAPI(title="InsightEngine API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs("static", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.7)

# --- HELPERS ---

def cleanup_static_folder():
    """Flushes the static folder to ensure no old data remains."""
    files = glob.glob('static/*')
    for f in files:
        try:
            os.remove(f)
        except Exception as e:
            print(f"Error deleting {f}: {e}")

class UniversalIngestor:
    def process(self, file_path: str, filename: str) -> pd.DataFrame:
        try:
            if filename.endswith('.csv'):
                return pd.read_csv(file_path)
            elif filename.endswith(('.xls', '.xlsx')):
                return pd.read_excel(file_path)
            elif filename.endswith('.json'):
                return pd.read_json(file_path)
            return None
        except Exception as e:
            print(f"Error reading file: {e}")
            return None

class ChartFactory:
    def __init__(self, output_dir="static"):
        self.output_dir = output_dir

    def generate_all(self, df: pd.DataFrame):
        registry = []
        valid_cols = [c for c in df.columns if 'id' not in c.lower() and 'code' not in c.lower()]
        
        for col in valid_cols:
            safe_col = "".join([c if c.isalnum() else "_" for c in col])
            
            # Categorical
            if df[col].dtype == 'object' or df[col].nunique() < 15:
                if df[col].nunique() > 20: continue
                
                # Bar
                plt.figure(figsize=(10, 6))
                df[col].value_counts().head(10).plot(kind='bar', color='#1e88e5')
                plt.title(f"Distribution: {col}")
                plt.tight_layout()
                path = f"{self.output_dir}/bar_{safe_col}.png"
                plt.savefig(path)
                plt.close()
                registry.append({"id": f"bar_{safe_col}", "col": col, "type": "Bar Chart", "path": path})

            # Numerical
            elif pd.api.types.is_numeric_dtype(df[col]):
                plt.figure(figsize=(10, 6))
                sns.histplot(df[col], kde=True, color='#43a047')
                plt.title(f"Distribution: {col}")
                plt.tight_layout()
                path = f"{self.output_dir}/hist_{safe_col}.png"
                plt.savefig(path)
                plt.close()
                registry.append({"id": f"hist_{safe_col}", "col": col, "type": "Histogram", "path": path})

        return registry

    def generate_correlation_matrix(self, df: pd.DataFrame):
        df_encoded = df.select_dtypes(include=[np.number]).copy()
        cat_cols = [c for c in df.columns if df[c].dtype == 'object' and df[c].nunique() < 10]
        if cat_cols:
            df_dummies = pd.get_dummies(df[cat_cols], drop_first=True)
            df_encoded = pd.concat([df_encoded, df_dummies], axis=1)
        
        if len(df_encoded.columns) > 1:
            plt.figure(figsize=(12, 10))
            sns.heatmap(df_encoded.corr(), cmap='RdBu', center=0, annot=False)
            plt.title("Correlation Matrix")
            plt.tight_layout()
            path = f"{self.output_dir}/heatmap.png"
            plt.savefig(path)
            plt.close()
            return path, df_encoded.corr().to_string()
        return None, "No correlation data."

class PDFReport(FPDF):
    def header(self):
        # FIX 1: Only show header on Page 1
        if self.page_no() == 1:
            self.set_font('Arial', 'B', 24)
            self.set_text_color(33, 150, 243)
            self.cell(0, 10, 'Strategic AI Report', 0, 1, 'C')
            self.ln(10) 
        else:
            self.set_y(15) # Reset Y to top margin

    def write_html_bold(self, text):
        self.set_font('Arial', '', 11)
        self.set_text_color(0, 0, 0)
        parts = text.split('**')
        for i, part in enumerate(parts):
            if i % 2 == 1:
                self.set_font('Arial', 'B', 11)
                self.write(6, part)
            else:
                self.set_font('Arial', '', 11)
                self.write(6, part)
        self.ln(5)

# --- ROUTES ---

@app.post("/analyze")
async def analyze_data(file: UploadFile = File(...)):
    # 1. FLUSH OLD FILES
    cleanup_static_folder()
    
    # 2. SAVE NEW FILE
    file_location = f"static/{file.filename}"
    with open(file_location, "wb+") as file_object:
        file_object.write(file.file.read())
    
    # 3. INGEST
    ingestor = UniversalIngestor()
    df = ingestor.process(file_location, file.filename)
    if df is None: raise HTTPException(status_code=400, detail="Parse Error")

    # 4. GENERATE CHARTS
    factory = ChartFactory()
    all_charts = factory.generate_all(df)
    heatmap_path, corr_str = factory.generate_correlation_matrix(df)
    
    # 5. LLM CALL 1: SELECTION
    charts_meta = [{"id": c['id'], "col": c['col']} for c in all_charts]
    prompt_select = f"""
    Context: Strategic Data Analyst.
    Correlations: {corr_str[:2000]}...
    Available Charts: {json.dumps(charts_meta)}
    
    Task: Select top 4-6 chart IDs that show the most important insights.
    Output: JSON Array of IDs. Example: ["bar_country", "hist_age"]
    """
    try:
        res = llm.invoke(prompt_select).content
        selected_ids = json.loads(res.replace("```json", "").replace("```", "").strip())
    except:
        selected_ids = [c['id'] for c in all_charts[:4]]

    shortlisted = [c for c in all_charts if c['id'] in selected_ids]
    if heatmap_path:
        shortlisted.insert(0, {"id": "heatmap", "path": heatmap_path})

    # 6. LLM CALL 2: REPORT
    prompt_report = f"""
    Write a Strategic Report.
    Use these charts: {[c['id'] for c in shortlisted]}
    Correlations: {corr_str[:1000]}...
    
    Structure (JSON):
    [
      {{ "title": "Executive Summary", "content": "...", "chart_id": null }},
      {{ "title": "Insight 1: [Topic]", "content": "...", "chart_id": "{shortlisted[0]['id']}" }},
      {{ "title": "Strategic Recommendations", "content": "- Bullet 1...\\n- Bullet 2...", "chart_id": null }}
    ]
    Use **bold** for impact.
    """
    try:
        res = llm.invoke(prompt_report).content
        raw_report_data = json.loads(res.replace("```json", "").replace("```", "").strip())
    except:
        raw_report_data = [{"title": "Analysis", "content": "Analysis generated.", "chart_id": None}]

    # --- STEP 6.5: INTELLIGENT STRUCTURING & NUMBERING ---
    final_report_structure = []
    insight_count = 0 

    for section in raw_report_data:
        title_lower = section.get('title', '').lower()
        
        # KEY FIX: Don't number "Summary", "Recommendation", or "Conclusion"
        is_special_section = any(x in title_lower for x in ['summary', 'recommendation', 'conclusion', 'future'])
        
        if is_special_section:
            final_report_structure.append(section)
        else:
            # It is a specific Insight -> Increment Counter
            insight_count += 1
            
            # Clean title to remove existing numbering (e.g., "1. Demographics" -> "Demographics")
            clean_title = section['title']
            clean_title = re.sub(r"^(Insight\s?\d*[:\.]?)", "", clean_title, flags=re.IGNORECASE).strip()
            
            section['title'] = f"Insight {insight_count}: {clean_title}"
            final_report_structure.append(section)

    # 7. GENERATE PDF (With Lookahead & Spacing Logic)
    pdf = PDFReport()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    
    for section in final_report_structure:
        # --- LOOKAHEAD LOGIC ---
        # Calculate needed space:
        # Chart: ~110mm | No Chart: ~40mm
        has_chart = section.get('chart_id') is not None
        current_y = pdf.get_y()
        
        # If we are near bottom (Page is ~297mm), add page
        # We leave 15mm margin, so max Y is ~280
        threshold = 170 if has_chart else 240

        if current_y > threshold:
            pdf.add_page()

        # Print Title
        pdf.set_font("Arial", 'B', 14)
        pdf.set_text_color(33, 150, 243) 
        pdf.cell(0, 10, section['title'], ln=True)
        
        # Print Chart
        cid = section.get('chart_id')
        if cid:
            chart = next((c for c in shortlisted if c['id'] == cid), None)
            if chart: 
                # Safety check for image
                if pdf.get_y() > 180: 
                    pdf.add_page()
                    # Reprint title on new page context if image pushed it
                    pdf.set_font("Arial", 'B', 14)
                    pdf.cell(0, 10, section['title'] + " (Visual)", ln=True)
                    
                pdf.image(chart['path'], x=15, w=170)
                pdf.ln(5)
            
        # Print Content
        if section.get('content'):
            pdf.write_html_bold(section['content'])
        
        # --- SPACING BETWEEN SECTIONS ---
        pdf.ln(12) 
            
    pdf.output("static/report.pdf")

    # 8. PREPARE RESPONSE FOR FRONTEND
    chart_urls = [f"http://localhost:8000/{c['path']}" for c in shortlisted]

    return {
        "status": "success",
        "insight": "Strategic Report Ready. See visualizations on the right.",
        "charts": chart_urls
    }

@app.get("/download/pdf")
def download_pdf():
    return FileResponse("static/report.pdf", media_type='application/pdf', filename="Strategic_Report.pdf")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)


# import os
# import glob
# import pandas as pd
# import numpy as np
# import matplotlib
# matplotlib.use('Agg')
# import matplotlib.pyplot as plt
# import seaborn as sns
# from fastapi import FastAPI, UploadFile, File, HTTPException
# from fastapi.responses import FileResponse
# from fastapi.middleware.cors import CORSMiddleware
# from fastapi.staticfiles import StaticFiles
# from langchain_google_genai import ChatGoogleGenerativeAI
# from fpdf import FPDF
# from dotenv import load_dotenv
# import json

# # --- SETUP ---
# load_dotenv()
# app = FastAPI(title="InsightEngine API")

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# os.makedirs("static", exist_ok=True)
# app.mount("/static", StaticFiles(directory="static"), name="static")

# llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.7)

# # --- HELPERS ---

# def cleanup_static_folder():
#     """Flushes the static folder to ensure no old data remains."""
#     files = glob.glob('static/*')
#     for f in files:
#         try:
#             os.remove(f)
#         except Exception as e:
#             print(f"Error deleting {f}: {e}")

# class UniversalIngestor:
#     def process(self, file_path: str, filename: str) -> pd.DataFrame:
#         try:
#             if filename.endswith('.csv'):
#                 return pd.read_csv(file_path)
#             elif filename.endswith(('.xls', '.xlsx')):
#                 return pd.read_excel(file_path)
#             elif filename.endswith('.json'):
#                 return pd.read_json(file_path)
#             return None
#         except Exception as e:
#             print(f"Error reading file: {e}")
#             return None

# class ChartFactory:
#     def __init__(self, output_dir="static"):
#         self.output_dir = output_dir

#     def generate_all(self, df: pd.DataFrame):
#         registry = []
#         valid_cols = [c for c in df.columns if 'id' not in c.lower() and 'code' not in c.lower()]
        
#         for col in valid_cols:
#             safe_col = "".join([c if c.isalnum() else "_" for c in col])
            
#             # Categorical
#             if df[col].dtype == 'object' or df[col].nunique() < 15:
#                 if df[col].nunique() > 20: continue
                
#                 # Bar
#                 plt.figure(figsize=(10, 6))
#                 df[col].value_counts().head(10).plot(kind='bar', color='#1e88e5')
#                 plt.title(f"Distribution: {col}")
#                 plt.tight_layout()
#                 path = f"{self.output_dir}/bar_{safe_col}.png"
#                 plt.savefig(path)
#                 plt.close()
#                 registry.append({"id": f"bar_{safe_col}", "col": col, "type": "Bar Chart", "path": path})

#             # Numerical
#             elif pd.api.types.is_numeric_dtype(df[col]):
#                 plt.figure(figsize=(10, 6))
#                 sns.histplot(df[col], kde=True, color='#43a047')
#                 plt.title(f"Distribution: {col}")
#                 plt.tight_layout()
#                 path = f"{self.output_dir}/hist_{safe_col}.png"
#                 plt.savefig(path)
#                 plt.close()
#                 registry.append({"id": f"hist_{safe_col}", "col": col, "type": "Histogram", "path": path})

#         return registry

#     def generate_correlation_matrix(self, df: pd.DataFrame):
#         df_encoded = df.select_dtypes(include=[np.number]).copy()
#         cat_cols = [c for c in df.columns if df[c].dtype == 'object' and df[c].nunique() < 10]
#         if cat_cols:
#             df_dummies = pd.get_dummies(df[cat_cols], drop_first=True)
#             df_encoded = pd.concat([df_encoded, df_dummies], axis=1)
        
#         if len(df_encoded.columns) > 1:
#             plt.figure(figsize=(12, 10))
#             sns.heatmap(df_encoded.corr(), cmap='RdBu', center=0, annot=False)
#             plt.title("Correlation Matrix")
#             plt.tight_layout()
#             path = f"{self.output_dir}/heatmap.png"
#             plt.savefig(path)
#             plt.close()
#             return path, df_encoded.corr().to_string()
#         return None, "No correlation data."

# class PDFReport(FPDF):
#     def header(self):
#         # FIX 1: Only show header on Page 1
#         if self.page_no() == 1:
#             self.set_font('Arial', 'B', 24)
#             self.set_text_color(33, 150, 243)
#             self.cell(0, 10, 'Strategic AI Report', 0, 1, 'C')
#             self.ln(10) # Add space after header
#         else:
#             self.set_y(10) # Reset Y to top margin

#     def write_html_bold(self, text):
#         self.set_font('Arial', '', 11)
#         self.set_text_color(0, 0, 0)
#         parts = text.split('**')
#         for i, part in enumerate(parts):
#             if i % 2 == 1:
#                 self.set_font('Arial', 'B', 11)
#                 self.write(6, part)
#             else:
#                 self.set_font('Arial', '', 11)
#                 self.write(6, part)
#         self.ln(8)

# # --- ROUTES ---

# @app.post("/analyze")
# async def analyze_data(file: UploadFile = File(...)):
#     # 1. FLUSH OLD FILES
#     cleanup_static_folder()
    
#     # 2. SAVE NEW FILE
#     file_location = f"static/{file.filename}"
#     with open(file_location, "wb+") as file_object:
#         file_object.write(file.file.read())
    
#     # 3. INGEST
#     ingestor = UniversalIngestor()
#     df = ingestor.process(file_location, file.filename)
#     if df is None: raise HTTPException(status_code=400, detail="Parse Error")

#     # 4. GENERATE CHARTS
#     factory = ChartFactory()
#     all_charts = factory.generate_all(df)
#     heatmap_path, corr_str = factory.generate_correlation_matrix(df)
    
#     # 5. LLM CALL 1: SELECTION
#     charts_meta = [{"id": c['id'], "col": c['col']} for c in all_charts]
#     prompt_select = f"""
#     Context: Strategic Data Analyst.
#     Correlations: {corr_str[:2000]}...
#     Available Charts: {json.dumps(charts_meta)}
    
#     Task: Select top 4-6 chart IDs that show the most important insights.
#     Output: JSON Array of IDs. Example: ["bar_country", "hist_age"]
#     """
#     try:
#         res = llm.invoke(prompt_select).content
#         selected_ids = json.loads(res.replace("```json", "").replace("```", "").strip())
#     except:
#         selected_ids = [c['id'] for c in all_charts[:4]]

#     shortlisted = [c for c in all_charts if c['id'] in selected_ids]
#     if heatmap_path:
#         shortlisted.insert(0, {"id": "heatmap", "path": heatmap_path})

#     # 6. LLM CALL 2: REPORT
#     prompt_report = f"""
#     Write a Strategic Report.
#     Use these charts: {[c['id'] for c in shortlisted]}
#     Correlations: {corr_str[:1000]}...
    
#     Structure (JSON):
#     [
#       {{ "title": "Executive Summary", "content": "...", "chart_id": null }},
#       {{ "title": "Insight 1: [Topic]", "content": "...", "chart_id": "{shortlisted[0]['id']}" }},
#       {{ "title": "Insight 2: [Topic]", "content": "...", "chart_id": "..." }}
#     ]
#     Use **bold** for impact.
#     """
#     try:
#         res = llm.invoke(prompt_report).content
#         raw_report_data = json.loads(res.replace("```json", "").replace("```", "").strip())
#     except:
#         raw_report_data = [{"title": "Analysis", "content": "Analysis generated.", "chart_id": None}]

#     # --- NEW STEP: STRUCTURING DATA WITH MONITORING VARIABLE ---
#     final_report_structure = []
#     insight_count = 0  # Monitoring variable

#     for section in raw_report_data:
#         title_lower = section.get('title', '').lower()
        
#         # If it's the Summary, keep it as is
#         if 'summary' in title_lower:
#             final_report_structure.append(section)
#         else:
#             # It is an Insight -> Increment Counter
#             insight_count += 1
            
#             # Format title to ensure it counts up (Insight 1, Insight 2, etc.)
#             # This fixes the issue where the LLM might give random titles
#             clean_title = section['title']
#             if "insight" in title_lower:
#                 # Remove old numbering if exists to avoid "Insight 1 Insight 1"
#                 if ":" in clean_title:
#                     clean_title = clean_title.split(":", 1)[1].strip()
#                 else:
#                      clean_title = clean_title.replace("Insight", "").strip()
            
#             section['title'] = f"Insight {insight_count}: {clean_title}"
#             final_report_structure.append(section)

#     # 7. GENERATE PDF (With FIXED Page Logic using Updated Structure)
#     pdf = PDFReport()
#     pdf.set_auto_page_break(auto=True, margin=15)
#     pdf.add_page()
    
#     for section in final_report_structure:
#         # --- LOOKAHEAD LOGIC START ---
#         # Calculate how much vertical space we need for this section
#         has_chart = section.get('chart_id') is not None
#         current_y = pdf.get_y()
        
#         # Threshold: If current Y > threshold, force new page
#         threshold = 180 if has_chart else 240

#         if current_y > threshold:
#             pdf.add_page()
#         # --- LOOKAHEAD LOGIC END ---

#         # Now print Heading (It will be safe on current page or top of new page)
#         pdf.set_font("Arial", 'B', 14)
#         pdf.set_text_color(33, 150, 243) # Blue color for subheadings
#         pdf.cell(0, 10, section['title'], ln=True)
        
#         # Print Chart
#         cid = section.get('chart_id')
#         if cid:
#             chart = next((c for c in shortlisted if c['id'] == cid), None)
#             if chart: 
#                 pdf.image(chart['path'], x=15, w=170)
#                 pdf.ln(5)
            
#         # Print Content
#         if section.get('content'):
#             pdf.write_html_bold(section['content'])
#             pdf.ln(5)
            
#     pdf.output("static/report.pdf")

#     # 8. PREPARE RESPONSE FOR FRONTEND
#     chart_urls = [f"http://localhost:8000/{c['path']}" for c in shortlisted]

#     return {
#         "status": "success",
#         "insight": "Strategic Report Ready. See visualizations on the right.",
#         "charts": chart_urls
#     }

# @app.get("/download/pdf")
# def download_pdf():
#     return FileResponse("static/report.pdf", media_type='application/pdf', filename="Strategic_Report.pdf")

# if __name__ == "__main__":
#     import uvicorn
#     uvicorn.run(app, host="0.0.0.0", port=8000)


# import os
# import glob
# import pandas as pd
# import numpy as np
# import matplotlib
# matplotlib.use('Agg')
# import matplotlib.pyplot as plt
# import seaborn as sns
# from fastapi import FastAPI, UploadFile, File, HTTPException
# from fastapi.responses import FileResponse
# from fastapi.middleware.cors import CORSMiddleware
# from fastapi.staticfiles import StaticFiles
# from langchain_google_genai import ChatGoogleGenerativeAI
# from fpdf import FPDF
# from dotenv import load_dotenv
# import json

# # --- SETUP ---
# load_dotenv()
# app = FastAPI(title="InsightEngine API")

# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# os.makedirs("static", exist_ok=True)
# app.mount("/static", StaticFiles(directory="static"), name="static")

# llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.7)

# # --- HELPERS ---

# def cleanup_static_folder():
#     """Flushes the static folder to ensure no old data remains."""
#     files = glob.glob('static/*')
#     for f in files:
#         try:
#             os.remove(f)
#         except Exception as e:
#             print(f"Error deleting {f}: {e}")

# class UniversalIngestor:
#     def process(self, file_path: str, filename: str) -> pd.DataFrame:
#         try:
#             if filename.endswith('.csv'):
#                 return pd.read_csv(file_path)
#             elif filename.endswith(('.xls', '.xlsx')):
#                 return pd.read_excel(file_path)
#             elif filename.endswith('.json'):
#                 return pd.read_json(file_path)
#             return None
#         except Exception as e:
#             print(f"Error reading file: {e}")
#             return None

# class ChartFactory:
#     def __init__(self, output_dir="static"):
#         self.output_dir = output_dir

#     def generate_all(self, df: pd.DataFrame):
#         registry = []
#         valid_cols = [c for c in df.columns if 'id' not in c.lower() and 'code' not in c.lower()]
        
#         for col in valid_cols:
#             safe_col = "".join([c if c.isalnum() else "_" for c in col])
            
#             # Categorical
#             if df[col].dtype == 'object' or df[col].nunique() < 15:
#                 if df[col].nunique() > 20: continue
                
#                 # Bar
#                 plt.figure(figsize=(10, 6))
#                 df[col].value_counts().head(10).plot(kind='bar', color='#1e88e5')
#                 plt.title(f"Distribution: {col}")
#                 plt.tight_layout()
#                 path = f"{self.output_dir}/bar_{safe_col}.png"
#                 plt.savefig(path)
#                 plt.close()
#                 registry.append({"id": f"bar_{safe_col}", "col": col, "type": "Bar Chart", "path": path})

#             # Numerical
#             elif pd.api.types.is_numeric_dtype(df[col]):
#                 plt.figure(figsize=(10, 6))
#                 sns.histplot(df[col], kde=True, color='#43a047')
#                 plt.title(f"Distribution: {col}")
#                 plt.tight_layout()
#                 path = f"{self.output_dir}/hist_{safe_col}.png"
#                 plt.savefig(path)
#                 plt.close()
#                 registry.append({"id": f"hist_{safe_col}", "col": col, "type": "Histogram", "path": path})

#         return registry

#     def generate_correlation_matrix(self, df: pd.DataFrame):
#         df_encoded = df.select_dtypes(include=[np.number]).copy()
#         cat_cols = [c for c in df.columns if df[c].dtype == 'object' and df[c].nunique() < 10]
#         if cat_cols:
#             df_dummies = pd.get_dummies(df[cat_cols], drop_first=True)
#             df_encoded = pd.concat([df_encoded, df_dummies], axis=1)
        
#         if len(df_encoded.columns) > 1:
#             plt.figure(figsize=(12, 10))
#             sns.heatmap(df_encoded.corr(), cmap='RdBu', center=0, annot=False)
#             plt.title("Correlation Matrix")
#             plt.tight_layout()
#             path = f"{self.output_dir}/heatmap.png"
#             plt.savefig(path)
#             plt.close()
#             return path, df_encoded.corr().to_string()
#         return None, "No correlation data."

# class PDFReport(FPDF):
#     def header(self):
#         # FIX 1: Only show header on Page 1
#         if self.page_no() == 1:
#             self.set_font('Arial', 'B', 24)
#             self.set_text_color(33, 150, 243)
#             self.cell(0, 10, 'Strategic AI Report', 0, 1, 'C')
#             self.ln(10) # Add space after header
#         else:
#             self.set_y(10) # Reset Y to top margin

#     def write_html_bold(self, text):
#         self.set_font('Arial', '', 11)
#         self.set_text_color(0, 0, 0)
#         parts = text.split('**')
#         for i, part in enumerate(parts):
#             if i % 2 == 1:
#                 self.set_font('Arial', 'B', 11)
#                 self.write(6, part)
#             else:
#                 self.set_font('Arial', '', 11)
#                 self.write(6, part)
#         self.ln(8)

# # --- ROUTES ---

# @app.post("/analyze")
# async def analyze_data(file: UploadFile = File(...)):
#     # 1. FLUSH OLD FILES
#     cleanup_static_folder()
    
#     # 2. SAVE NEW FILE
#     file_location = f"static/{file.filename}"
#     with open(file_location, "wb+") as file_object:
#         file_object.write(file.file.read())
    
#     # 3. INGEST
#     ingestor = UniversalIngestor()
#     df = ingestor.process(file_location, file.filename)
#     if df is None: raise HTTPException(status_code=400, detail="Parse Error")

#     # 4. GENERATE CHARTS
#     factory = ChartFactory()
#     all_charts = factory.generate_all(df)
#     heatmap_path, corr_str = factory.generate_correlation_matrix(df)
    
#     # 5. LLM CALL 1: SELECTION
#     charts_meta = [{"id": c['id'], "col": c['col']} for c in all_charts]
#     prompt_select = f"""
#     Context: Strategic Data Analyst.
#     Correlations: {corr_str[:2000]}...
#     Available Charts: {json.dumps(charts_meta)}
    
#     Task: Select top 4-6 chart IDs that show the most important insights.
#     Output: JSON Array of IDs. Example: ["bar_country", "hist_age"]
#     """
#     try:
#         res = llm.invoke(prompt_select).content
#         selected_ids = json.loads(res.replace("```json", "").replace("```", "").strip())
#     except:
#         selected_ids = [c['id'] for c in all_charts[:4]]

#     shortlisted = [c for c in all_charts if c['id'] in selected_ids]
#     if heatmap_path:
#         shortlisted.insert(0, {"id": "heatmap", "path": heatmap_path})

#     # 6. LLM CALL 2: REPORT
#     prompt_report = f"""
#     Write a Strategic Report.
#     Use these charts: {[c['id'] for c in shortlisted]}
#     Correlations: {corr_str[:1000]}...
    
#     Structure (JSON):
#     [
#       {{ "title": "Executive Summary", "content": "...", "chart_id": null }},
#       {{ "title": "Insight 1", "content": "...", "chart_id": "{shortlisted[0]['id']}" }}
#     ]
#     Use **bold** for impact.
#     """
#     try:
#         res = llm.invoke(prompt_report).content
#         report_data = json.loads(res.replace("```json", "").replace("```", "").strip())
#     except:
#         report_data = [{"title": "Analysis", "content": "Analysis generated.", "chart_id": None}]

#     # 7. GENERATE PDF (With FIXED Page Logic)
#     pdf = PDFReport()
#     pdf.set_auto_page_break(auto=True, margin=15)
#     pdf.add_page()
    
#     for section in report_data:
#         # --- LOOKAHEAD LOGIC START ---
#         # Calculate how much vertical space we need for this section
#         # 1. Has Chart? -> Needs approx 110mm (Image + Title + Buffer)
#         # 2. No Chart?  -> Needs approx 40mm (Title + Text Buffer)
        
#         has_chart = section.get('chart_id') is not None
#         current_y = pdf.get_y()
        
#         # Threshold: If current Y > threshold, force new page
#         # A4 Page height is ~297mm. Bottom margin is 15.
#         threshold = 180 if has_chart else 240

#         if current_y > threshold:
#             pdf.add_page()
#         # --- LOOKAHEAD LOGIC END ---

#         # Now print Heading (It will be safe on current page or top of new page)
#         pdf.set_font("Arial", 'B', 14)
#         pdf.set_text_color(33, 150, 243)
#         pdf.cell(0, 10, section['title'], ln=True)
        
#         # Print Chart
#         cid = section.get('chart_id')
#         if cid:
#             chart = next((c for c in shortlisted if c['id'] == cid), None)
#             if chart: 
#                 pdf.image(chart['path'], x=15, w=170)
#                 pdf.ln(5)
            
#         # Print Content
#         if section.get('content'):
#             pdf.write_html_bold(section['content'])
#             pdf.ln(5)
            
#     pdf.output("static/report.pdf")

#     # 8. PREPARE RESPONSE FOR FRONTEND
#     chart_urls = [f"http://localhost:8000/{c['path']}" for c in shortlisted]

#     return {
#         "status": "success",
#         "insight": "Strategic Report Ready. See visualizations on the right.",
#         "charts": chart_urls
#     }

# @app.get("/download/pdf")
# def download_pdf():
#     return FileResponse("static/report.pdf", media_type='application/pdf', filename="Strategic_Report.pdf")

# if __name__ == "__main__":
#     import uvicorn
#     uvicorn.run(app, host="0.0.0.0", port=8000)
