# Bangladesh district boundaries

`districts.geojson` contains 64 simplified Bangladesh ADM2 (district) polygons from geoBoundaries release `9469f09`, represented for 2020. Metadata reports the source as Bangladesh Bureau of Statistics (BBS), OCHA ROAP, with a CC BY 3.0 IGO license. Attribution: geoBoundaries, Bangladesh Bureau of Statistics, and OCHA ROAP. Source: https://www.geoboundaries.org/api/current/gbOpen/BGD/ADM2/ . The dataset is bundled for offline boundary display; request pins use database district centers.

The seed command derives stable district display centers from each polygon's bounding box. These are approximate markers, not survey-quality centroids. Bengali names and divisions are not included in this source and must be reviewed/populated from an authoritative local gazetteer before production.
