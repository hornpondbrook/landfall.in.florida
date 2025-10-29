import geopandas as gpd
from shapely.ops import unary_union

hurdat2_path = "data/hurdat2-1851-2024-040425.txt"
florida_shoreline_path = "data/Florida_Shoreline_(1_to_12%2C000_Scale).geojson"
start_year = 1900
hurricane_list = []

class HurricaneData:
  def __init__(self, date, time, status, lat, lon, max_wind_speed):
    self.date = date
    self.time = time
    self.status = status
    self.lat = float(lat[:-1]) if lat[-1] == "N" else -1 * float(lat[:-1])
    self.lon = float(lon[:-1]) if lon[-1] == "E" else -1 * float(lon[:-1])
    self.max_wind_speed = int(max_wind_speed)
  
  def __str__(self):
    return f"HurricaneData: {self.date} {self.time} {self.status} {self.lat} {self.lon} {self.max_wind_speed}"
  
class HurricaneHeader:
  def __init__(self, name, year, data_list):
    self.name = name
    self.year = year
    self.data_list = data_list

  def add_data(self, data):
    self.data_list.append(data)

  def __str__(self):
    data_list_str = " ".join(str(data) for data in self.data_list)
    return f"HurricaneHeader: {self.name} {self.year} {data_list_str}"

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
          current_hurricane_header = HurricaneHeader(row[1].strip(), int(col1[-4:]), [])
        elif current_hurricane_header is not None:
            current_hurricane_header.add_data(HurricaneData(row[0].strip(), row[1].strip(), row[3].strip(), row[4].strip(), row[5].strip(), row[6].strip()))
  except FileNotFoundError:
    print(f"Error: The file '{hurdat2_path}' was not found")
  except Exception as e:
    print(f"Error: {e}")

  return list(filter(lambda hurricane: hurricane.year >= start_year, result))

def get_florida_data():

  gdf = gpd.read_file(florida_shoreline_path)
  return gdf.geometry

def main():
   
  hurricane_list = get_hurricane_data()
  # for hurricane in hurricane_list[-10:]:
  #   print(hurricane)

  florida_polygons = get_florida_data()
  # for poly in florida_polygons:
  #   print(poly.boundary)
  #   break

if __name__ == "__main__":
  main()