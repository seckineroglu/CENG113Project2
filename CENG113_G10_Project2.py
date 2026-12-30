# 330201021 Arda Derici
# 330201025 Seçkin Eroğlu
# 330201050 Deniz Kaan Akdal
# 330201093 Ozan Karal

import random

def get_occupation(battlefield): #Helper, created to return a dictionary of each robot's current coordinates as keys (tuple) and corresponding controller characters "P" and "A" as values.
    robotList:list=battlefield["Robots"]
    occupiedTiles_occupier:dict = {}
    for i in range(len(robotList)):
        robot:dict = robotList[i]
        if robot["Controller"] == "Player":
            controller:str = "P"
        else:
            controller:str = "A"
        if is_eliminated(robot, battlefield) == False: #If a robot is eliminated, the tile it was on is not considered as occupied.
            occupiedTiles_occupier[(robot["CurrentX"],robot["CurrentY"])]=controller
    return occupiedTiles_occupier

def get_active_teams(battlefield): #Helper, created to return a dictionary of each active team's number of members, team number as the key and the number of active members as the value.
    active_teams:dict = {}
    how_many_robots:int = len(battlefield["Robots"])
    for i in range(how_many_robots):
        robot = battlefield["Robots"][i]
        robot_team = battlefield["Robots"][i]["Team"]
        if is_eliminated(robot, battlefield) == False: #If the robot is eliminated, it is not counted as an active member. If all members of a team are eliminated, the team never gets into the dictionary.
            if robot_team in active_teams: #If the robot is not the first member of its team, increase the team's value by one. Otherwise, assign the value to 1.
                active_teams[robot_team] = active_teams[robot_team] + 1
            else:
                active_teams[robot_team] = 1
    return active_teams

def initialize_weapons(): #Helper, created to return a dictionary of all weapons' dictionaries. Thus, selecting a weapon is way more convenient.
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

    all_weapons:dict = { #Weapons' dictionaries are used as values in the order they are given in the PDF, and the keys are the menu numbers as strings. Therefore, the user can select a weapon just by typing its number.
        "1": HeavyRotaryCannon,
        "2": PlasmaCannon,
        "3": ThermalProjector,
        "4": LongRangeLaser
    }

    return all_weapons

def create_battlefield(width, height): #Creates and returns a battlefield with the given width and height arguments, an empty list of robots and a round counter starting at 1.
    battlefield = {
        "Width": width,
        "Height": height,
        "Robots": [],
        "CurrentRound": 1
    }

    return battlefield

