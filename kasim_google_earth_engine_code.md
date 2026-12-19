
/*
 * URBAN LST — INITIAL DATA ACQUISITION
 *
 * Landsat 8/9 Collection 2 Level-2
 *
 * Exports:
 *   - Original Level-2 band values
 *   - Original QA bands
 *
 * No cloud masking, feature extraction,
 * scaling, or grid sampling is performed.
 */

// =====================================
// 1. SETTINGS
// =====================================

// true:  Only export 10 July 2025
// false: Export all six dates for both cities
var PILOT_ONLY = false;

var FOLDER = 'LST_Level2_Initial';

var NODATA = -9999;

var BANDS = [
  'SR_B2',
  'SR_B4',
  'SR_B5',
  'SR_B6',
  'SR_B7',
  'ST_B10',
  'QA_PIXEL',
  'QA_RADSAT'
];

// =====================================
// 2. STUDY AREAS
// =====================================

var CITIES = [
  {
    name: 'ankara',
    lon: 32.8541,
    lat: 39.9208,
    pathrow: '177032'
  },
  {
    name: 'konya',
    lon: 32.4925,
    lat: 37.8715,
    pathrow: '177034'
  }
];

var AOI_RADIUS = 12000; // metres

// =====================================
// 3. SELECTED ACQUISITION DATES
// =====================================

var DATES = [
  {day: '20240621', sat: 'LC08'},
  {day: '20240731', sat: 'LC09'},
  {day: '20240816', sat: 'LC09'},
  {day: '20250624', sat: 'LC08'},
  {day: '20250710', sat: 'LC08'},
  {day: '20250811', sat: 'LC08'}
];

// =====================================
// 4. EXPORT FUNCTION
// =====================================

function exportScene(city, acquisition) {

  var aoi = ee.Geometry.Point([
    city.lon,
    city.lat
  ]).buffer(AOI_RADIUS);

  // Landsat Earth Engine asset ID
  var sceneId =
    'LANDSAT/' +
    acquisition.sat +
    '/C02/T1_L2/' +
    acquisition.sat + '_' +
    city.pathrow + '_' +
    acquisition.day;

  var scene = ee.Image(sceneId);

  // Verify the selected scene information.
  print(
    city.name + '_' + acquisition.day,
    'Asset:', sceneId,
    'Processing level:',
    scene.get('PROCESSING_LEVEL')
  );

  // Select original stored band values.
  // No reflectance or temperature scaling.
  // No QA cloud filtering.
  var raw = scene
    .select(BANDS)
    .toInt32()
    .clip(aoi)
    .unmask({
      value: NODATA,
      sameFootprint: false
    });

  var filename =
    city.name + '_' +
    acquisition.day + '_level2_raw';

  Export.image.toDrive({
    image: raw,
    description: filename,
    folder: FOLDER,
    fileNamePrefix: filename,

    region: aoi.bounds(1),

    // Common 30 m output grid.
    crs: 'EPSG:32636',
    scale: 30,

    fileFormat: 'GeoTIFF',
    maxPixels: 1e9,

    formatOptions: {
      noData: NODATA
    }
  });
}

// =====================================
// 5. CREATE EXPORT TASKS
// =====================================

DATES.forEach(function(acquisition) {

  if (
    PILOT_ONLY &&
    acquisition.day !== '20250710'
  ) {
    return;
  }

  CITIES.forEach(function(city) {
    exportScene(city, acquisition);
  });

});

print('Export tasks created.');
print('Pilot only:', PILOT_ONLY);
