import os
import re
import pprint

baseDir = r"C:\Users\barce\Documents\MscGeoinf\2026_EarthObs\Asignment_1\sat_input"
pathOutputDarkObjRmv = os.path.join(baseDir, "output_files", "DarkObjRmv")

patternDateGrouping = re.compile(r"(?P<tileid>\w\d{2}\w{3})_(?P<date>\d{8})T\d{6}_(?P<bandid>(B02|B03|B04|B08|B8A|B11|B12|SCL)_(10m|20m)_).*tif{1,2}$")
patternRasterLayerId = re.compile(r".*.tif$")
dictMosaicByDate = {}

for root, dirs, files in os.walk(pathOutputDarkObjRmv):
    for name in files:
        boolPatternMatch = re.search(patternDateGrouping, name)
        if boolPatternMatch:
            keyDate = boolPatternMatch.group("date")
            keyBandId = boolPatternMatch.group("bandid")
            if keyDate not in dictMosaicByDate:
                dictMosaicByDate[keyDate] = {}
            if keyBandId not in dictMosaicByDate[keyDate]:
                dictMosaicByDate[keyDate].update({keyBandId:[]})
            dictMosaicByDate[keyDate][keyBandId].append(name)
            
pprint.pp(dictMosaicByDate)
pathOutputMosaic = os.path.join(baseDir, "output_files", "Merged")
os.makedirs(pathOutputMosaic, exist_ok=True)

for keyDate in dictMosaicByDate.keys():
    for keyBandId in dictMosaicByDate[keyDate]:
        Layer2Merge = [os.path.join(pathOutputDarkObjRmv,str(x)) for x in dictMosaicByDate[keyDate][keyBandId]]
        # print(Layer2Merge)
        MosaicFileName = re.sub(r"^T\d{2}\w{3}_","", dictMosaicByDate[keyDate][keyBandId][0].replace(".tif","_Msc.tif"))
        MosaicFilePath = os.path.join(pathOutputMosaic,MosaicFileName)
        print(MosaicFilePath)
        processing.run("gdal:merge",
        {
            'INPUT':Layer2Merge,
            'PCT':False,
            'SEPARATE':False,
            'NODATA_INPUT':None,
            'NODATA_OUTPUT':None,
            'OPTIONS':None,
            'EXTRA':'',
            'DATA_TYPE':4,
            'OUTPUT':MosaicFilePath
        })





