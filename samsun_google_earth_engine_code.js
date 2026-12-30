/*
 * SAMSUN — DATA ACQUISITION (Google Earth Engine)
 *
 * Landsat 8/9 Collection 2 Level-2, Tier 1
 *
 * Exports the original band values and QA bands, in the same format as
 * kasim_google_earth_engine_code.md (Ankara and Konya).
 * No scaling, cloud masking or sampling is performed here;
 * see ksm_landsat_preprocessing.ipynb.
 */

var FOLDER = 'LST_Level2_Samsun';
var NODATA = -9999;
var AOI_RADIUS = 12000; // metres
var PATHROW = '175031';

var BANDS = [
  'SR_B2', 'SR_B4', 'SR_B5', 'SR_B6', 'SR_B7',
  'ST_B10', 'QA_PIXEL', 'QA_RADSAT'
];

// Clear summer scenes closest to the Ankara / Konya dates
var DATES = [
  {day: '20240615', sat: 'LC09'},
  {day: '20240802', sat: 'LC09'},
  {day: '20240810', sat: 'LC08'},
  {day: '20250626', sat: 'LC08'},
  {day: '20250720', sat: 'LC09'},
  {day: '20250813', sat: 'LC08'}
];

var aoi = ee.Geometry.Point([36.33, 41.2867]).buffer(AOI_RADIUS);

Map.centerObject(aoi, 11);

DATES.forEach(function(d) {
  var sceneId = 'LANDSAT/' + d.sat + '/C02/T1_L2/' +
    d.sat + '_' + PATHROW + '_' + d.day;
  var scene = ee.Image(sceneId);

  print('samsun_' + d.day, sceneId, scene.get('PROCESSING_LEVEL'));

  // Preview only: true colour
  var rgb = scene.select(['SR_B4', 'SR_B3', 'SR_B2'])
    .multiply(0.0000275).add(-0.2).clip(aoi);
  Map.addLayer(rgb, {min: 0, max: 0.3}, d.day, d.day === '20240810');

  var raw = scene
    .select(BANDS)
    .toInt32()
    .clip(aoi)
    .unmask({value: NODATA, sameFootprint: false});

  var filename = 'samsun_' + d.day + '_level2_raw';

  Export.image.toDrive({
    image: raw,
    description: filename,
    folder: FOLDER,
    fileNamePrefix: filename,
    region: aoi.bounds(1),
    crs: 'EPSG:32637', // UTM zone 37N
    scale: 30,
    fileFormat: 'GeoTIFF',
    maxPixels: 1e9,
    formatOptions: {noData: NODATA}
  });
});
