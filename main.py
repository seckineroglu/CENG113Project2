import random


def coordinate_data(battlefield):
    occupied_tiles = []
    occupied_tiles_by_whom = []
    for i in range(len(battlefield["Robots"])):
        robot_positions:dict = battlefield["Robots"][i]
        position_values:list = list(robot_positions.values())
        occupied_tiles.append((position_values[10], position_values[11]))
        occupied_tiles_by_whom.append((position_values[10], position_values[11], position_values[2],position_values[0]))
    return occupied_tiles, occupied_tiles_by_whom

def create_battlefield(width, height):
    battlefield = {
        "Width": width,
        "Height": height,
        "Robots": [],
        "CurrentRound": 1
    }
    return battlefield

def create_robot(name, team, controller, x:int, y:int, weapons:list):
    new_robot = {
        "Name": name,
        "Team": team,
        "Controller": controller,
        "MaxHealth": 1000,
        "CurrentHealth": 1000,
        "MaxArmor": 500,
        "CurrentArmor": 500,
        "MaxShield": 300,
        "CurrentShield": 300,
        "Speed": 2,
        "CurrentX": x,
        "CurrentY": y,
        "Weapons": weapons,
    }
    return new_robot

def calculate_distance(x1, y1, x2, y2):
    return ((x2-x1)**2 + (y2-y1)**2)**(1/2)
    

def move_robot(robot:dict, new_x, new_y, battlefield):
    tempted_move = calculate_distance(robot["CurrentX"], robot["CurrentY"], new_x, new_y)
    occupied_tiles, occupied_tiles_by_whom = coordinate_data(battlefield)
    if tempted_move > robot["Speed"]:
        return False
    if (new_x,new_y) in occupied_tiles:
        return False
    robot["CurrentX"], robot["CurrentY"] = new_x, new_y
    return True

def take_damage(robot, damage):
    if damage < robot["CurrentShield"]:
        robot["CurrentShield"] = robot["CurrentShield"] - damage
        print(robot["CurrentShield"], robot["CurrentArmor"], robot["CurrentHealth"])
    elif damage == robot["CurrentShield"]: #Can combine < and ==, wouldnt break (optional)
        robot["CurrentShield"] = 0
        print(robot["CurrentShield"], robot["CurrentArmor"], robot["CurrentHealth"])
    else:
        damage -= robot["CurrentShield"]
        robot["CurrentShield"] = 0

        mitigate = 0.75 * (robot["CurrentArmor"]/robot["MaxArmor"])
        armor_damage = damage * 0.5
        hull_damage = damage * (1 - mitigate)

        if armor_damage >= robot["CurrentArmor"]:
            robot["CurrentArmor"] = 0
        else:
            robot["CurrentArmor"] = robot["CurrentArmor"] - armor_damage
        
        if hull_damage >= robot["CurrentHealth"]:
            robot["CurrentHealth"] = 0
        else:
            robot["CurrentHealth"] = robot["CurrentHealth"] - hull_damage

        #print(robot["CurrentShield"], robot["CurrentArmor"], robot["CurrentHealth"])
        
    return None






"""def fire_weapon(attacker, target_x, target_y, weapon_index, battlefield):"""
robot=battlefield[  ""]





def run_simulation():
    initialize_board
    initialiez_robots
    counter=1
    while counter<=30:
        player_turn()
        ai_turn()
        update_board
        gameStatus=check_game_status()
        if(gameStatus==-1):
            break
        elif(gameStatus==1):
            print("draw")
            break
"""def is_eliminated(robot, battlefield):"""
currentRobots:list=battlefield["Robots"]
for i in range(len(currentRobots)):
    if(currentRobots[i]["CurrentHealth"]==0):
        currrentRobots[i]

        !(0<x<20)













"""def get_active_robots(battlefield):"""












"""def print_battlefield(battlefield):"""











"""def player_turn(robot_battlefield):"""













"""def ai_turn(robot, battlefield):"""











"""def check_game_status(battlefield, player_robot):"""












""" def run_simulation(): """

