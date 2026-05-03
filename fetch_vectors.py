"""Pull heliocentric ecliptic vectors for Earth, Jupiter, Io from JPL Horizons."""
from astroquery.jplhorizons import Horizons
import pandas as pd
import numpy as np

EPOCHS = {'start': '2024-09-01', 'stop': '2025-09-01', 'step': '1h'}  # 1 yr around Dec 2024 opp.

# Different center per body: Io relative to Jupiter (avoid heliocentric subtraction)
CENTERS = {'earth': '@10', 'jupiter': '@10', 'io_jc': '500@599'}

def fetch(name, body_id):
    print(f"querying {name} ({body_id}) via {CENTERS[name]}...")
    h = Horizons(id=body_id, location=CENTERS[name], epochs=EPOCHS)
    v = h.vectors(refplane='ecliptic', aberrations='geometric')
    df = pd.DataFrame({
        'jd': np.array(v['datetime_jd']),
        'x': np.array(v['x']),
        'y': np.array(v['y']),
        'z': np.array(v['z']),
    })
    df.to_csv(f'/home/alan/claude/romer_c/{name}_vec.csv', index=False)
    print(f"  {len(df)} rows")
    return df

if __name__ == '__main__':
    fetch('earth', '399')
    fetch('jupiter', '599')
    fetch('io_jc', '501')   # Io jovicentric (relative to Jupiter)
    print("done")
