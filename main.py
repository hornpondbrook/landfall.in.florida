from datetime import datetime, timedelta
import geopandas as gpd
from shapely.geometry import Point
from shapely.geometry import LineString
from shapely import unary_union, prepare

# from concurrent.futures import ThreadPoolExecutor
# import multiprocessing as mp

import time

hurdat2_path = "data/hurdat2-1851-2024-040425.txt"
florida_shoreline_path = "data/Florida_Shoreline_(1_to_12%2C000_Scale).geojson"

start_year = 2022

hurricane_list = []
florida_polygons = None
landfall_list = []
spatial_index = None

# def check_point_in_polygon(args):
#     point, polygon = args
#     return point.within(polygon)

# def parallel_check(point, polygons, max_workers=None):
#     if max_workers is None:
#         max_workers = min(mp.cpu_count(), 8)
    
#     with ThreadPoolExecutor(max_workers=max_workers) as executor:
#         args = [(point, polygon) for polygon in polygons]
#         results = executor.map(check_point_in_polygon, args)
#         return any(results)
    
# Using rtree (most practical solution)
def create_spatial_index(polygons):
    import rtree.index
    idx = rtree.index.Index()
    for i, polygon in enumerate(polygons):
        bounds = polygon.bounds  # (min_x, min_y, max_x, max_y)
        idx.insert(i, bounds)
    return idx

def spatial_index_check(point, polygons, spatial_index):
    # Fast bounding box check first
    possible_indices = list(spatial_index.intersection((point.x, point.y, point.x, point.y)))
    
    # Only check actual polygons for candidates
    for i in possible_indices:
        if point.within(polygons[i]):
            return True
    return False
    
class HurricaneData:
  def __init__(self, date, time, status, lat, lon, max_wind_speed):
    self.date = date
    self.time = time
    self.status = status
    self.lat = float(lat[:-1]) if lat[-1] == "N" else -1 * float(lat[:-1])
    self.lon = float(lon[:-1]) if lon[-1] == "E" else -1 * float(lon[:-1])
    self.point = Point(self.lon, self.lat)
    self.max_wind_speed = int(max_wind_speed)
    self.in_florida = None

  def is_hurricane(self):
    return self.status == "HU"
  
  def is_in_state(self, polygons, spatial_index):
    # start_time = time.time()
    if self.in_florida is None:
      # self.in_florida = parallel_check(self.point, polygons)
      # self.in_florida = any(self.point.within(polygon) for polygon in polygons)
      self.in_florida = spatial_index_check(self.point, polygons, spatial_index)
      # self.in_florida = False
      # for polygon in polygons:
      #   if self.point.within(polygon):
      #     self.in_florida = True
      #     break
      # end_time = time.time()
      # print(f"Point-in-polygon test took {end_time - start_time:.6f} seconds.")
    return self.in_florida

  def __str__(self):
    return f"HurricaneData: {self.date} {self.time} {self.status} {self.lat} {self.lon} {self.max_wind_speed}"
  
class HurricaneHeader:
  def __init__(self, name, year, data_list):
    self.name = name
    self.year = year
    self.data_list = data_list

  def __str__(self):
    data_list_str = " ".join(str(data) for data in self.data_list)
    return f"HurricaneHeader: {self.name} {self.year} {data_list_str}"

class Landfall:
  def __init__(self, name, year, date, time, lat, lon, max_wind_speed, start_point, end_point, polygon):
    self.name = name
    self.year = year
    self.date = date
    self.time = time
    self.lat = lat
    self.lon = lon
    self.max_wind_speed = max_wind_speed
    self.start_point = start_point
    self.end_point = end_point
    self.polygon = polygon

  def __str__(self):
    return f"Landfall: {self.name} {self.year} {self.date} {self.time} {self.lat} {self.lon} {self.max_wind_speed} {self.start_point} {self.end_point} "


