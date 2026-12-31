/*
 * DATASET 2: ANKARA AND KONYA, URBAN / RURAL PIXELS, 2021
 *
 * Landsat 8 Collection 2 Level-2, Tier 1. One winter and one summer scene per city.
 * Script for Dataset 2 (Ankara_Konya_urban_rural_L8_2021.csv).
 *
 * Later version than the one behind the CSV in this repository: it also exports
 * group_id and quality-control columns, and its sample size (N_PIXELS) may differ.
 */

// =====================================================================
//   Ankara & Konya | Landsat 8 C2 T1 L2 | Şehir (yoğun yapı) vs Kırsal
//   Kış & Yaz | CSV export + Kalite kontrol raporu
// =====================================================================

// ================= AYARLAR =================
var YEAR = 2021;
var N_PIXELS = 5000;            // şehir/mevsim/arazi başına hedef örnek
var DENSITY_THRESHOLD = 0.7;    // şehir: 300 m çevrede >= %70 yapı
var RURAL_MAX_BUILT   = 0.01;   // kırsal: 1 km çevrede <= %1 yapı
var SHOW_MAP = true;            // yavaşlarsa false yap
var RUN_QC   = true;            // kalite raporu

var CITIES = [
  {name: 'Ankara', id: 0, urbanColor: 'FF0000', ruralColor: '00FF00',
   aoi: ee.Geometry.Rectangle([32.55, 39.80, 33.05, 40.05]),
   ruralInner: 20000, ruralOuter: 40000},
  {name: 'Konya',  id: 1, urbanColor: '00BFFF', ruralColor: 'FFFF00',
   aoi: ee.Geometry.Rectangle([32.35, 37.80, 32.65, 38.00]),
   ruralInner: 15000, ruralOuter: 35000}
];

var SEASONS = [
  {name: 'winter', id: 0, start: YEAR + '-01-01', end: YEAR + '-03-01'},
  {name: 'summer', id: 1, start: YEAR + '-06-01', end: YEAR + '-09-01'}
];
var LANDUSES = [{name: 'urban', id: 0}, {name: 'rural', id: 1}];

// Boş bırakılan tarih otomatik seçilir (şehir üzerinde en az bulutlu gün)
var FIXED_DATES = {
  Ankara: {winter: '2021-02-05', summer: ''},
  Konya:  {winter: '', summer: ''}
};

// ================= SABİTLER =================
var SR_BANDS = ['SR_B1','SR_B2','SR_B3','SR_B4','SR_B5','SR_B6','SR_B7'];
var VARS     = SR_BANDS.concat(['NDVI', 'NDBI', 'LST_C']);
var QC_VARS  = ['ghsl_built', 'flag_built', 'flag_veg', 'flag_sr', 'flag_lst', 'flag_haze'];

var VIS_RGB = {bands: ['SR_B4','SR_B3','SR_B2'], min: 0, max: 0.3};
var VIS_LST = {min: -10, max: 50,
               palette: ['040274','0502ce','30c8e2','86e26f','ffd611','ff0000','910000']};

var WC   = ee.ImageCollection('ESA/WorldCover/v200').first().select('Map');
var GHSL = ee.Image('JRC/GHSL/P2023A/GHS_BUILT_S/2020')
  .select('built_surface').divide(10000).rename('ghsl_built');

// ================= FONKSİYONLAR =================
function maskL8(image) {
  var qa = image.select('QA_PIXEL');
  var mask = qa.bitwiseAnd(1 << 1).eq(0)     // dilated cloud
    .and(qa.bitwiseAnd(1 << 3).eq(0))        // cloud
    .and(qa.bitwiseAnd(1 << 4).eq(0))        // cloud shadow
    .and(qa.bitwiseAnd(1 << 5).eq(0));       // snow
  return image.updateMask(mask).updateMask(image.select('QA_RADSAT').eq(0));
}

function applyScaleFactors(image) {
  var optical = image.select('SR_B.').multiply(0.0000275).add(-0.2);
  var thermal = image.select('ST_B10').multiply(0.00341802).add(149.0);
  return image.addBands(optical, null, true).addBands(thermal, null, true);
}