def create_robot(name, team, controller, x, y, weapons): #Creates a dictionary of a new robot with given arguments: name, team number, controller (player or ai), x and y coordinates, and a list of weapons.
    new_robot:dict = {
        "Name": name,
        "Team": team,
        "Controller": controller,
        "MaxHealth": 1000, #Starting attributes of each robot are determined, and designed to match their values in the PDF.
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

def calculate_distance(x1, y1, x2, y2): #Calculates and returns the distance between two x,y pairs using Pythagorean Theorem.
    return ((x2-x1)**2 + (y2-y1)**2)**(1/2) #Since random is the only module allowed, square root is calculated with **(1/2).

def move_robot(robot, new_x, new_y, battlefield): #Returns a boolean value depending on whether the move is valid or not and moves the robot to destination coordinates if the move is valid. The move is valid if the target tile is not occupied and the robot's "Speed" attribute is greater than or equal to the distance between the robot's current location and the target tile.
    tempted_move = calculate_distance(robot["CurrentX"], robot["CurrentY"], new_x, new_y)
    occupied:dict = get_occupation(battlefield)
    occupied_coordinates:list = list(occupied) #The variable occupied is the dict get_occupation returns, and using list(occupied) gives the keys (occupied tiles' coordinates) as a list, so it is easy to search whether the target tile is occupied or not.
    if tempted_move > robot["Speed"]:
        return False
    if (new_x,new_y) in occupied_coordinates:
        return False  #If the move is invalid, function returns False and changes nothing.
    # Leaving the battlefield borders is allowed on purpose, as it is said in the PDF. A robot that is outside the border is handled by is_eliminated.
    robot["CurrentX"], robot["CurrentY"] = new_x, new_y #If the move is valid, robot's coordinates must be updated before returning True, since the function ends there.
    return True

def take_damage(robot, damage): #Calculates and deals damage to the shield/armor/hull using the mathematical expressions given in the PDF, changing the robot's dictionary directly.
    if damage < robot["CurrentShield"]:  #If the incoming damage is less than the robot's current shield, all of the damage is absorbed by the shield.
        robot["CurrentShield"] = robot["CurrentShield"] - damage
    elif damage == robot["CurrentShield"]: #If the incoming damage is equal to the robot's current shield, all of the damage is absorbed by the shield and the robot no longer has a shield.
        robot["CurrentShield"] = 0
    else: #If the incoming damage is greater than the robot's current shield, the shield absorbs as much damage as it can and breaks, and the remaining damage is dealt after using the expressions.
        damage -= robot["CurrentShield"]
        robot["CurrentShield"] = 0

        mitigate = 0.75 * (robot["CurrentArmor"]/robot["MaxArmor"]) #Mitigation should be calculated before the armor is reduced, since it depends on the armor at the moment of the hit.
        armor_damage = damage * 0.5
        hull_damage = damage * (1 - mitigate)

        if armor_damage >= robot["CurrentArmor"]: #If the damage dealt to the armor is greater than or equal to the robot's current armor, armor breaks. Otherwise, the armor absorbs the armor_damage.
            robot["CurrentArmor"] = 0
        else:
            robot["CurrentArmor"] = robot["CurrentArmor"] - armor_damage

        if hull_damage >= robot["CurrentHealth"]: #If the damage dealt to the hull is greater than or equal to the robot's current health, robot dies. Otherwise, the health goes down by the hull_damage.
            robot["CurrentHealth"] = 0
        else:
            robot["CurrentHealth"] = robot["CurrentHealth"] - hull_damage
    return None

def fire_weapon(attacker, target_x, target_y, weapon_index, battlefield): #Returns one of four strings ("HIT", "MISS", "EMPTY" or "INVALID") depending on the attack's status and damages the robot on the tile if the shot hits, takes following arguments: attacker robot, target x and y coordinates, weapon index (0 or 1) and the battlefield.
    try:
        if ((target_x < 0) or (target_x > battlefield["Width"]-1)) or ((target_y < 0) or (target_y > battlefield["Height"]-1)): #Target coordinates do not lie within the battlefield.
            return "INVALID"
        else:
            attacker_x:int = attacker["CurrentX"]
            attacker_y:int = attacker["CurrentY"]
            attacker_weapons:list = attacker["Weapons"]
            active_robots:list = get_active_robots(battlefield)
            hit_change:float = random.random()

            if weapon_index < 0: #In order to prevent using the weapons from the end, since negative indexes count from the end of the list.
                return "INVALID"
            if calculate_distance(attacker_x, attacker_y, target_x, target_y) > attacker_weapons[weapon_index]["Range"]: #Target range is invalid.
                return "INVALID"
            damage = attacker_weapons[weapon_index]["Damage"]

            if hit_change < attacker_weapons[weapon_index]["HitProbability"]: #Attack passed its hit roll.
                for robot in range(len(active_robots)):
                    if (target_x,target_y) == (active_robots[robot]["CurrentX"],active_robots[robot]["CurrentY"]): #Attack landed on an occupied tile.
                        take_damage(active_robots[robot],damage)
                        return "HIT"
                else: #No robot was on the target tile.
                    return "EMPTY"
            else: #Hit Probability is not satisfied and shot is missed.
                return "MISS"

    except IndexError: #Weapon selection is invalid.
        return "INVALID"

def is_eliminated(robot:dict, battlefield): #Returns True (means eliminated) if the robot's health is drained, or it is outside of the battlefield boundaries.
    if robot["CurrentHealth"] <= 0:
        return True
    if (robot["CurrentX"] < 0) or (robot["CurrentX"] > battlefield["Width"]-1): #Coordinates go from 0 to (Width-1), so X = Width or Y = Height are already outside of the battlefield.
        return True
    if (robot["CurrentY"] < 0) or (robot["CurrentY"] > battlefield["Height"]-1):
        return True
    return False

def get_active_robots(battlefield:dict): #Returns a new list of active robots. Battlefield's "Robots" list includes all of the robots, and it is not changed.
    active_robots:list = []
    for robots in battlefield["Robots"]:
        if is_eliminated(robots, battlefield) == False:
            active_robots.append(robots)
    return active_robots

def print_battlefield(battlefield): #Prints the battlefield, with active robots shown as [P] or [A] depending on their controllers and [ ] if the tile is empty, and shows the round counter.
    width = int(battlefield["Width"])
    height = int(battlefield["Height"])
    occupiedTiles_occupier = get_occupation(battlefield)
    occupied_locations = list(occupiedTiles_occupier)
    print()
    for y in range(height - 1, -1, -1): #By using range(height - 1, -1, -1), battlefield's height is printed in reverse order, so that the row with the highest Y appears on the top of the battlefield.
        for x in range(width):
            if (x,y) in occupied_locations:
                print(f"[{occupiedTiles_occupier[(x,y)]}]", end="") #By using end="", the tiles with the same Y value are kept in the same row.
            else:
                print("[ ]", end="")
        print() #After the row is completed, print() is used to get into the new row.
    print("Round:", battlefield["CurrentRound"])

def player_turn(robot, battlefield): #Handles one full turn for the player's robot. If an invalid decision is made, it keeps asking until a valid decision is made, so that the turn never gets skipped with an invalid input.
    while True:
        which_option = input("\nIt's your turn! Choose one:\nMove\nFire\nSkip\n\n")
        print()
        if which_option.capitalize() == "Move":
            while True:
                try:
                    destination_coordinate_x = int(input("Please enter the x coordinate you want to go: "))
                    destination_coordinate_y = int(input("Please enter the y coordinate you want to go: "))
                    break
                except ValueError:
                    print("Coordinates must be numbers.")
            valid_or_invalid = move_robot(robot, destination_coordinate_x, destination_coordinate_y, battlefield)
            if valid_or_invalid == True:
                return
            else: #If the move is invalid, the decision making loop starts again.
                print("\nInvalid inputs! Please try again.")
        elif which_option.capitalize() == "Fire":
            while True:
                while True:
                    for i in range(2): #Must have 2 weapons, so range(2). Prints the weapons and their stats.
                        print(f"({i+1})")
                        for key in robot["Weapons"][i]:
                            print(key+":",robot["Weapons"][i][key])
                        print()
                    try:
                        wantedWeapon = int(input("Please enter weapon number you want to use (1/2): "))
                        if wantedWeapon <= 0: #Since fire_weapon returns "INVALID" for indexes greater than or equal to 2, it is not checked here on purpose.
                            print("Please select either 1 or 2!")
                        else:
                            weapon_index = wantedWeapon-1 #Indexing starts from 0.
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
                    print("Invalid action! Please try again.\n") #If fire_weapon returns "INVALID", the weapon selecting loop starts again. If fire_weapon returns "HIT", "MISS", or "EMPTY", the result is printed and the turn is used.
                else:
                    print(is_valid)
                    return
        elif which_option.capitalize() == "Skip": #Skips the turn directly.
            return
        else: #Keeps asking until a valid decision is made.
            print("\nPlease choose a valid option!")

def ai_turn(robot, battlefield): #Handles one full turn for the robots controlled by AI. If at least one hostile robot is in range of a valid attack attempt, fire_weapon is called. If not, the robot attempts to move towards the nearest enemy robot.
    all_active_robots:list = get_active_robots(battlefield)
    active_hostile_robots:list = []
    useableWeapons_againstWho:dict = {}
    for i in range(len(all_active_robots)):
        if (robot["Team"]) != (all_active_robots[i]["Team"]): #If a robot's team number does not match this robot's team number, it is marked as an enemy.
            active_hostile_robots.append(all_active_robots[i])
    if active_hostile_robots == []: #No enemy left.
        return
    for weapon in range(len(robot["Weapons"])): #Checks whether there is a valid attack for any weapon the robot has. If it has, the weapon and the target enemy get into a dictionary, where the weapon's index is the key and a list of the enemy robots (their dicts) is the value.
        which_weapon = robot["Weapons"][weapon]
        target_enemies:list = []
        for robots in active_hostile_robots:
            if which_weapon["Range"] >= calculate_distance(robot["CurrentX"],robot["CurrentY"],robots["CurrentX"],robots["CurrentY"]):
                target_enemies.append(robots)
                useableWeapons_againstWho[weapon] = target_enemies
    if useableWeapons_againstWho != {}: #If there is a possible attack, one random weapon and one random enemy within that weapon's range are selected by using the module "random".
        random_weapon = random.choice(list(useableWeapons_againstWho))
        random_enemy = random.choice(useableWeapons_againstWho[random_weapon])
        fire_weapon(robot, random_enemy["CurrentX"], random_enemy["CurrentY"], random_weapon, battlefield)
    else:
        nearest_enemy = None
        nearest_distance = None
        for enemy in range(len(active_hostile_robots)): #Used a for loop to determine the nearest enemy robot's coordinates, and saved the robot as nearest_enemy, and the distance between the current robot and the enemy as nearest_distance.
            enemy_robot = active_hostile_robots[enemy]
            distance = calculate_distance(robot["CurrentX"],robot["CurrentY"],enemy_robot["CurrentX"],enemy_robot["CurrentY"])
            if (nearest_enemy is None) or (distance < nearest_distance):
                nearest_enemy = enemy_robot
                nearest_distance = distance
        new_x = robot["CurrentX"]
        new_y = robot["CurrentY"]
        if robot["CurrentX"] < nearest_enemy["CurrentX"]: #type: ignore ##If the enemy's X coordinate is greater than the robot's X coordinate, assign new_x to one greater X value than its current. If lesser, assign it to one lesser. If equal, do not change it.
            new_x += 1
        elif robot["CurrentX"] > nearest_enemy["CurrentX"]: #type: ignore
            new_x -= 1
        if robot["CurrentY"] < nearest_enemy["CurrentY"]: #type: ignore ##If the enemy's Y coordinate is greater than the robot's Y coordinate, assign new_y to one greater Y value than its current. If lesser, assign it to one lesser. If equal, do not change it.
            new_y += 1
        elif robot["CurrentY"] > nearest_enemy["CurrentY"]: #type: ignore
            new_y -= 1
        move_robot(robot,new_x,new_y,battlefield) #If the tile is occupied, move_robot returns False, so nothing happens and the turn is skipped.

def check_game_status(battlefield, player_robot): #Returns one of three strings ("PLAYER_DEFEAT", "PLAYER_VICTORY" or "DRAW"), or None if the game still continues. The conditions are checked in the order the PDF gives.
    active_teams:dict = get_active_teams(battlefield)

    if is_eliminated(player_robot, battlefield) == True: #1st condition: player's robot is eliminated.
        return "PLAYER_DEFEAT"

    if (len(active_teams) == 1) and (player_robot["Team"] in active_teams): #2nd condition: only one team remains and it is the player's team.
        return "PLAYER_VICTORY"

    if (len(active_teams) == 1) and (player_robot["Team"] not in active_teams): #3rd condition: only one team remains and it is not the player's team.
        return "PLAYER_DEFEAT"

    if active_teams == {}: #4th condition: no team remains.
        return "DRAW"

    if battlefield["CurrentRound"] > 30: #5th condition: maximum round number is exceeded.
        return "DRAW"

    return None

def get_robot_info(battlefield): #Helper, created to modularize run_simulation. Collects the required arguments "name, team, controller, x, y, weapons" and returns them in the same order. Checks whether a name is unique or not, non-unique or empty names are not allowed.
    active_robots:list = get_active_robots(battlefield)
    occupied_tiles:dict = get_occupation(battlefield)
    while active_robots == []: #First robot creation
        name = input("\nPlease enter a name for the new robot: ").strip()
        if name == "":
            print("Robot's name cannot be empty!")
        else:
            break
    while active_robots != []: #Other robot creations
        name = input("\nPlease enter a name for the new robot: ").strip()
        if name == "":
            print("Robot's name cannot be empty!")
        else:
            is_unique = True
            for i in range(len(active_robots)):
                if name == active_robots[i]["Name"]:
                    is_unique = False
                    print("This name is already taken! Please try again.")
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
                if "P" in list(occupied_tiles.values()):
                    print("A player controlled robot is already created! Only one robot can be controlled.")
                    continue #If tried to create more than one player controlled robot, it gets rejected since the game allows only one player controlled robot.
                else:
                    controllerformatted = "Player"
            else:
                controllerformatted = "AI" #Robots controlled by AI are created by another technique where the weapons are selected randomly.
                while True:
                    while True:
                        try:
                            x = int(input("Please enter x coordinate (0-19): ")) #Coordinates must be integers.
                            if (x < 0) or (x>battlefield["Width"]-1):
                                print("\nPlease select a coordinate inside the battlefield boundaries.")
                            else:
                                break
                        except ValueError:
                            print("Please enter a number.")

                    while True:
                        try:
                            y = int(input("Please enter y coordinate (0-19): ")) #Coordinates must be integers.
                            if (y < 0) or (y>battlefield["Height"]-1):
                                print("\nPlease select a coordinate inside the battlefield boundaries.")
                            else:
                                break
                        except ValueError:
                            print("Please enter a number.")
                    if (x,y) in occupied_tiles: #(x,y) pairs must not be occupied in the battlefield.
                        print("You cannot create a robot on a tile that is already occupied! Please try again\n")
                    else:
                        break
                all_weapons:dict = initialize_weapons()
                wanted_weapons:list = []
                random_weapon1 = random.randrange(1,5)
                random_weapon2 = random.randrange(1,5)
                while random_weapon1 == random_weapon2: #For weapons not to be the same.
                    random_weapon1 = random.randrange(1,5)
                    random_weapon2 = random.randrange(1,5)
                wanted_weapons.append(all_weapons[str(random_weapon1)])
                wanted_weapons.append(all_weapons[str(random_weapon2)])
                return name,team,controllerformatted,x,y,wanted_weapons #type:ignore
            break
        else:
            print("Controller must be a player or an AI.")
    while True:
        while True:
            try:
                x = int(input("Please enter x coordinate (0-19): ")) #Coordinates must be integers.
                if (x < 0) or (x>battlefield["Width"]-1):
                    print("\nPlease select a coordinate inside the battlefield boundaries.")
                else:
                    break
            except ValueError:
                print("Please enter a number.")

        while True:
            try:
                y = int(input("Please enter y coordinate (0-19): ")) #Coordinates must be integers.
                if (y < 0) or (y>battlefield["Height"]-1):
                    print("\nPlease select a coordinate inside the battlefield boundaries.")
                else:
                    break
            except ValueError:
                print("Please enter a number.")

        if (x,y) in occupied_tiles: #(x,y) pairs must not be occupied in the battlefield.
            print("You cannot create a robot on a tile that is already occupied! Please try again\n")
        else:
            break

    wanted_weapons:list = []
    all_weapons:dict = initialize_weapons()
    print("\nChoose two weapons!\n")
    print("(1) Heavy Rotary Cannon\t\tDamage: 100\tRange: 12\tHit Probability: 0.85")
    print("(2) Plasma Cannon\t\tDamage: 250\tRange: 17\tHit Probability: 0.65")
    print("(3) Thermal Projector\t\tDamage: 300\tRange: 6\tHit Probability: 0.70")
    print("(4) Long-Range Laser\t\tDamage: 200\tRange: 24\tHit Probability: 0.55")

    while len(wanted_weapons) < 2: #Maximum 2 weapons (as dicts).
        try:
            WeaponSelect = int(input("\nPlease enter the weapon number to select your weapon: "))
            if WeaponSelect <= 0 or WeaponSelect>4:
                print("Please enter the number of the weapon!")
            else:
                if all_weapons[str(WeaponSelect)] in wanted_weapons: #Used str since initialize_weapons' dict uses 1/2/3/4 as strings.
                    print("You cannot choose the same weapon!")
                else:
                    print(f"Weapon ({WeaponSelect}) is selected.")
                    wanted_weapons.append(all_weapons[str(WeaponSelect)])
        except ValueError:
            print("Please enter the number of the weapon!")

    return name, team, controllerformatted, x, y, wanted_weapons #type:ignore

def robot_handler(battlefield:dict): #Helper, created to modularize run_simulation. Checks the occupied tiles, and updates the battlefield as new robots are created until there is a player controlled robot and at least two teams, since the game would end immediately with one team.
    occupied:dict = get_occupation(battlefield)
    print("Please create at least 1 robot controlled by the player and 1 robot controlled by an AI on different teams.")
    while ("P" not in occupied.values()) or (len(get_active_teams(battlefield)) < 2):
        name, team, controller, x, y, weapons = get_robot_info(battlefield)
        robot = create_robot(name, team, controller, x, y, weapons)
        battlefield["Robots"].append(robot)
        occupied:dict = get_occupation(battlefield)

    while True: #If more than two robots (one controlled by the player and one by an AI) are needed to be created, the function keeps asking until the user decides not to create a new robot.
        choice = input("\nWould you like to create a new robot? (yes/no) ")
        if choice.strip().lower() == "yes":
            name, team, controller, x, y, weapons = get_robot_info(battlefield)
            robot = create_robot(name, team, controller, x, y, weapons)
            battlefield["Robots"].append(robot)
        elif choice.strip().lower() == "no":
            break
        else:
            print("Please enter a valid choice.")

def run_simulation(): #Sets up the battlefield, creates the robots, then runs the game round by round until there is a result.
    print("Creating a battlefield of 20x20 tiles...\n")
    width = 20
    height = 20
    battlefield = create_battlefield(width, height)
    robot_handler(battlefield)

    robots_list:list = battlefield["Robots"]
    how_many_robots:int = len(robots_list)
    for i in range(how_many_robots): #Finding the player controlled robot is crucial, since check_game_status takes it as an argument.
        if robots_list[i]["Controller"] == "Player":
            player_robot = robots_list[i]

    print_battlefield(battlefield)
    game_status = check_game_status(battlefield,player_robot) #type: ignore
    while game_status == None:
        active_robots:list = get_active_robots(battlefield)
        for robot in range(len(active_robots)):
            if active_robots[robot]["Controller"] == "Player":
                player_turn(player_robot, battlefield) #type: ignore
                game_status = check_game_status(battlefield,player_robot) #type: ignore
            if active_robots[robot]["Controller"] == "AI":
                if is_eliminated(active_robots[robot],battlefield) == True: #If a robot controlled by an AI is eliminated, its turn is skipped. This is checked since the robot might get eliminated in earlier turns.
                    continue
                else:
                    print("\nEnemy's turn! What's going to happen??")
                    ai_turn(active_robots[robot], battlefield)
                    game_status = check_game_status(battlefield,player_robot) #type: ignore
            if game_status != None: #If the game_status changes, the game must immediately end.
                break
        print_battlefield(battlefield)
        battlefield["CurrentRound"] += 1 #After each round, counter is increased by 1, so a game that lasts more than 30 rounds ends here.
        game_status = check_game_status(battlefield,player_robot) #type: ignore

    print(game_status)

if __name__ == "__main__": #A condition to make the game start iff the file is run directly, not when it is imported by another file.
    run_simulation()

# Many men wish death upon me...