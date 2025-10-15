# 🌞 Perez GHI Estimation

## 📘 Project Overview
This repository implements the **semi-empirical Perez model** to estimate Global Horizontal Irradiance (GHI) using satellite-based pixel values, solar geometry, and atmospheric turbidity data.

### Main Features
- Preprocessing and synchronization of satellite and ground-based datasets.  
- Calculation of **CC (Cosine-Corrected count actual satellite pixel value )**, **CI (Cloud Index)**, and **GHIc (Clear-Sky Irradiance)**.  
- GHI estimation via Perez’s semi-empirical method.  
- Validation with observed irradiance data and computation of evaluation metrics.  
- Example scripts and dummy datasets for testing the workflow.

---

## ⚙️ How to Run

### 1️⃣ Install Dependencies
Use the provided requirements.txt file:
```bash
pip install -r requirements.txt
```

### 2️⃣ Prepare Input Data
Place your dataset files inside the `data/` folder. Required files include:
- `DUMMY_5_Stasiun_Elev.xlsx`
- `DUMMY_AERONET_LinkeTurbidity.xlsx`
- `DUMMY_pixel_values_ALLSTATIONS_2022.xlsx`
- `DUMMY_Sr_INDRAMAYU2.xlsx`

Update the file paths in `src/semi_empiris_perez.py` to match your directory structure.

### 3️⃣ Run the Script
```bash
python source_code/semi_empiris_perez.py
```

---

## 📊 Outputs
Results include scatter plots and correlation visualizations between estimated and observed GHI values.
Example images are stored in the examples/ folder. The script produces:
- Hourly GHI estimates for each station.  
- Evaluation metrics (RMSE, rRMSE, MBE, rMBE, and R²).  
- Scatter plots comparing estimated vs observed GHI.  

---

## 🧠 Notes
- Modify file paths and variable names directly in semi_empiris_perez.py as needed.
- All timestamps must correspond to the local time zone of each respective region.  
- Ensure data alignment between satellite and observation datasets.  
- Model is designed for hourly temporal resolution and adaptable for multi-station processing.  

---

## 👤 Author
**Rifdah Octavi Azzahra**  
Developed as part of a geospatial and solar radiation modeling project using Python.

📚 Citation
If you use this project in your research or publication, please cite it as:
Azzahra, R. O. (2025). Perez GHI Estimation: Semi-Empirical Modeling for Solar Radiation Analysis. Universitas Indonesia.
