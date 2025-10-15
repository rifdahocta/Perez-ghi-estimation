# -*- coding: utf-8 -*-
"""
Created on 2025

@author: Rifdah Octavi Azzahra
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pvlib.solarposition import get_solarposition

# === FILE === #
station_list = ['INDRAMAYU2'] #TODOO
file_stasiun = "D:/Geografi/RISET PLN/SemiEmpiris_Oprek/GitHub Semi-Empiric/Data_Dummy/DUMMY_5_Stasiun_Elev.xlsx"  #TODOO
file_turbidity_doy = "D:/Geografi/RISET PLN/SemiEmpiris_Oprek/GitHub Semi-Empiric/Data_Dummy/DUMMY_AERONET_LinkeTurbidity.xlsx"   #TODOO
file_pixel = "D:/Geografi/RISET PLN/SemiEmpiris_Oprek/GitHub Semi-Empiric/Data_Dummy/DUMMY_pixel_values_ALLSTATIONS_2022.xlsx"    #TODOO

# === READ DATA === #
df_stasiun = pd.read_excel(file_stasiun)
df_linke = pd.read_excel(file_turbidity_doy, sheet_name='340_440', usecols=['Linke Turbidity_2'])
df_linke['Datetime_UTC'] = pd.date_range("2022-01-01 00:00", periods=len(df_linke), freq="h", tz="UTC")
df_pixel = pd.read_excel(file_pixel, sheet_name='Sheet1')
df_pixel['Datetime_UTC'] = pd.to_datetime(df_pixel['Datetime_UTC'], utc=True)

# === FUNCTION DEFINITIONS === #
def fnCCp(pixel, AM, dist, alt_angle):
    """
    Calculates the CCp value
    based on satellite pixel data, Air Mass (AM),
    Sun–Earth distance, and solar elevation angle.
    """
    am_effect = 2.283 * alt_angle ** (-0.26) * np.exp(0.004 * alt_angle)
    CCp = pixel * AM * dist / am_effect
    return CCp

def fnCloudIndex_Perez(CCp, UB, LB):
    """
    Calculates the Cloud Index (CI) from the CCp value using upper (UB) and lower (LB) bounds.
    """
    CI = (CCp - LB) / (UB - LB)
    CI = np.clip(CI, 0, 1)
    return CI

def fnGHIc_Perez(alt, TL, AM, SZA):
    """
    Calculates the Clear Sky Irradiance (GHIc) component
    based on the Perez model using inputs of altitude,
    Linke Turbidity (TL), Air Mass (AM), and Solar Zenith Angle (SZA).
    """
    Io = 1367
    cosSZA = np.cos(np.radians(SZA))
    if cosSZA <= 0 or SZA >= 90:
        return 0.0

    cg1p = (0.0000509 * alt + 0.868)
    cg2p = (0.0000392 * alt + 0.0387)
    fh1p = np.exp(-alt / 8000)
    fh2p = np.exp(-alt / 1250)

    a = cg1p * Io * cosSZA
    GHIc = a * np.exp(-cg2p * AM * (fh1p + fh2p * (TL - 1)))
    return GHIc

def fnGHIConversion_Perez(CI, GHIc):
    """
    Converts GHIc to GHI (Perez model)
    using the Cloud Index (CI) and the Ktm correction function.
    """
    Ktm = (2.36 * (CI ** 5)) - (6.2 * (CI ** 4)) + (6.22 * (CI ** 3)) - (2.63 * (CI ** 2)) - (0.58 * CI) + 1
    GHI = Ktm * GHIc * ((0.0001 * Ktm * GHIc) + 0.9)
    return GHI, Ktm

def calculate_errors(Forecast, Actual):
    n = len(Forecast)
    DeltaFA = np.sum(Forecast - Actual)
    MeanActual = np.mean(Actual)
    RMSE = np.sqrt(np.sum((Forecast - Actual) ** 2) / n)
    MBE = DeltaFA / n
    rRMSE = (RMSE / MeanActual) * 100
    rMBE = (MBE / MeanActual) * 100
    SS_res = np.sum((Actual - Forecast)**2)
    SS_tot = np.sum((Actual - MeanActual)**2)
    R_squared = 1 - (SS_res / SS_tot)
    return RMSE, MBE, rRMSE, rMBE, R_squared

# === INISIALISASI OUTPUT === #
all_outputs = []

for station_name in station_list:
    print(f"\n=== Proses Stasiun: {station_name} ===")

    row = df_stasiun[df_stasiun['Stasiun'] == station_name].iloc[0]
    latitude, longitude, altitude = row['Lat'], row['Long'], row['Elevasi']

    data = df_pixel[['Datetime_UTC', station_name]].copy()
    data = data.rename(columns={station_name: 'Pixel'})

    solpos = get_solarposition(data['Datetime_UTC'], latitude, longitude)
    data['SZA'] = solpos['zenith'].values

    data = pd.merge(data, df_linke[['Datetime_UTC', 'Linke Turbidity_2']], on='Datetime_UTC', how='left')
    data = data.rename(columns={'Linke Turbidity_2': 'Linke_Turbidity'})
    data['DOY'] = data['Datetime_UTC'].dt.dayofyear
    data['Sun_Distance'] = (
        1.00011 + 0.034221 * np.cos((2*np.pi)*(data['DOY']-1)/365)
        + 0.00128 * np.sin((2*np.pi)*(data['DOY']-1)/365)
        + 0.000719 * np.cos(2*(2*np.pi)*(data['DOY']-1)/365)
        + 0.000077 * np.sin(2*(2*np.pi)*(data['DOY']-1)/365)
    )

    data = data.dropna(subset=['SZA', 'Pixel', 'Linke_Turbidity', 'Sun_Distance'])
    data = data[data['SZA'] < 80]

    # === CALCULATE CCp USING FUNCTION === #
    SZA = data['SZA']
    pixel = data['Pixel']
    dist = data['Sun_Distance']
    alt_angle = 90 - SZA
    AM = (1 - (altitude / 10000)) / (np.cos(np.radians(SZA)) + 0.50572 * (96.07995 - SZA)**-1.6364)

    data['CCp'] = fnCCp(pixel, AM, dist, alt_angle)

    # === DEFINE UB AND LB BOUNDS === #
    Q1 = np.percentile(data['CCp'], 25)
    Q3 = np.percentile(data['CCp'], 75)
    IQR = Q3 - Q1
    UB = Q3 + 1.5 * IQR
    LB = max(Q1 - 1.5 * IQR, data['CCp'].min())
    print(f"UB: {UB:.2f}, LB: {LB:.2f}")

    # === HOURLY LOOP === #
    result = []
    for idx, row in data.iterrows():
        SZA = row['SZA']
        if SZA < 80:
            ccp = row['CCp']
            CI = fnCloudIndex_Perez(ccp, UB, LB)

            AM = (1 - (altitude / 10000)) / (np.cos(np.radians(SZA)) + 0.50572 * (96.07995 - SZA)**-1.6364)
            TL = row['Linke_Turbidity']
            GHIc = fnGHIc_Perez(altitude, TL, AM, SZA)

            GHI, Ktm = fnGHIConversion_Perez(CI, GHIc)

            result.append({
                'DateTime_UTC': row['Datetime_UTC'],
                'Stasiun': station_name,
                'SZA': SZA,
                'CCp': ccp,
                'CI_Perez': CI,
                'GHI_Perez': GHI,
                'Ktm': Ktm,
                'GHIc': GHIc
            })

    df_output = pd.DataFrame(result)

    # === COMPARE WITH OBSERVATION DATA === #
    file_obs = "D:/Geografi/RISET PLN/SemiEmpiris_Oprek/GitHub Semi-Empiric/Data_Dummy/DUMMY_Sr_INDRAMAYU2.xlsx"  #TODOO
    df_obs = pd.read_excel(file_obs, usecols=['DateTime_UTC', 'Irradiance'])
    df_obs['DateTime_UTC'] = pd.to_datetime(df_obs['DateTime_UTC']).dt.tz_localize(None)
    df_output['DateTime_UTC'] = df_output['DateTime_UTC'].dt.tz_localize(None)
    df_merged = pd.merge(df_output, df_obs, on='DateTime_UTC', how='inner')
    
    # === FILTER === #
    df_merged = df_merged[(df_merged['Irradiance'] > 50) & (df_merged['GHI_Perez'] > 50)]

    Forecast, Actual = df_merged['GHI_Perez'], df_merged['Irradiance']
    RMSE, MBE, rRMSE, rMBE, R_squared = calculate_errors(Forecast, Actual)
    print(f"R²: {R_squared:.4f} | RMSE: {RMSE:.2f} | rRMSE: {rRMSE:.2f}%")

    all_outputs.append(df_output)

    # === SCATTERPLOT === #
    plt.figure(figsize=(10, 7))
    plt.scatter(Actual, Forecast, alpha=0.5, color='b', s=50)
    plt.plot([0, 1500], [0, 1500], 'r--')
    plt.xlim(0, 1500)
    plt.ylim(0, 1200)
    plt.xlabel('Actual GHI (W/m²)', fontsize=15, fontweight='bold')
    plt.ylabel('GHI Model (W/m²)', fontsize=15, fontweight='bold')
    plt.title(f'Scatter Plot of Estimated vs Actual GHI ({station_name})', fontsize=17, fontweight='bold')
    plt.text(300, 1100, f'R² = {R_squared:.4f}', fontsize=16, bbox=dict(facecolor='white', alpha=0.5))
    plt.grid(True)
    plt.tight_layout()
    plt.show()
