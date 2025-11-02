from datetime import datetime, timedelta
import time

import geopandas as gpd
from shapely.geometry import Point
from shapely.geometry import LineString
from rtree import index

hurdat2_path = "data/hurdat2-1851-2024-040425.txt"
florida_shoreline_path = "data/Florida_Shoreline_(1_to_12%2C000_Scale).geojson"
landfall_output_path = "data/landfall_output.txt"
builtin_landfall_output_path = "data/builtin_landfall_output.txt"

start_year = 1900
end_year = 2025
spatial_index = None

def create_spatial_index(polygons):
    idx = index.Index()
    for i, polygon in enumerate(polygons):
        bounds = polygon.bounds
        idx.insert(i, bounds)
    return idx

def spatial_index_check(point, polygons, spatial_index):
    # Fast bounding box check first
    possible_indices = list(spatial_index.intersection((point.x, point.y, point.x, point.y)))
    
    # Only check actual polygons for candidates
    for i in possible_indices:
        # if point.within(polygons[i]):
        if polygons[i].contains(point):
            return (True, polygons[i])
    return (False, None)

def spatial_index_check_line(line, polygons, spatial_index):
    # Fast bounding box check first
    possible_indices = list(spatial_index.intersection(line.bounds))
    
    # Only check actual polygons for candidates
    for i in possible_indices:
        if line.intersects(polygons[i]):
            return (True, polygons[i])
    return (False, None)

class HurricaneData:
  def __init__(self, date, time, rid, status, lat, lon, max_wind_speed):
    self.date = date
    self.time = time
    self.rid = rid
    self.status = status
    self.lat = float(lat[:-1]) if lat[-1] == "N" else -1 * float(lat[:-1])
    self.lon = float(lon[:-1]) if lon[-1] == "E" else -1 * float(lon[:-1])
    self.point = Point(self.lon, self.lat)
    self.max_wind_speed = int(max_wind_speed)
    self.in_florida = (False, None)

  def is_hurricane(self):
    return self.status == "HU"
  
  def is_in_state(self, polygons, spatial_index):
    if self.in_florida[0] is False:
      # self.in_florida = any(self.point.within(polygon) for polygon in polygons)
      self.in_florida = spatial_index_check(self.point, polygons, spatial_index)
      # print(f"{self.date} {self.time} Point {self.point} in Florida: {self.in_florida[0]}")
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
    return f"{self.name}, {self.year}, {self.date}, {self.time}, {self.max_wind_speed}, {self.lat} {self.lon}   {self.start_point} {self.end_point}"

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
          if int(col1[-4:]) >= start_year and int(col1[-4:]) < end_year:
            current_hurricane_header = HurricaneHeader(row[1].strip(), int(col1[-4:]), [])
          else:
            current_hurricane_header = None
        elif current_hurricane_header is not None:
            current_hurricane_header.data_list.append(HurricaneData(row[0].strip(), row[1].strip(), row[2].strip(), row[3].strip(), row[4].strip(), row[5].strip(), row[6].strip()))
    
    return result
  except FileNotFoundError:
    print(f"Error: The file '{hurdat2_path}' was not found")
  except Exception as e:
    print(f"Error: {e}")

def get_florida_data():

  try:
    gdf = gpd.read_file(florida_shoreline_path)
    return gdf.geometry
  except FileNotFoundError:
    print(f"Error: The file '{florida_shoreline_path}' was not found")
  except Exception as e:
    print(f"Error: {e}")
  
def get_landfall(hurricane, start_point, end_point, polygon):
    line = LineString([start_point.point, end_point.point])
    intersection = line.intersection(polygon)
    
    if not intersection.is_empty:
      intersection_point = None
      if intersection.geom_type == "Point":
        intersection_point = intersection
      elif intersection.geom_type == "MultiPoint":
        intersection_point = list(intersection.geoms)[0]
      elif intersection.geom_type == "LineString":
        intersection_point = list(intersection.coords)[0]
      elif intersection.geom_type == "MultiLineString":
        intersection_point = list(list(intersection.geoms)[0].coords)[0]

      # print(f"Intersection found for hurricane {hurricane.name} {hurricane.year} between {start_point.point} and {end_point.point} at {intersection_point}")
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

        return Landfall(
          hurricane.name, hurricane.year, 
          intersection_date, intersection_time, 
          round(intersection_point[1], 1), round(intersection_point[0], 1), 
          intersection_max_wind_speed, 
          start_point.point, end_point.point, 
          polygon)
      
    return None

