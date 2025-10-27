import pandas as pd
import yaml
from sdv.metadata import SingleTableMetadata

def detect_metadata(filepath):
    """
    Mendeteksi metadata dari file CSV dan mengembalikannya.
    
    Args:
        filepath (str): Path ke file CSV.
        
    Returns:
        tuple: (metadata_object, config_dict_string)
    """
    try:
        metadata = SingleTableMetadata()
        metadata.detect_from_csv(filepath=filepath)
        
        config_dict = metadata.to_dict()
        config_str = yaml.dump(config_dict, sort_keys=False)
        
        return metadata, config_str
        
    except Exception as e:
        print(f"Error di parse.detect_metadata: {e}")
        raise