def get_hurricane_data():
  result = []

  try:
    with open(hurdat2_path, "r") as file:
      current_hurricane_header = None
      for line in file:
        row = line.strip().split(",")
        col1 = row[0].strip()
        if col1.startswith("AL"):
          if current_hurricane_header is not None:
            result.append(current_hurricane_header)
          if int(col1[-4:]) >= start_year:
            current_hurricane_header = HurricaneHeader(row[1].strip(), int(col1[-4:]), [])
          else:
            current_hurricane_header = None
        elif current_hurricane_header is not None:
            current_hurricane_header.data_list.append(HurricaneData(row[0].strip(), row[1].strip(), row[3].strip(), row[4].strip(), row[5].strip(), row[6].strip()))
    
    return result
  except FileNotFoundError:
    print(f"Error: The file '{hurdat2_path}' was not found")
  except Exception as e:
    print(f"Error: {e}")


def get_florida_data():

  try:
    gdf = gpd.read_file(florida_shoreline_path)

    return gdf.geometry
    # prepared_list = [prepare(geom) for geom in gdf.geometry]  # list of PreparedGeometry
    # return prepared_list
  except FileNotFoundError:
    print(f"Error: The file '{florida_shoreline_path}' was not found")
  except Exception as e:
    print(f"Error: {e}")
  
def main():
   
  
  start_time = time.time()
  florida_polygons = get_florida_data()
  end_time = time.time()
  print(f"Loaded Florida shoreline data in {end_time - start_time:.2f} seconds.")
  # for poly in florida_polygons:
  #   print(poly.boundary)
  #   break

  start_time = time.time()
  hurricane_list = get_hurricane_data()
  end_time = time.time()
  print(f"Loaded hurricane data in {end_time - start_time:.2f} seconds.")
  # for hurricane in hurricane_list[-10:]:
  #   print(hurricane)

  spatial_index = create_spatial_index(florida_polygons)

  start_time
  for hurricane in hurricane_list:
    data_list = hurricane.data_list
    for i in range(len(data_list)-1):
      start_point = data_list[i]
      if start_point.is_hurricane() and not start_point.is_in_state(florida_polygons, spatial_index):
        # print(f"{hurricane.name} {hurricane.year} {start_point}")
        end_point = data_list[i+1]
        if end_point.is_in_state(florida_polygons, spatial_index):
          # print(f"{hurricane.name} {hurricane.year} {start_point} - {end_point}")
          line = LineString([start_point.point, end_point.point])
          for polygon in florida_polygons:
            intersection = line.intersection(polygon)
            if not intersection.is_empty:

              print(f"{hurricane.name} {hurricane.year} {start_point} - {end_point} {intersection.geom_type} \n{intersection}")

              intersection_point = None
              if intersection.geom_type == "Point":
                intersection_point = intersection
              elif intersection.geom_type == "MultiPoint":
                intersection_point = list(intersection.geoms)[0]
              elif intersection.geom_type == "LineString":
                intersection_point = list(intersection.coords)[0]
              elif intersection.geom_type == "MultiLineString":
                intersection_point = list(list(intersection.geoms)[0].coords)[0]

              if intersection_point is not None:
                ratio = Point(intersection_point).distance(start_point.point) / line.length
                start_datetime = datetime.strptime(start_point.date + start_point.time, "%Y%m%d%H%M")
                end_datetime = datetime.strptime(end_point.date + end_point.time, "%Y%m%d%H%M")
                total_seconds = (end_datetime - start_datetime).total_seconds()
                start_to_intersection_seconds = ratio * total_seconds
                intersection_datetime = start_datetime + timedelta(seconds=start_to_intersection_seconds)
                intersection_date = intersection_datetime.strftime("%Y%m%d")  
                intersection_time = intersection_datetime.strftime("%H%M")
                intersection_max_wind_speed = round(start_point.max_wind_speed * (1 - ratio) + end_point.max_wind_speed * (ratio))

                landfall = Landfall(
                  hurricane.name, hurricane.year, 
                  intersection_date, intersection_time, 
                  round(intersection_point[1], 1), round(intersection_point[0], 1), 
                  intersection_max_wind_speed, 
                  start_point.point, end_point.point, 
                  polygon)
                
                landfall_list.append(landfall)
              
              print(f"Landfall detected: {landfall}\n")

              break

  end_time = time.time()
  print(f"Processed landfall detection in {end_time - start_time:.2f} seconds.")


if __name__ == "__main__":
  main()