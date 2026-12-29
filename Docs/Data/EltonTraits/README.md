# EltonTraits 1.0 — retained original CC0 data

Wilman, H., Belmaker, J., Simpson, J., de la Rosa, C., Rivadeneira, M. M. & Jetz, W. (2014). EltonTraits 1.0: Species-level foraging attributes of the world's birds and mammals. Ecology 95:2027. Article DOI: https://doi.org/10.1890/13-1917.1

Archived dataset: https://doi.org/10.6084/m9.figshare.3559887.v1
API metadata and original checksums: source.json. Retrieved 29 December 2026.
License returned by the archive: CC0 1.0 — https://creativecommons.org/publicdomain/zero/1.0/

BirdFuncDat.txt, BirdFuncDatSources.txt and metadata.htm are original unchanged archive files. The bird table is decoded as cp1252 by the importer. It has 9,993 valid species records and two non-record rows. Diet proportions are semiquantitative source estimates, not measured seasonal abundance or identification probabilities.

Certainty flags: A reliable diet information; B some uncertainty about proportions; C source unclear or based on a specific congener; D1 genus-derived and D2 family-derived values in the original source. These flags are retained per matched bird in Docs/NatureFoodCoverage20261229.json. The importer adds no new genus/family diet inference.

Run `python3 Scripts/enrich_nature_foods.py` from a full source checkout to rebuild NatureFoods.json and the audit. It retains all curated v6 links and adds only positive broad source categories and separately reviewed specific links. Shared/lumped or ambiguous names are not assigned to multiple modern species. No food record is used to infer a specific host tree or plant.
