## get start

* setup
  ```bash
  python3 -m venv env
  source env/bin/activate
  pip install geopandas
  pip install rtree
  ```
* download `Florida_Shoreline_(1_to_12%2C000_Scale).geojson` from
[Florida Shoreline (1 to 12,000 Scale)](https://hub.arcgis.com/datasets/myfwc::florida-shoreline-1-to-12000-scale/about) and save in `data/` folder
* generate output `data/landfall_output.txt`
  ```bash
  python3 main.py
  ```

## algorithm

original algo:

* for each line of the hurdat2
* make sure start point is not in florida polygons
* and end point is in florida polygons
* then we find a landfall, that is the intersection of the line and one of the polygon of florida

by comparing with builtin landfalls, builtin has 94 landfalls and the original algo found 71 landfalls.
looks the original algo has an issue

* first the start point should not be in any florida polygon
* the end point can be in a polygon or not in any polygon, as long as the line has intersection
  with one of the polygon of florida

after new algo, found 124 landfalls

* SALLY, 2020, 20200916, 1400, 77, 30.7 -87.5 
  1. in fact in alabama, maybe inaccurate florida polygon issue?
  1. move from alabama across florida, since we don't have alabama's polygons, 
    looks it moves from water across florida to water, so resulting the "fake" landfall
* IRMA, 2017, 20170910, 1249, 115, 24.7 -81.5
* IRMA, 2017, 20170910, 1310, 114, 24.7 -81.5
* it is because "20170910 1300 Point POINT (-81.5 24.7) in Florida: False"
* 20170910 1200 Point POINT (-81.5 24.5) in Florida: False
  Intersection found for hurricane IRMA 2017 between POINT (-81.5 24.5) and POINT (-81.5 24.7) at (-81.5, 24.66424859779135)
* 20170910 1300 Point POINT (-81.5 24.7) in Florida: False
  Intersection found for hurricane IRMA 2017 between POINT (-81.5 24.7) and POINT (-81.7 25.6) at (-81.50694112317682, 24.731235054295645)
* looks like "tolerance parameter" approximation issue, the real landfall location is 
  (-81.50694112317682, 24.731235054295645), but got approximated to (-81.5 24.7)
* we can add logic to 
  1. check with previous landfall location, if it is the same, just ignore the current one
  1. also if the new start point is the same as last landfall, just skip it
* after removing duplications, we got 106 landfalls

note

* sometimes more landfalls are generated, such as
```
DENNIS, 2005, 20050710, 1919, 106, 30.3 -87.1   POINT (-86.9 29.9) POINT (-87.1 30.4)
DENNIS, 2005, 20050710, 2004, 97, 30.5 -87.2   POINT (-87.1 30.4) POINT (-87.7 31.5)
```
* comparing with builtin landfall
```
DENNIS, 2005, 20050710, 1930, 105, 30.4 -87.1
```
* it is because the landfall is located in a gulf/bay water, which results in two landfalls

## reference

* [Hurricane Database](https://www.aoml.noaa.gov/hrd/hurdat/Data_Storm.html)
* [NHC Data Archive](https://www.nhc.noaa.gov/data/#hurdat)
* [TIGER/Line Shapefiles](https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.html)
* [Florida Shoreline (1 to 12,000 Scale)](https://hub.arcgis.com/datasets/myfwc::florida-shoreline-1-to-12000-scale/about)
* [Rtree: Spatial indexing for Python](https://rtree.readthedocs.io/en/stable/index.html)
* [documentation of GeoPandas](https://geopandas.org/en/stable/docs.html)
* [Shapely](https://shapely.readthedocs.io/en/stable/)