function denseBuiltMask(aoi) {
  var built = WC.clip(aoi).eq(50);
  var density = built.reduceNeighborhood({
    reducer: ee.Reducer.mean(),
    kernel: ee.Kernel.circle(300, 'meters')
  });
  return density.gte(DENSITY_THRESHOLD).and(built).selfMask();
}

function ruralMask(region) {
  var wc = WC.clip(region);
  var built100 = wc.eq(50)
    .reduceResolution({reducer: ee.Reducer.mean(), maxPixels: 1024})
    .reproject({crs: 'EPSG:32636', scale: 100});
  var builtNear = built100.reduceNeighborhood({
    reducer: ee.Reducer.mean(),
    kernel: ee.Kernel.circle(1000, 'meters')
  });
  // 10 ağaç, 20 çalı, 30 çayır, 40 tarım, 60 çıplak toprak
  var natural = wc.remap([10, 20, 30, 40, 60], [1, 1, 1, 1, 1], 0);
  return builtNear.lte(RURAL_MAX_BUILT).and(natural).selfMask();
}

function dailyMosaics(col) {
  var dates = ee.List(col.aggregate_array('DATE_ACQUIRED')).distinct();
  return ee.ImageCollection.fromImages(dates.map(function (d) {
    var day = col.filter(ee.Filter.eq('DATE_ACQUIRED', d));
    return day.mosaic().set('DATE_ACQUIRED', d);
  }));
}

function badFrac(img, aoi) {
  var qa = img.select('QA_PIXEL');
  var bad = qa.bitwiseAnd(1 << 1).neq(0)
    .or(qa.bitwiseAnd(1 << 3).neq(0))
    .or(qa.bitwiseAnd(1 << 4).neq(0))
    .or(qa.bitwiseAnd(1 << 5).neq(0))
    .unmask(1).rename('bad');
  return bad.reduceRegion({
    reducer: ee.Reducer.mean(), geometry: aoi, scale: 100, maxPixels: 1e9
  }).get('bad');
}

// Değişkenler + kalite bayrakları tek görüntüde
function buildStack(img) {
  var sr   = img.select(SR_BANDS);
  var ndvi = img.normalizedDifference(['SR_B5','SR_B4']).rename('NDVI');
  var ndbi = img.normalizedDifference(['SR_B6','SR_B5']).rename('NDBI');
  var lst  = img.select('ST_B10').subtract(273.15).rename('LST_C');

  var flagSr    = sr.reduce(ee.Reducer.min()).lt(0)
                    .or(sr.reduce(ee.Reducer.max()).gt(1)).rename('flag_sr');
  var flagLst   = lst.lt(-25).or(lst.gt(70)).rename('flag_lst');
  var flagHaze  = img.select('SR_B2').gt(0.2).rename('flag_haze');
  var flagVeg   = ndvi.gt(0.4).rename('flag_veg');
  var flagBuilt = GHSL.gt(0.05).rename('flag_built');

  return sr.addBands([ndvi, ndbi, lst, GHSL,
                      flagBuilt, flagVeg, flagSr, flagLst, flagHaze])
           .addBands(ee.Image.pixelLonLat());
}

function outline(geom, color, width) {
  return ee.Image().byte()
    .paint(ee.FeatureCollection([ee.Feature(geom)]), 1, width)
    .visualize({palette: [color]});
}

// ================= ANA DÖNGÜ =================
var allSamples = [];
var mapLayersTop = [];
var GROUP_NAMES = {};   // group_id -> 'Ankara_winter_urban'
var CHOSEN_DATE = {};   // 'Ankara_winter' -> tarih

