def get_occupation(battlefield):
    robotList:list=battlefield["Robots"]
    occupiedTiles_occupier:dict = {}
    #battlefield(robotsList(Robot("CurrentX")))
    for i in range(len(robotList)):
        robot:dict = robotList[i]
        if robot["Controller"] == "Player":
            controller:str = "P"
        else:
            controller:str = "A"
        occupiedTiles_occupier[(robot["CurrentX"],robot["CurrentY"])]=controller
    return occupiedTiles_occupier

def create_battlefield(width, height):
    battlefield = {
        "Width": width,
        "Height": height,
        "Robots": [],
        "CurrentRound": 1
    }

    return battlefield

def create_robot(name, team, controller, x, y, weapons):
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
        "Weapons": weapons
    }
    return new_robot

def calculate_distance(x1, y1, x2, y2):
    return ((x2-x1)**2 + (y2-y1)**2)**(1/2)
    

def move_robot(robot, new_x, new_y, battlefield):
    tempted_move = calculate_distance(robot["CurrentX"], robot["CurrentY"], new_x, new_y)
    occupied:dict = get_occupation(battlefield)
    occupied_coordinates:list = list(occupied)
    if tempted_move > robot["Speed"]:
        return False
    if (new_x,new_y) in occupied_coordinates:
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

        print(robot["CurrentShield"], robot["CurrentArmor"], robot["CurrentHealth"])
        
    return None







"""def fire_weapon(attacker, target_x, target_y, weapon_index, battlefield):"""









"""def is_eliminated(robot, battlefield):"""













"""def get_active_robots(battlefield):"""












def print_battlefield(battlefield):
    width = int(battlefield["Width"])
    height = int(battlefield["Height"])
    occupiedTiles_occupier = get_occupation(battlefield)
    occupied_locations = list(occupiedTiles_occupier)

    for x in range(width):
        for y in range(height):
            if (x,y) in occupied_locations:
                print(f"[{occupiedTiles_occupier[(x,y)]}]", end="")
            else:
                print("[ ]", end="")
        print() 











"""def player_turn(robot_battlefield):"""













"""def ai_turn(robot, battlefield):"""











"""def check_game_status(battlefield, player_robot):"""












""" def run_simulation(): """

