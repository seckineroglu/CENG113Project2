import random

def get_occupation(battlefield): #Helper
    robotList:list=battlefield["Robots"]
    occupiedTiles_occupier:dict = {}
    #battlefield(robotsList(Robot("CurrentX")))
    for i in range(len(robotList)):
        robot:dict = robotList[i]
        if robot["Controller"] == "Player":
            controller:str = "P"
        else:
            controller:str = "A"
        if is_eliminated(robot, battlefield) == False:
            occupiedTiles_occupier[(robot["CurrentX"],robot["CurrentY"])]=controller
    return occupiedTiles_occupier

def get_active_teams(battlefield): #Helper
    active_teams:dict = {}
    how_many_robots:int = len(battlefield["Robots"])
    for i in range(how_many_robots):
        robot = battlefield["Robots"][i]
        robot_team = battlefield["Robots"][i]["Team"]
        if is_eliminated(robot, battlefield) == False:
            if robot_team in active_teams:
                active_teams[robot_team] = active_teams[robot_team] + 1
            else:
                active_teams[robot_team] = 1
    return active_teams

def initialize_weapons(): #Helper
    HeavyRotaryCannon:dict = {
        "Name":"Heavy Rotary Cannon",
        "Damage": 100,
        "Range": 12,
        "HitProbability": 0.85
    }
    PlasmaCannon:dict = {
        "Name":"Plasma Cannon",
        "Damage": 250,
        "Range": 17,
        "HitProbability": 0.65
    }
    ThermalProjector:dict = {
        "Name":"Thermal Projector",
        "Damage": 300,
        "Range": 6,
        "HitProbability": 0.70
    }
    LongRangeLaser:dict = {
        "Name":"Long-Range Laser",
        "Damage": 200,
        "Range": 24,
        "HitProbability": 0.55
    }

    all_weapons:dict = {
        "1": HeavyRotaryCannon,
        "2": PlasmaCannon,
        "3": ThermalProjector,
        "4": LongRangeLaser
    }

    return all_weapons

def create_battlefield(width, height):
    battlefield = {
        "Width": width,
        "Height": height,
        "Robots": [],
        "CurrentRound": 1
    }

    return battlefield

