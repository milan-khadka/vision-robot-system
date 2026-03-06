from robot.dobot_api import DobotApiDashboard, DobotApiMove
from time import sleep


# ROBOT CONFIGURATION:
# we Adjust these parameters based on our setup and requirements



ROBOT_IP = "192.168.1.6"

SAFE_Z = -80        # Safe travel height
PICK_Z = -166       # Table surface height (pick)
PLACE_X = 251       # Place X
PLACE_Y = 194       # Place Y
PLACE_Z = -52       # Place drop height


# CONNECTION:


def connect_robot():
    dashboard = DobotApiDashboard(ROBOT_IP, 29999)
    move = DobotApiMove(ROBOT_IP, 30003)
    return dashboard, move


def setup_robot(dashboard):
    dashboard.ClearError()
    sleep(0.5)
    dashboard.EnableRobot()
    sleep(2)

    dashboard.SpeedJ(40)
    dashboard.SpeedL(40)
    dashboard.AccJ(40)
    dashboard.AccL(40)


def shutdown_robot(dashboard, move):
    dashboard.DisableRobot()
    dashboard.close()
    move.close()



# PICK AND PLACE SEQUENCE:
# This function performs the pick and place operation for a single tile at (X, Y).


def pick_and_place_sequence(dashboard, move, X, Y):

    print(f"\nPicking tile at ({X:.2f}, {Y:.2f})")

    # Move above object
    move.MovL(X, Y, SAFE_Z, 0)
    sleep(2)

    # Move down to pick height
    move.MovL(X, Y, PICK_Z, 0)
    sleep(2)

    # Vacuum ON (Pick)
    dashboard.DO(1, 1)   # Vacuum ON
    dashboard.DO(2, 0)   # Ensure blow OFF
    sleep(1)

    # Lift object
    move.MovL(X, Y, SAFE_Z, 0)
    sleep(2)

    print("Moving to place position")

    # Move above place location
    move.MovL(PLACE_X, PLACE_Y, SAFE_Z, 0)
    sleep(2)

    

    # Release object
    dashboard.DO(1, 0)   # Vacuum OFF
    sleep(0.3)

    dashboard.DO(2, 1)   # Blow air ON
    sleep(0.6)

    dashboard.DO(2, 0)   # Blow air OFF
    sleep(0.5)




# MULTIPLE TILE PICK SUPPORT:
# This function can handle multiple target positions passed as a list of (X, Y) tuples.


def run_pick_and_place(target_xy):

    dashboard, move = connect_robot()
    setup_robot(dashboard)

    # If single target passed
    if isinstance(target_xy[0], float) or isinstance(target_xy[0], int):
        target_xy = [target_xy]

    # Optional: sort targets left to right
    target_xy.sort(key=lambda p: p[0])

    for (X, Y) in target_xy:
        pick_and_place_sequence(dashboard, move, X, Y)

    print("\nAll tiles processed successfully.")

    shutdown_robot(dashboard, move)