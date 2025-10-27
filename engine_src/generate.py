import pandas as pd

def generate_data(synthesizer, n_rows):
    """
    Menghasilkan data sintetis dari model yang sudah dilatih.
    
    Args:
        synthesizer (SingleTablePreset): Objek synthesizer yang sudah dilatih.
        n_rows (int): Jumlah baris yang akan dibuat.
        
    Returns:
        pd.DataFrame: DataFrame data sintetis.
    """
    try:
        synthetic_data = synthesizer.sample(num_rows=n_rows)
        return synthetic_data
        
    except Exception as e:
        print(f"Error di generate.generate_data: {e}")
        raise