# Cloud Masking
import os
import re

baseDir = r"C:\Users\barce\Documents\MscGeoinf\2026_EarthObs\Asignment_1\sat_input"
pathAOI = r"C:\Users\barce\Documents\MscGeoinf\2026_EarthObs\Asignment_1\input_data\roi_lab1.geojson"
patternSentinelBands = re.compile(r".*_(B02|B03|B04|B08|B8A|B11|B12|SCL)_(10m|20m).jp2$")

listRasterFiles = []
for root, dirs, files in os.walk(baseDir):
   for name in files:
       if re.match(patternSentinelBands, name):
           listRasterFiles.append((root,name))

# Clip all bands to the area of interest
pathOutputClip = os.path.join(baseDir,"output_files","Clipped")
os.makedirs(pathOutputClip, exist_ok =True)

for rasterBand in listRasterFiles:
    processing.run("gdal:cliprasterbymasklayer", 
    {
        'INPUT': os.path.join(rasterBand[0],rasterBand[1]),
        'MASK':pathAOI,
        'SOURCE_CRS':None,
        'TARGET_CRS':None,
        'TARGET_EXTENT':None,
        'NODATA':None,
        'ALPHA_BAND':False,
        'CROP_TO_CUTLINE':True,
        'KEEP_RESOLUTION':False,
        'SET_RESOLUTION':False,
        'X_RESOLUTION':None,
        'Y_RESOLUTION':None,
        'MULTITHREADING':False,
        'OPTIONS':None,
        'DATA_TYPE':0,
        'EXTRA':'',
        'OUTPUT':os.path.join(pathOutputClip,f'{rasterBand[1].replace(".jp2","")}_clipped.tif')
        })