CITIES.forEach(function (city) {
  var center = city.aoi.centroid(1);
  var ruralRegion = center.buffer(city.ruralOuter).difference(center.buffer(city.ruralInner), 1);
  var fullRegion  = center.buffer(city.ruralOuter).union(city.aoi, 1);

  var masks = {
    urban: {mask: denseBuiltMask(city.aoi), region: city.aoi},
    rural: {mask: ruralMask(ruralRegion),   region: ruralRegion}
  };

  SEASONS.forEach(function (season) {
    var col = ee.ImageCollection('LANDSAT/LC08/C02/T1_L2')
      .filterBounds(fullRegion)
      .filterDate(season.start, season.end);

    var daily = dailyMosaics(col).map(function (img) {
      return img.set('BAD_FRAC', badFrac(img, city.aoi));
    }).sort('BAD_FRAC');

    var fixed = FIXED_DATES[city.name][season.name];
    var chosen = fixed
      ? ee.Image(daily.filter(ee.Filter.eq('DATE_ACQUIRED', fixed)).first())
      : ee.Image(daily.first());

    var cs = city.name + '_' + season.name;
    CHOSEN_DATE[cs] = chosen.get('DATE_ACQUIRED');

    print(cs + ' | tarih:', chosen.get('DATE_ACQUIRED'),
          'şehir bozuk oran:', chosen.get('BAD_FRAC'),
          'kırsal bozuk oran:', badFrac(chosen, ruralRegion));

    var img   = applyScaleFactors(maskL8(chosen));
    var stack = buildStack(img);

    if (SHOW_MAP) {
      var isSummer = season.name === 'summer';
      Map.addLayer(img.clip(fullRegion), VIS_RGB, cs + ' - RGB', isSummer);
      Map.addLayer(stack.select('LST_C').clip(fullRegion), VIS_LST,
                   cs + ' - Yüzey sıcaklığı (°C)', false, 0.8);
    }

    LANDUSES.forEach(function (lu) {
      var gid = city.id * 4 + season.id * 2 + lu.id;
      GROUP_NAMES[gid] = cs + '_' + lu.name;
      var m = masks[lu.name];

      var fc = stack.updateMask(m.mask).sample({
        region: m.region, scale: 30, projection: 'EPSG:32636',
        numPixels: N_PIXELS, seed: 42, tileScale: 8, geometries: false
      }).map(function (f) {
        return f.set({
          city: city.name, city_id: city.id,
          season: season.name, season_id: season.id,
          landuse: lu.name, landuse_id: lu.id,
          group_id: gid,
          date: chosen.get('DATE_ACQUIRED')
        });
      });
      allSamples.push(fc);
    });
  });

  if (SHOW_MAP) {
    mapLayersTop.push(function () {
      Map.addLayer(masks.urban.mask, {palette: [city.urbanColor]}, city.name + ' - Yoğun yapılaşma', true, 0.7);
      Map.addLayer(masks.rural.mask, {palette: [city.ruralColor]}, city.name + ' - Kırsal (yerleşimsiz)', true, 0.5);
      Map.addLayer(outline(city.aoi, city.urbanColor, 3), {}, city.name + ' - Şehir sınırı');
      Map.addLayer(outline(ruralRegion, 'FFFFFF', 2), {}, city.name + ' - Kırsal halka');
    });
  }
});

var merged = ee.FeatureCollection(allSamples).flatten();

// ================= HARİTA + LEJANT =================
if (SHOW_MAP) {
  Map.setOptions('HYBRID');
  mapLayersTop.forEach(function (fn) { fn(); });
  Map.centerObject(CITIES[0].aoi, 9);

  var legend = ui.Panel({style: {position: 'bottom-left', padding: '8px 12px'}});
  legend.add(ui.Label('Lejant', {fontWeight: 'bold', fontSize: '14px'}));
  var legendRow = function (color, text) {
    return ui.Panel([
      ui.Label('', {backgroundColor: '#' + color, padding: '8px', margin: '0 6px 4px 0'}),
      ui.Label(text, {margin: '0 0 4px 0'})
    ], ui.Panel.Layout.Flow('horizontal'));
  };
  CITIES.forEach(function (c) {
    legend.add(legendRow(c.urbanColor, c.name + ' - yoğun yapılaşma'));
    legend.add(legendRow(c.ruralColor, c.name + ' - kırsal (yerleşimsiz)'));
  });
  legend.add(legendRow('FFFFFF', 'Kırsal halka sınırı'));
  Map.add(legend);
}

