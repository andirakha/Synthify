import pandas as pd
from sdv.lite import SingleTablePreset

def train_model(data, metadata, constraints_list):
    """
    Melatih model SDV dan mengembalikannya.
    
    Args:
        data (pd.DataFrame): DataFrame data training.
        metadata (SingleTableMetadata): Objek metadata.
        constraints_list (list): Daftar dictionary constraints.
        
    Returns:
        SingleTablePreset: Objek synthesizer yang sudah dilatih.
    """
    try:
        synthesizer = SingleTablePreset(
            metadata=metadata,
            name='FAST_ML'
        )
        
        if constraints_list:
            synthesizer._synthesizer.add_constraints(constraints=constraints_list)
            print(f"-> [train.py] Menerapkan {len(constraints_list)} constraint.")
        
        synthesizer.fit(data=data)
        return synthesizer
        
    except Exception as e:
        print(f"Error di train.train_model: {e}")
        raise