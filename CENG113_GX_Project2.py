def coordinate_data(battlefield):
    occupied_tiles = []
    occupied_tiles_by_who = []
    for i in range(len(battlefield["Robots"])):
        robot_positions = battlefield["Robots"][i]
        position_values = list(robot_positions.values())
        occupied_tiles.append((position_values[10], position_values[11]))
        occupied_tiles_by_who.append((position_values[10], position_values[11], position_values[2]))
    return occupied_tiles, occupied_tiles_by_who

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
    occupied_tiles, occupied_tiles_by_who = coordinate_data(battlefield)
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

        print(robot["CurrentShield"], robot["CurrentArmor"], robot["CurrentHealth"])
        
    return None







"""def fire_weapon(attacker, target_x, target_y, weapon_index, battlefield):"""









"""def is_eliminated(robot, battlefield):"""













"""def get_active_robots(battlefield):"""












def print_battlefield(battlefield):
    width = battlefield["Width"]
    height = battlefield["Height"]
    occupied_tiles, occupied_tiles_by_who = coordinate_data(battlefield)
    for x in range(width):
        for y in range(height):
            for i in range(len(occupied_tiles_by_who)):
                if occupied_tiles_by_who[i][2] == "Player":
                    controller = "P"
                else:
                    controller = "A"
                if (y == occupied_tiles_by_who[i][1] and x == occupied_tiles_by_who[i][0]):
                    print(f"[{controller}]", end="")
                else:
                    print("[ ]", end="")
                
        print()











"""def player_turn(robot_battlefield):"""













"""def ai_turn(robot, battlefield):"""











"""def check_game_status(battlefield, player_robot):"""












""" def run_simulation(): """

