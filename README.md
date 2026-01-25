# 🌳 Forester – Tree Segmentation and Forest Analysis Application

**Forester** is an ML desktop application designed for automatic forest analysis based on multispectral aerial photos. Trees are detected by a **Mask R-CNN** model. The system also calculates the **NDVI** vegetation index to show tree health.  
The app can be built from this repository or downloaded as a ready-to-use executable file (`.exe` / `.app`).  
[Ready to use app](#downloading-the-application)

---

## Features

- Automatic detection of trees using a deep learning model  
- NDVI computation for assessing vegetation health  
- Interactive visualizations  
- Detailed statistics for each tree  
- Generation of PDF reports  

---

## System Requirements

Supported operating systems:
- **Windows**: version 10 or newer  
- **macOS**: version 12 or newer  

### For development

- **Python** 3.11.7 (recommended)

### Input Data

- File format: `.tif` or `.tiff` multispectral orthophotomap  
- Recommended size: up to **3 GB**  
- Required spectral bands (in order):
  - Blue  
  - Green  
  - Red  
  - Red Edge  
  - NIR  
  - LWIR  
  - Height  

---
## Downloading the Application

You can download the ready-to-use executable files from the links below:

- **Windows version**:  
https://drive.google.com/file/d/1hhT_2TVl8NTObbKXTTAL9_3qo4RBB1ZU/view?usp=sharing

- **macOS version**:  
https://drive.google.com/file/d/1zaYcbxxO7VF-g_c4iRrQidnhulQfDOYm/view?usp=share_link
---

## Model File Preparation

The model file is not included in the GitHub repository and must be added manually if you are willing to build the app yourself. 

- Download the model file from:  
  https://drive.google.com/file/d/1ksffDmXnasBT-0AzxTRKR2iT_osBSXyf/view?usp=sharing
- Place the downloaded `.pt` file in the following directory:
  `pp/modules/model/model.pt`

---

## Building the App

1. Open a terminal session in the root directory of the project.
2. Install required packages:
  `pip install -r requirements.txt`
3. Build the executable file:
`pyinstaller Forester.spec`  
(This process may take a while.)
4. The output executable file will be created in the `dist/` directory.

---

## Usage

1. **Launch the application**  
- Run `Forester.exe` (Windows) or `Forester.app` (macOS).
![Application start](img/app_start.png)

2. **Import data**  
- Click **Import data** in the left panel.
- Select the input file.
- Choose an output directory for analysis results.

3. **Explore the input image**  
- Use zoom controls and navigation buttons.
- Switch between RGB and NDVI visualization modes.

4. **Run analysis**  
- Click **Run analysis** to start tree detection and NDVI computation.
- Processing time may vary depending on file size.
![Application analysis](img/app_analysed.jpg)

5. **View results**  
- Detected trees are displayed on the map.
- Open the results window to view:
  - Total analyzed area  
  - Number of detected trees  
  - Tree density  
  - Per-tree statistics (ID, coordinates, crown area, average NDVI)
![Application selected](img/app_selected_trees.jpg)

6. **Export report**  
- Click **Export report** to generate a PDF report and save all outputs.

7. **Start a new analysis**  
- Click **New analysis** to reset the workspace and load a new dataset.



