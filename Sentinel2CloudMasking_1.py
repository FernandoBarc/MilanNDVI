import os
import re
import pprint

'''
Calculates the Cloud and Dark Obj mask based on the Scene Classification image
of the satellite.

Band    |   Pixel Classified as 
2       |   Dark Area*
3       |   Cloud Shadow
8       |   Clouds Medium Probability
9       |   Clouds High probability
10      |   Cirrus

1. Bands are identified and separeted according to the date and tile they belong
    1.1 Identify throug regex the Tile Id and separte the images.
    1.2 then group the images to the corresponding tile id, keeping th SCL layer
    separeted.
2. Using RASTER CALCULATOR mask is applied multiplying the bands by the 
    logical operation NOT when the value of the SCL band is one of the above
3. Then, all pixels where the value is 0 are discarded to not infere with the 
    calculation of the NDVI and a posteriori comparison between the two dates. 

'''

baseDir = r"C:\Users\barce\Documents\MscGeoinf\2026_EarthObs\Asignment_1\sat_input"
pathOutputClip = os.path.join(baseDir, "output_files", "Clipped")

patternDateGrouping = re.compile(r"\w\d{2}\w{3}_\d{8}\w")
patternSentinelIds = re.compile(r"(?P<tileid>\w\d{2}\w{3})_(?P<date>\d{8})T\d{6}_(?P<bandid>(B02|B03|B04|B08|B8A|B11|B12|SCL)_(10m|20m)_).*tif{1,2}$")
patternSCLLayer = re.compile(r".*_clipped.tif$")
dictMosaicByDate = {}

for root, dirs, files in os.walk(pathOutputClip):
    for name in files:
        boolPatternMatch = re.search(patternSentinelIds, name)
        if boolPatternMatch:
            key = boolPatternMatch.group("tileid")
            if key not in dictMosaicByDate:
                dictMosaicByDate[key] = {"SCL": [], "Bands": []}
            if "SCL" in name and re.match(patternSCLLayer,name):
                dictMosaicByDate[key]["SCL"].append(name)
            elif re.match(patternSCLLayer,name):
                dictMosaicByDate[key]["Bands"].append(name)

pprint.pp(dictMosaicByDate)

pathOutputCloudMask = os.path.join(baseDir, "output_files", "CloudMasked")
os.makedirs(pathOutputCloudMask, exist_ok=True)

pathOutputDarkObjRmv = os.path.join(baseDir, "output_files", "DarkObjRmv")
os.makedirs(pathOutputDarkObjRmv, exist_ok=True)

for key in dictMosaicByDate.keys():
    for BandLayer in dictMosaicByDate[key]["Bands"]:
        bandExprName = BandLayer.replace(".tif", "")
        pathSCLLayer_1 = str(dictMosaicByDate[key]["SCL"][0])
        pathSCLLayer_2 = str(dictMosaicByDate[key]["SCL"][1])
        sclExprName_1  = pathSCLLayer_1.replace(".tif", "")
        sclExprName_2  = pathSCLLayer_2.replace(".tif", "")
        sExpressionSentence = f'"{bandExprName}@1" * (("{sclExprName_1}@1" != 3) AND ("{sclExprName_1}@1" != 8) AND ("{sclExprName_1}@1" != 9) AND ("{sclExprName_1}@1" != 10) AND ("{sclExprName_2}@1" != 3) AND ("{sclExprName_2}@1" != 8) AND ("{sclExprName_2}@1" != 9) AND ("{sclExprName_2}@1" != 10))'        
        print(bandExprName, sclExprName_1, sclExprName_2)
        processing.run("native:rastercalc",
        {
            'LAYERS': [
                os.path.join(pathOutputClip, pathSCLLayer_1),
                os.path.join(pathOutputClip, pathSCLLayer_2),
                os.path.join(pathOutputClip, BandLayer)
            ],
            'EXPRESSION': (
                sExpressionSentence
            ),
            'EXTENT': None,
            'CELL_SIZE': None,
            'CRS': None,
            'OUTPUT': os.path.join(pathOutputCloudMask, f'{bandExprName}_CMsk.tif')
        })
        
        # This part does Dark Obj Removal
        processing.run("grass:r.null", 
        {
            'map':os.path.join(pathOutputCloudMask, f'{bandExprName}_CMsk.tif'),
            'setnull':'0',
            'null':None,
            '-f':False,
            '-i':False,
            '-n':False,
            '-c':False,
            '-r':False,
            'output':os.path.join(pathOutputDarkObjRmv, f'{bandExprName}_CMsk_DrkObjRmv.tif'),
            'GRASS_REGION_PARAMETER':None,
            'GRASS_REGION_CELLSIZE_PARA METER':0,
            'GRASS_RASTER_FORMAT_OPT':'',
            'GRASS_RASTER_FORMAT_META':''
        })