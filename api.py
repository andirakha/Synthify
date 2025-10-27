import os
import yaml
import tempfile
import uvicorn
import pandas as pd
import google.generativeai as genai
from dotenv import load_dotenv

# FastAPI
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware

# --- Impor Fungsi dari engine_src ---
# Kita mengimpor fungsi-fungsi spesifik yang telah kita refactor
from engine_src.parse import detect_metadata
from engine_src.constrain import (
    build_gen_prompt, 
    build_summary_prompt, 
    clean_ai_response
)
from engine_src.train import train_model
from engine_src.generate import generate_data
# --------------------------------------

# --- Konfigurasi Awal ---
load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    print("❌ Peringatan: GOOGLE_API_KEY tidak ditemukan. Endpoint AI akan gagal.")
else:
    genai.configure(api_key=api_key)

# --- Inisialisasi Aplikasi FastAPI ---
app = FastAPI(
    title="Synthify API (Modular)",
    description="API yang memanggil modul engine_src untuk sintesis data."
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"status": "Synthify API (Modular) is running."}

@app.post("/generate-synthetic-data/")
async def generate_synthetic_data(
    n_rows: int = Form(...), 
    prompt: str = Form(""), 
    file: UploadFile = File(...)
):
    """
    Endpoint utama yang mengorkestrasi alur kerja engine_src.
    """
    
    try:
        model = genai.GenerativeModel('gemini-2.5-flash')
        safety_settings={
            'HATE_SPEECH': 'BLOCK_NONE', 'HARASSMENT': 'BLOCK_NONE',
            'SEXUALLY_EXPLICIT': 'BLOCK_NONE', 'DANGEROUS_CONTENT': 'BLOCK_NONE',
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Gagal memuat model Gen AI: {e}")

    temp_filepath = None
    human_summary = "Tidak ada constraint yang diberikan. Data dibuat berdasarkan model standar."
    constraints_list = None
    
    try:
        # 1. TANGANI FILE UPLOAD (Sama seperti sebelumnya)
        with tempfile.NamedTemporaryFile(delete=False, suffix=".csv") as temp_file:
            content = await file.read()
            temp_file.write(content)
            temp_filepath = temp_file.name

        # -------------------------------------------------
        # 2. PANGGIL engine_src.parse
        # -------------------------------------------------
        print("Mulai Fase 1: Memanggil engine_src.parse...")
        # Fungsi ini sekarang mengembalikan metadata object dan config string
        metadata, base_config_str = detect_metadata(temp_filepath)
        
        # -------------------------------------------------
        # 3. PANGGIL engine_src.constrain (Helper AI)
        # -------------------------------------------------
        if prompt:
            print("Mulai Fase 2: Memanggil engine_src.constrain (Helpers)...")
            
            # --- PANGGILAN AI KE-1: Teks -> YAML ---
            prompt_1 = build_gen_prompt(base_config_str, prompt)
            response_1 = await model.generate_content_async(prompt_1)
            
            if not response_1.parts:
                reason = response_1.prompt_feedback.block_reason if response_1.prompt_feedback else "Tidak diketahui"
                raise HTTPException(status_code=400, detail=f"Permintaan (Call 1) diblokir oleh AI. Alasan: {reason}")

            ai_yaml_str = clean_ai_response(response_1.text)
            new_constraints_dict = yaml.safe_load(ai_yaml_str)
            constraints_list = new_constraints_dict.get('constraints')
            
            # --- PANGGILAN AI KE-2: YAML -> Teks Rangkuman ---
            print("Mulai Fase 2.5: Memanggil engine_src.constrain (Helpers)...")
            constraints_only_str = yaml.dump(new_constraints_dict, sort_keys=False)
            prompt_2 = build_summary_prompt(constraints_only_str)
            response_2 = await model.generate_content_async(prompt_2)
            
            if response_2.parts:
                human_summary = response_2.text.strip()
            else:
                human_summary = "Gagal membuat rangkuman, namun constraint tetap diterapkan."

        # -------------------------------------------------
        # 4. PANGGIL engine_src.train
        # -------------------------------------------------
        print("Mulai Fase 3: Memanggil engine_src.train...")
        data = pd.read_csv(temp_filepath)
        
        # Fungsi ini sekarang menerima argumen dan mengembalikan synthesizer
        synthesizer = train_model(data, metadata, constraints_list)
        print("-> Training Selesai.")

        # -------------------------------------------------
        # 5. PANGGIL engine_src.generate
        # -------------------------------------------------
        print(f"Mulai Fase 4: Memanggil engine_src.generate...")
        
        # Fungsi ini sekarang menerima synthesizer dan mengembalikan DataFrame
        synthetic_data = generate_data(synthesizer, n_rows)
        csv_output = synthetic_data.to_csv(index=False)
        print("-> Generate Selesai.")

        # 6. KEMBALIKAN JSON (Sama seperti sebelumnya)
        return {
            "summary": human_summary,
            "csv_data": csv_output
        }

    except Exception as e:
        print(f"Terjadi Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    
    finally:
        # 7. BERSIHKAN FILE SEMENTARA
        if temp_filepath and os.path.exists(temp_filepath):
            os.remove(temp_filepath)
            print(f"File sementara {temp_filepath} dihapus.")

# --- Untuk Menjalankan Server ---
if __name__ == "__main__":
    print("Menjalankan server FastAPI di http://127.0.0.1:8000")
    uvicorn.run(app, host="127.0.0.1", port=8000)