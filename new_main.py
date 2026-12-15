import json
import sys,os,inspect
import matplotlib.pyplot as plt
import numpy as np
import math
from time import sleep
from fastest_util import *
import fastest_lap
from dataclasses import dataclass
from typing import Any

from abc import ABC, abstractmethod

# Classes

# Data classes
@dataclass
class Track():
    name: str
    path: str

@dataclass
class AppContext:
    track: Track
    run_data_path: str
    vehicle_path: str 

# Global decleration of app context
# It will be initialized later
ctx = None

# Main superclass MenuEntry that all menu entry classes will inherit    
class MenuEntry(ABC):

    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @property
    @abstractmethod
    def requirements(self) -> list[str]:
        pass

    @abstractmethod
    def execute(self):
        pass



# >> Menu Entries subclasses <<



class OptimalLaptime(MenuEntry):

    def __init__(self):
        pass

    def name(self) -> str:
        return "Optimal Laptime"

    def requirements(self) -> list[str]:
        return ["track","vehicle"]


    def execute(self):

        # Checking if required data are loaded
        check_data("track_name")
        check_data("track_path")

        print("Enter the name of the output json file")
        print("NOTE: Do not enter the file extention (.json)")

        
        FORBIDDEN_CHARS = set("<>:\"/\\|?*,?()")

        val_func = lambda name: (
            bool(name.strip()) 
            and not any(c in FORBIDDEN_CHARS for c in name) 
            and not os.path.exists(name)
        )

        output_name = insert_data(val_func, "Invalid file name/Already exists, please try again")

        run_data_path = output_name + ".json"

        print("Running optimal laptime simulation, this may take some tiem depending on the size of the track")
                
        try:
            run_optimal_laptime(ctx.track.track_name, ctx.track.track_path, ctx.vehicle_path, output_name,5)
        except:
            print("Something went wrong running the simulation")
            input("Press enter to continue...")
        else:
            print("Optimal laptime simulation complete")
    
            # Loading the run data we just made into ctx
            print(f"Run data generated and loaded ({output_name}.json)")
            ctx.run_data_path = f"{output_name}.json"



class CircuitPreproccessor(MenuEntry):

    def __init__(self):
        pass

    def name(self) -> str:
        return "Circuit pre-proccessor"

    def requirements(self) -> list[str]:
        return ["track_name","track_path","vehicle"]

    def execute(self):
        print("Additional data are required for this option")

        print("Enter path for the track's right kml file: ")
        right_kml_path = insert_data(os.path.exists, "File couldn't be opened, please enter a difrent path")    
        print("Right KML loaded")

        print("Enter path for the track's left kml file: ")
        left_kml_path = insert_data(os.path.exists, "File couldn't be opened, please enter a difrent path")
        print("Left KML loaded")

        FORBIDDEN_CHARS = set("<>:\"/\\|?*,?()")
        
        val_func = lambda name: (
            bool(name.strip()) 
            and not any(c in FORBIDDEN_CHARS for c in name) 
            and not os.path.exists(name)
        )

        print("Enter the name of the output xml file ")
        print("NOTE: Do not enter the file extention")

        output_name = insert_data(val_func, "Invalid file name/Already exists, please try again", "File already exists, please enter a difrent name")
        print("File name availiable")

        print("Enter the number of elements:")
        print("NOTE: Usually 1000")
        element_num = insert_data(lambda *_: True)
       
        print("Running circuit pre-proccessor, this may take some tiem depending on the size of the track")
            
        run_circuit_preproccessor(right_kml_path, left_kml_path, output_name, element_num)
        
# Defining helper funcitons

# Function to load previous data saved from last time the program was used
def load_prev():
    pass

# Function that asks for data from the user and returns it, 
# has to be passed a validation function that checks if the data are correct, else aks for them again
def insert_data(validation_function: function, error_msg=None):
    
    while True:
        # Switch out for the function to get data using rich
        data = input("> ")
        if validation_function(data):
            break
        else:
            if error_msg == None:
                print("Invalid data entered, please try again")
            else:
                print(error_msg)   

    return data

# Checks if data is unintialized, if they are returns False and request the data from the user, 
# if not returns True, returns -1 if data doest exist
# only for data in AppContext
def check_data(data, ask_user=True):
    
    data_name = None
    val_function = None

    if data == "track_name":
        val_function = lambda *_: True
        data_name = "Track name"
        if ctx.track.name != None:
            return True, data_name
        
    elif data == "track_path":
        val_function = os.path.isfile
        data_name = "Track path"
        if ctx.track.path != None:
            return True, data_name
        
    elif data == "vehicle_path":
        val_function = os.path.isfile
        data_name = "Vehicle path"
        if ctx.vehicle_path != None:
            return True, data_name
        
    elif data == "run_data":
        val_function = os.path.isfile
        data_name = "Run json-data path"
        if ctx.run_data_path != None:
            return True, data_name
    else:
        return -1

    if ask_user:
        print(f"ERROR: Missing data: {data}!")
        print(f"Please enter the {data_name}:")
        new_data = insert_data(val_function)

        if data == "track_name":
            ctx.track.name = new_data
                
        elif data == "track_path":
            ctx.track.path = new_data
                
        elif data == "vehicle_path":
            ctx.vehicle_path = new_data
                
        elif data == "run_data":
            ctx.run_data_path = new_data

    return False


# Checks if data stored in AppContext are valid and loaded correctly, if not it requests them from the user
def check_validity(ctx: AppContext):
    return_code = 1

    # Maybe not ask user so they can create their own track
    if (check_data("track_name") and check_data("track_path")):
        try:
            # Load track
            fastest_lap.create_track_from_xml(ctx.track, ctx.track_path)

        except:
            return_code *= 2

    if (check_data("vehicle_path")):
        try:
            # Loading run data from json
            with open(ctx.run_data_path, "r") as f:
                json.load(f)
        except:
            return_code *= 3

    # Run data isnt mandatory to be loaded
    if (check_data("run_data", False)):
        try:
            # Loading run data from json
            with open(ctx.run_data_path, "r") as f:
                json.load(f)
    
        except:
            return_code *= 5

    return return_code


# Main codes

# TODO: Load previously used data from a json file
# Now loading AppConxted with pre-selected
ctx = AppContext(Track("Catalunya","tracks/catalunya_adapted.xml"), None, "vehicles/trizinas.xml")

# Performing file validity check
file_status = check_validity(ctx)

if file_status % 5 == 0:
    print("NOTE: No run data have been initialized, run laptime simulation to generate them")
    print("Until then options that require run data can not be executed")