// ================= KALİTE KONTROL =================
if (RUN_QC) {
  var MEAN_COLS = ['NDVI', 'NDBI', 'LST_C'].concat(QC_VARS);
  // indeksler: 0 NDVI, 1 NDBI, 2 LST, 3 ghsl, 4 built, 5 veg, 6 sr, 7 lst, 8 haze

  // Geçiş 1: tüm grupların ortalamaları
  var meanGroups = ee.List(merged.reduceColumns({
    selectors: MEAN_COLS.concat(['group_id']),
    reducer: ee.Reducer.mean().repeat(MEAN_COLS.length)
      .group({groupField: MEAN_COLS.length, groupName: 'g'})
  }).get('groups'));

  // Geçiş 2: satır sayısı + LST standart sapma
  var lstGroups = ee.List(merged.reduceColumns({
    selectors: ['LST_C', 'group_id'],
    reducer: ee.Reducer.count()
      .combine({reducer2: ee.Reducer.stdDev(), sharedInputs: true})
      .group({groupField: 1, groupName: 'g'})
  }).get('groups'));

  var gKey = function (d) {
    return ee.Number(ee.Dictionary(d).get('g')).toInt().format('%d');
  };
  var meanDict = ee.Dictionary.fromLists(
    meanGroups.map(gKey),
    meanGroups.map(function (d) { return ee.Dictionary(d).get('mean'); }));
  var lstDict = ee.Dictionary.fromLists(lstGroups.map(gKey), lstGroups);

  var EMPTY_MEAN = ee.List.repeat(0, MEAN_COLS.length);
  var EMPTY_LST  = ee.Dictionary({count: 0, stdDev: 0});
  var f3  = function (x) { return ee.Number(x).format('%.3f'); };
  var f1  = function (x) { return ee.Number(x).format('%.1f'); };
  var pct = function (x) { return ee.Number(x).multiply(100).format('%.1f').cat('%'); };

  var lines = [];
  Object.keys(GROUP_NAMES).forEach(function (gid) {
    var name = GROUP_NAMES[gid];
    var cs   = name.split('_').slice(0, 2).join('_');
    var m = ee.List(meanDict.get(String(gid), EMPTY_MEAN));
    var s = ee.Dictionary(lstDict.get(String(gid), EMPTY_LST));

    lines.push(ee.String(name)
      .cat(' | n=').cat(ee.Number(s.get('count')).format('%d'))
      .cat(' | tarih=').cat(ee.String(CHOSEN_DATE[cs]))
      .cat(' | NDVI=').cat(f3(m.get(0)))
      .cat(' | NDBI=').cat(f3(m.get(1)))
      .cat(' | LST=').cat(f1(m.get(2))).cat('±').cat(f1(s.get('stdDev')))
      .cat(' | GHSL_bina=').cat(f3(m.get(3)))
      .cat(' | binaVar%=').cat(pct(m.get(4)))
      .cat(' | bitki%=').cat(pct(m.get(5)))
      .cat(' | SRhata%=').cat(pct(m.get(6)))
      .cat(' | LSTuc%=').cat(pct(m.get(7)))
      .cat(' | pus%=').cat(pct(m.get(8))));
  });

  // Şehir - kırsal sıcaklık farkı
  CITIES.forEach(function (c) {
    SEASONS.forEach(function (s) {
      var u = String(c.id * 4 + s.id * 2 + 0);
      var r = String(c.id * 4 + s.id * 2 + 1);
      var diff = ee.Number(ee.List(meanDict.get(u, EMPTY_MEAN)).get(2))
        .subtract(ee.Number(ee.List(meanDict.get(r, EMPTY_MEAN)).get(2)));
      lines.push(ee.String(c.name + '_' + s.name + ' | LST(şehir - kırsal) = ')
        .cat(f1(diff)).cat(' °C'));
    });
  });

  var report = ee.List(lines);
  print('===== QC RAPORU (bunu kopyala) =====');
  print(report.join('\n'));

  // Console zaman aşımına uğrarsa: Tasks -> QC_raporu
  Export.table.toDrive({
    collection: ee.FeatureCollection(report.map(function (l) {
      return ee.Feature(null, {rapor: l});
    })),
    description: 'QC_raporu_' + YEAR,
    folder: 'GEE_exports',
    fileFormat: 'CSV'
  });
}

// ================= VERİ CSV EXPORT =================
Export.table.toDrive({
  collection: merged,
  description: 'Ankara_Konya_urban_rural_L8_' + YEAR,
  folder: 'GEE_exports',
  fileFormat: 'CSV',
  selectors: ['city', 'city_id', 'season', 'season_id', 'landuse', 'landuse_id',
              'group_id', 'date', 'longitude', 'latitude'].concat(VARS).concat(QC_VARS)
});