def create_robot(name, team, controller, x, y, weapons):
    new_robot:dict = {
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

def fire_weapon(attacker, target_x, target_y, weapon_index, battlefield):
    try:
        if ((target_x < 0) or (target_x > battlefield["Width"])) or ((target_y < 0) or (target_y > battlefield["Height"])): #Target coordinates do not lie within the battlefield.
            return "INVALID"
        else:
            attacker_x:int = attacker["CurrentX"]
            attacker_y:int = attacker["CurrentY"]
            attacker_weapons:dict = attacker["Weapons"]
            active_robots:list = get_active_robots(battlefield)
            hit_change:float = random.random()
            damage = attacker_weapons[weapon_index]["Damage"]

            if calculate_distance(attacker_x, attacker_y, target_x, target_y) > attacker_weapons[weapon_index]["Range"]: #Target range is invalid.
                return "INVALID"
            
            if hit_change < attacker_weapons[weapon_index]["HitProbability"]: #Attack landed on an occupied tile.
                for robot in range(len(active_robots)):
                    if (target_x,target_y) == (active_robots[robot]["CurrentX"],active_robots[robot]["CurrentY"]):
                        take_damage(active_robots[robot],damage)
                        return "HIT"
                else:
                    return "EMPTY"
            else: #Hit Probability is not satisfied and shot is missed.
                return "MISS"

    except IndexError: #Weapon selection is invalid.
        return "INVALID"

def is_eliminated(robot:dict, battlefield):

    if robot["CurrentHealth"] <= 0:
        return True
    if (robot["CurrentX"] < 0) or (robot["CurrentX"] > battlefield["Width"]-1): 
        return True
    if (robot["CurrentY"] < 0) or (robot["CurrentY"] > battlefield["Height"]-1):
        return True
    return False
    
def get_active_robots(battlefield:dict):
    active_robots:list = []
    for robots in battlefield["Robots"]:
        if is_eliminated(robots, battlefield) == False:
            active_robots.append(robots)
    return active_robots

def print_battlefield(battlefield):
    width = int(battlefield["Width"])
    height = int(battlefield["Height"])
    occupiedTiles_occupier = get_occupation(battlefield)
    occupied_locations = list(occupiedTiles_occupier)
    print()
    for y in range(width):
        for x in range(height):
            if (x,y) in occupied_locations:
                print(f"[{occupiedTiles_occupier[(x,y)]}]", end="")
            else:
                print("[ ]", end="")
        print() 

def player_turn(robot, battlefield): 
    while True:
        which_option = input("\nIt's your turn! Choose one:\nMove\nFire\nSkip\n\n")
        print()
        if which_option.capitalize() == "Move":
            while True:
                try:
                    destination_coordinate_x = int(input("Please enter the x coordinate you want to go: "))
                    destination_coordinate_y = int(input("Please enter the y coordinate you want to go: "))
                    formatted_destination_coordinate_x = destination_coordinate_x - 1
                    formatted_destination_coordinate_y = destination_coordinate_y - 1 
                    valid_or_invalid = move_robot(robot, formatted_destination_coordinate_x, formatted_destination_coordinate_y, battlefield)
                    if valid_or_invalid == True:
                        return
                    else:
                        print("\nInvalid inputs! Please try again.")
                except ValueError:
                    print(f"Coordinates must be numbers.")
                    
        elif which_option.capitalize() == "Fire":
            while True:
                while True: #
                    for i in range(2): #Must have 2 weapons, so range(2)
                        print(f"({i+1})")
                        for key in robot["Weapons"][i]:
                            print(f"{key}: {robot["Weapons"][i][key]}")
                        print()
                    try:
                        wantedWeapon = int(input("Please enter weapon number you want to use (1/2): "))
                        if wantedWeapon <= 0:
                            print("Print select either 1 or 2")
                        else:
                            weapon_index =  wantedWeapon-1
                            break
                    except ValueError:
                        print("Please enter a number, not a character!\n")

                while True:
                    try:
                        target_x = int(input("Please enter the x coordinate of target destination: "))
                        break
                    except ValueError:
                        print("Target coordinate must be an integer.")

                while True:
                    try:
                        target_y = int(input("Please enter the y coordinate of target destination: "))
                        break
                    except ValueError:
                        print("Target coordinate must be an integer.")

                is_valid = fire_weapon(robot,target_x,target_y, weapon_index, battlefield)
                if is_valid == "INVALID":
                    print("Invalid action! Please try again.\n")
                else:
                    return
        elif which_option.capitalize() == "Skip":
            return
        else:
            print(f"\nPlease choose a valid option!")

def ai_turn(robot, battlefield):
    all_active_robots:list = get_active_robots(battlefield)
    active_hostile_robots:list = []
    useableWeapons_againstWho:dict = {}
    for i in range(len(all_active_robots)):
        if (robot["Team"]) != (all_active_robots[i]["Team"]):
            active_hostile_robots.append(all_active_robots[i])
    for weapon in range(len(robot["Weapons"])):
        which_weapon = robot["Weapons"][weapon]
        target_enemies:list = []
        for robots in active_hostile_robots:
            if which_weapon["Range"] >= calculate_distance(robot["CurrentX"],robot["CurrentY"],robots["CurrentX"],robots["CurrentY"]):
                target_enemies.append(robots)
                useableWeapons_againstWho[weapon] = target_enemies
    if useableWeapons_againstWho != {}:
        random_weapon = random.choice(list(useableWeapons_againstWho))
        random_enemy = random.choice(useableWeapons_againstWho[random_weapon])
        fire_weapon(robot, random_enemy["CurrentX"], random_enemy["CurrentY"], random_weapon, battlefield)
    else:
        nearest_enemy = None
        nearest_distance = None
        for enemy in range(len(active_hostile_robots)):
            enemy_robot = active_hostile_robots[enemy]
            distance = calculate_distance(robot["CurrentX"],robot["CurrentY"],enemy_robot["CurrentX"],enemy_robot["CurrentY"])
            if (nearest_enemy is None) or (distance < nearest_distance):
                nearest_enemy = enemy_robot
                nearest_distance = distance
        new_x = robot["CurrentX"]
        new_y = robot["CurrentY"]
        if robot["CurrentX"] < nearest_enemy["CurrentX"]: #type: ignore
            new_x += 1
        elif robot["CurrentX"] > nearest_enemy["CurrentX"]: #type: ignore
            new_x -= 1
        if robot["CurrentY"] < nearest_enemy["CurrentY"]: #type: ignore
            new_y += 1
        elif robot["CurrentY"] > nearest_enemy["CurrentY"]: #type: ignore
            new_y -= 1
        move_robot(robot,new_x,new_y,battlefield)

def check_game_status(battlefield, player_robot):
    active_teams:dict = get_active_teams(battlefield)

    if is_eliminated(player_robot, battlefield) == True: #1st condition: player's robot is eliminated.
        return "PLAYER_DEFEAT"

    if (len(active_teams) == 1) and (player_robot["Team"] in active_teams): #2nd condition: only one team remains and it is the player's team.
        return "PLAYER_VICTORY"

    if (len(active_teams) == 1) and (player_robot["Team"] not in active_teams): #3rd condition: only one team remains and it is not the player's team.
        return "PLAYER_DEFEAT"

    if active_teams == {}: #4th condition: no team remains.
        return  "DRAW"

    if battlefield["CurrentRound"] > 30: #5th condition: maximum round number is exceeded.
        return "DRAW"

    return None

def get_robot_info(battlefield): #Helper

    active_robots:list = get_active_robots(battlefield)
    while active_robots == []: #First robot creation
        name = input("\nPlease enter a name for the new robot: ")
        if name == "":
            print("Robot's name cannot be empty!")
        else:
            break
    while active_robots != []: #Other robot creations
        name = input("\nPlease enter a name for the new robot: ")
        if name == "":
            print("Robot's name cannot be empty!")
        else:
            is_unique = True
            for i in range (len(active_robots)):
                if name == active_robots[i]["Name"]:
                    is_unique = False
            if is_unique == True:
                break
    while True:
        try:
            team = int(input("Please enter the team number: ")) #Team number must be a positive integer, so checked it with try/except suite.
            while team <= 0:
                print("Team number must be a positive number.")
                team = int(input("Please enter the team number: "))
            break
        except ValueError: 
            print("Please enter a number.")
    while True:
        controller = input("Please enter the controller (player/ai): ")
        if (controller.strip().lower() == "player") or (controller.strip().lower() == "ai"):
            if (controller.strip().lower() == "player"): #In order to match the controller format.
                controllerformatted = "Player"
            else:
                controllerformatted = "AI" 
                while True:
                    while True:
                        try:
                            x = int(input("Please enter x coordinate: ")) #Coordinates must be integers, did not validate whether they are within battlefield boundaries.
                            formatted_x = x-1
                        except ValueError: 
                            print("Please enter a number.")
                        if (formatted_x < 0) or (formatted_x>battlefield["Width"]):
                            print("\nPlease select a coordinate inside the battlefield boundaries.")
                        else:
                            break

                    while True:
                        try:
                            y = int(input("Please enter y coordinate: "))
                            formatted_y = y-1
                        except ValueError: 
                            print("Please enter a number.")
                        if (formatted_y < 0) or (formatted_y>battlefield["Height"]):
                            print("\nPlease select a coordinate inside the battlefield boundaries.")
                        else:
                            break
                    occupied_tiles = get_occupation(battlefield)
                    if (x,y) in occupied_tiles:
                        print("You cannot create a robot on a tile that is already occupied! Please try again\n")
                    else:
                        break
                all_weapons:dict = initialize_weapons()
                wanted_weapons:list =[]
                random_weapon1= random.randrange(1,5)
                random_weapon2= random.randrange(1,5)
                while random_weapon1 == random_weapon2: #For weapons not to be the same.
                    random_weapon1= random.randrange(1,5)
                    random_weapon2= random.randrange(1,5)
                wanted_weapons.append(all_weapons[str(random_weapon1)])
                wanted_weapons.append(all_weapons[str(random_weapon2)])
                return name,team,controllerformatted,formatted_x,formatted_y,wanted_weapons
            break
        else:
            print("Controller must be a player or an AI.")
    while True:
        while True:
            try:
                x = int(input("Please enter x coordinate (1-20): ")) #Coordinates must be integers, did not validate whether they are within battlefield boundaries.
                formatted_x = x-1
            except ValueError: 
                print("Please enter a number.")
            if (formatted_x < 0) or (formatted_x>battlefield["Width"]):
                print("\nPlease select a coordinate inside the battlefield boundaries.")
            else:
                break

        while True:
            try:
                y = int(input("Please enter y coordinate (1-20): "))
                formatted_y = y-1
            except ValueError: 
                print("Please enter a number.")
            if (formatted_y < 0) or (formatted_y>battlefield["Height"]):
                print("\nPlease select a coordinate inside the battlefield boundaries.")
            else:
                break
        occupied_tiles = get_occupation(battlefield)
        if (x,y) in occupied_tiles:
            print("You cannot create a robot on a tile that is already occupied! Please try again\n")
        else:
            break
    

    wanted_weapons:list = []
    all_weapons:dict = initialize_weapons()
    print("\nChoose your first weapon!\n")
    print("(1) Heavy Rotary Cannon\t\tDamage: 100\tRange: 12\tHit Probability: 0.85")
    print("(2) Plasma Cannon\t\tDamage: 250\tRange: 17\tHit Probability: 0.65")  
    print("(3) Thermal Projector\t\tDamage: 300\tRange: 6\tHit Probability: 0.70")
    print("(4) Long-Range Laser\t\tDamage: 200\tRange: 24\tHit Probability: 0.55")

    while len(wanted_weapons) < 2: #Maximum 2 weapons (as dicts).
        try:
            WeaponSelect = int(input("\nPlease enter the weapon number to select your weapon: "))
            if WeaponSelect <= 0:
                print("Please enter the number of the weapon!")
            else:
                if all_weapons[str(WeaponSelect)] in wanted_weapons: #Used str since dict keys must be immutable.
                    print("You cannot choose the same weapon!")
                else:
                    print(f"Weapon ({WeaponSelect}) is selected.")
                    wanted_weapons.append(all_weapons[str(WeaponSelect)])
        except ValueError:
            print("Please enter the number of the weapon!")

    return name, team, controllerformatted, formatted_x, formatted_y, wanted_weapons

def robot_handler(battlefield:dict): #Helper
    print("Please create at least 2 robots.")
    while len(get_active_teams(battlefield)) < 2:
        name, team, controller, x, y, weapons = get_robot_info(battlefield)
        robot = create_robot(name, team, controller, x, y, weapons)
        battlefield["Robots"].append(robot)

    while True:
        choice = input("\nWould you like to create a new robot? ")
        if choice.strip().lower() == "yes":
            name, team, controller, x, y, weapons = get_robot_info(battlefield)
            robot = create_robot(name, team, controller, x, y, weapons)
            battlefield["Robots"].append(robot)
        elif choice.strip().lower() == "no":
            break
        else:
            print("Please enter a valid choice.")
    return robot

def run_simulation():
    initialize_weapons() #check this one after finishing!
    print("Creating a battlefield of 20x20 tiles...\n")
    width = 20
    height = 20
    battlefield = create_battlefield(width, height)
    robot = robot_handler(battlefield)
    if robot["Controller"] == "Player":
        player_robot = robot

    robots_list:list = battlefield["Robots"]
    how_many_robots:int = len(robots_list)
    for i in range(how_many_robots):                  
        if robots_list[i]["Controller"] == "Player":
            player_robot = robots_list[i]

    print_battlefield(battlefield)
    game_status = check_game_status(battlefield,player_robot)
    while game_status == None:
        active_robots:list = get_active_robots(battlefield)
        for robot in range(len(active_robots)):
            if active_robots[robot]["Controller"] == "Player":
                player_turn(player_robot, battlefield)
                game_status = check_game_status(battlefield,player_robot)
            if active_robots[robot]["Controller"] == "AI":
                if is_eliminated(active_robots[robot],battlefield) == True:
                    continue
                else:
                    print("Enemy's turn! What's going to happen??")
                    ai_turn(active_robots[robot], battlefield)
                    game_status = check_game_status(battlefield,player_robot)
            if game_status != None:
                break
        print_battlefield(battlefield)
        battlefield["CurrentRound"] += 1
        game_status = check_game_status(battlefield,player_robot)


    if(game_status == "DRAW") or (game_status == "PLAYER_DEFEAT") or (game_status == "PLAYER_VICTORY"):
        print(check_game_status(battlefield, player_robot))

if __name__ == "__main__":
    run_simulation()

#many men wish death upon me