def get_landfall_data(florida_polygons, hurricane_list, spatial_index):
  landfall_list = []

  for hurricane in hurricane_list:
    data_list = hurricane.data_list
    for i in range(len(data_list)-1):
      start_point = data_list[i]
      if start_point.is_hurricane() and not start_point.is_in_state(florida_polygons, spatial_index)[0]:
        end_point = data_list[i+1]
        end_point_in_state = end_point.is_in_state(florida_polygons, spatial_index)
        if end_point_in_state[0]:
          line = LineString([start_point.point, end_point.point])
          polygon = end_point_in_state[1]
          landfall = get_landfall(hurricane, start_point, end_point, polygon)
          if landfall is not None:
            landfall_list.append(landfall)              

  return landfall_list

def is_duplicate_landfall(last_landfall, name, year, lat, lon):
  if last_landfall is not None:
    if (last_landfall.name == name and
        last_landfall.year == year and
        last_landfall.lat == lat and
        last_landfall.lon == lon):
      return True
  return False

def get_landfall_data_2(florida_polygons, hurricane_list, spatial_index):
  landfall_list = []

  for hurricane in hurricane_list:
    data_list = hurricane.data_list
    for i in range(len(data_list)-1):
      last_landfall = landfall_list[-1] if len(landfall_list) > 0 else None
      start_point = data_list[i]
      if is_duplicate_landfall(last_landfall, hurricane.name, hurricane.year, start_point.lat, start_point.lon):
        continue

      if start_point.is_hurricane() and not start_point.is_in_state(florida_polygons, spatial_index)[0]:
        end_point = data_list[i+1]
        line = LineString([start_point.point, end_point.point])
        line_in_state = spatial_index_check_line(line, florida_polygons, spatial_index)
        if line_in_state[0]:
          polygon = line_in_state[1]
          landfall = get_landfall(hurricane, start_point, end_point, polygon)
          if landfall is not None:
            if is_duplicate_landfall(last_landfall, landfall.name, landfall.year, landfall.lat, landfall.lon):
              continue
            landfall_list.append(landfall)

  return landfall_list

def save_landfall_data(landfall_list, output_path):
  try:
    with open(output_path, "w") as file:
      for landfall in landfall_list:
        file.write(str(landfall) + "\n")
    print(f"Landfall data saved to '{output_path}'")
  except Exception as e:
    print(f"Error: {e}")

def save_builtin_hurricane_data(hurricane_list, florida_polygons, output_path):
  builtin_landfall_list = []

  florida_bounding_box = florida_polygons.total_bounds

  for hurricane in hurricane_list:
    for data in hurricane.data_list:
      if data.is_hurricane() and data.rid == "L":
        if not (florida_bounding_box[0] <= data.lon <= florida_bounding_box[2] and
                florida_bounding_box[1] <= data.lat <= florida_bounding_box[3]):
          continue

        landfall = Landfall(
          hurricane.name, hurricane.year, 
          data.date, data.time, 
          data.lat, data.lon,
          data.max_wind_speed,
          None, None,
          None)
        builtin_landfall_list.append(landfall)

  save_landfall_data(builtin_landfall_list, output_path)

def main():
     
  start_time = time.time()
  florida_polygons = get_florida_data()
  end_time = time.time()
  print(f"Loaded Florida shoreline data in {end_time - start_time:.2f} seconds.")

  start_time = time.time()
  hurricane_list = get_hurricane_data()
  end_time = time.time()
  print(f"Loaded hurricane data in {end_time - start_time:.2f} seconds.")

  spatial_index = create_spatial_index(florida_polygons)

  start_time = time.time()
  landfall_list = get_landfall_data_2(florida_polygons, hurricane_list, spatial_index)
  end_time = time.time()
  print(f"Processed {len(landfall_list)} landfall detections in {end_time - start_time:.2f} seconds.")

  save_landfall_data(landfall_list, landfall_output_path)
  # save_builtin_hurricane_data(hurricane_list, florida_polygons, builtin_landfall_output_path)

if __name__ == "__main__":
  main()