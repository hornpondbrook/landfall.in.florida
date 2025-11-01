## setup

python3 -m venv env
source env/bin/activate
pip install geopandas
pip install rtree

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
* IRMA, 2017, 20170910, 1249, 115, 24.7 -81.5
* IRMA, 2017, 20170910, 1310, 114, 24.7 -81.5

## reference

* [Hurricane Database](https://www.aoml.noaa.gov/hrd/hurdat/Data_Storm.html)
* [NHC Data Archive](https://www.nhc.noaa.gov/data/#hurdat)
* [TIGER/Line Shapefiles](https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.html)
* [Florida Shoreline (1 to 12,000 Scale)](https://hub.arcgis.com/datasets/myfwc::florida-shoreline-1-to-12000-scale/about)
* [Rtree: Spatial indexing for Python](https://rtree.readthedocs.io/en/stable/index.html)
* [documentation of GeoPandas](https://geopandas.org/en/stable/docs.html)
* [Shapely](https://shapely.readthedocs.io/en/stable/)
