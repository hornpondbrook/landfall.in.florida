
from collections import namedtuple

hurdat2_path = "data/hurdat2-1851-2024-040425.txt"
start_year = 1900

def get_row(line):
    row = line.split(",")
    col1 = row[0]
    if not col1.startswith("AL") and not col1.startswith("20") and not col1.startswith("19") and not col1.startswith("18"):
      print(col1)

def main():
    
    hurricane_list = []
    HurricaneData = namedtuple("HurricaneData", ["date", "time", "max_wind_speed", "lat", "lon"])
    HurricaneHeader = namedtuple("HurricaneHeader", ["name", "year", "data_list"])

    try:
        with open(hurdat2_path, "r") as file:
            current_hurricane_header = None
            for line in file:
                row = line.strip().split(",")
                col1 = row[0]
                if col1.startswith("AL"):
                    year = int(col1[-4:])
                    if year >= start_year:
                        name = row[1].strip()
                        current_hurricane_header = HurricaneHeader(name, year, [])
                    
                # get_row(line.strip())
    except FileNotFoundError:
        print(f"Error: The file '{hurdat2_path}' was not found")
    except Exception as e:
        print(f"Error: {e}")

    
    

if __name__ == "__main__":
    main()