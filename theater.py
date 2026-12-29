# New Year's Eve Movie Marathon
# Write your program in this file. It's the one you turn in.
# Work in order: Level 1 first, then 2, 3, 4, 5. Run "python check.py" any time.


from data import CHART, EVENTS, SHOWS


# -------- Level 1 --------
# Every open seat, as a list of (row, seat).
def open_seats(chart):
    seats = []
    for row_number, row in enumerate(chart, start=1): #numbers seats
        for seat_number, seat in enumerate(row, start=1): #visits each seat
            if seat == "O": #if seat is free
                seats.append((row_number, seat_number)) #save seat
    return seats


# -------- Level 2 --------
# Every way to seat `size` people side by side in one row.
# Each way is a list of (row, seat).
def all_spots(chart, size):
    spots = []
    if size <= 0:
        return spots
    for row_number, row in enumerate(chart, start=1): #numbers rows
        for first_seat in range(len(row) - size + 1): #goes through each row from front to back
            group_is_open = True
            for seat_number in range(first_seat, first_seat + size):
                if row[seat_number] != "O": #checks if seats are not open
                    group_is_open = False
                    break
            if group_is_open: #if they are open
                spot = []
                for seat_number in range(first_seat, first_seat + size): #adds each seat to the spot
                    spot.append((row_number, seat_number + 1))
                spots.append(spot) #save the spot
    return spots


# -------- Level 3 --------
# The (row, seat) of the leftmost seat of the best spot, or None.
# The README has the space rule, the distance rule and the tie rules.
def best_spot(chart, size):
    possible_spots = all_spots(chart, size) #from Level 2
    best_spot = None
    best_distance = None
    middle_row = (len(chart) + 1) / 2
    for spot in possible_spots: #go through each possible spot
        row_number = spot[0][0]
        first_seat = spot[0][1]
        last_seat = spot[-1][1]
        row = chart[row_number - 1]
        has_space_before = first_seat == 1 or row[first_seat - 2] == "O"
        has_space_after = last_seat == len(row) or row[last_seat] == "O"
        if not has_space_before or not has_space_after: #checks each spot for space before and after
            continue
        middle_seat = (len(row) + 1) / 2
        group_middle = (first_seat + last_seat) / 2
        distance = abs(row_number - middle_row) + abs(group_middle - middle_seat) #calculates distance
        if (best_distance is None) or (distance < best_distance): #check if this spot is better than the current best
            best_spot = (row_number, first_seat)
            best_distance = distance
        elif distance == best_distance: #if the distance is the same as the best, tie break by row and seat number
            best_row = best_spot[0]
            best_first_seat = best_spot[1]
            if row_number > best_row or (row_number == best_row and first_seat < best_first_seat): 
                best_spot = (row_number, first_seat)
    return best_spot


# -------- Level 4 --------
# Run a night of bookings and cancellations.
# Returns (final_chart, seated, waitlist).
def run_night(chart, events):
    current_chart = [list(row) for row in chart]
    seated = {}
    group_sizes = {}
    waitlist = []
    
    def chart_as_strings(): 
        return ["".join(row) for row in current_chart] # copies the current chart
   
    def seat_group(name, size, spot): # Seats a group using best_spot
        row_number, first_seat = spot
        row = current_chart[row_number - 1]
        for seat_number in range(first_seat, first_seat + size):
            row[seat_number - 1] = "X" #makrs booked seats as X
        seated[name] = spot # records the group's seating spot
        group_sizes[name] = size
   
    def attempt_waitlist(): # Attempts to seat groups from the waitlist
        remaining_waitlist = []
        for name in waitlist:
            size = group_sizes[name]
            spot = best_spot(chart_as_strings(), size)
            if spot is None:
                remaining_waitlist.append(name)
            else:
                seat_group(name, size, spot) # seats the group from the waitlist if spot is available
        return remaining_waitlist
    
    for event in events: # each booking or cancellation event
        action = event[0]
        if action == "book":
            name = event[1]
            size = event[2]
            group_sizes[name] = size
            spot = best_spot(chart_as_strings(), size)
            if spot is None:
                waitlist.append(name)
            else:
                seat_group(name, size, spot)
        elif action == "cancel":
            name = event[1]
            if name in seated:
                row_number, first_seat = seated[name]
                size = group_sizes[name]
                row = current_chart[row_number - 1]
                for seat_number in range(first_seat, first_seat + size):
                    row[seat_number - 1] = "O" # marks cancelled seats as open
                del seated[name] # removes the group's record
            elif name in waitlist:
                waitlist.remove(name)
            waitlist = attempt_waitlist()
    return (chart_as_strings(), seated, waitlist)


# -------- Level 5 --------
# One spot per show for a group that stays all night, with the fewest moves.
def marathon_plan(shows, size):
    
    def valid_spots(chart): #finds valid spots for every show
        spots = []
        for spot in all_spots(chart, size):
            row_number = spot[0][0]
            first_seat = spot[0][1]
            last_seat = spot[-1][1]
            row = chart[row_number - 1]
            has_space_before = first_seat == 1 or row[first_seat - 2] == "O"
            has_space_after = last_seat == len(row) or row[last_seat] == "O"
            if has_space_before and has_space_after:
                spots.append((row_number, first_seat))
        return spots
    
    def spot_distance(chart, spot): # calculates distance of a spot from center of the chart
        row_number, first_seat = spot
        row = chart[row_number - 1]
        last_seat = first_seat + size - 1
        middle_row = (len(chart) + 1) / 2
        middle_seat = (len(row) + 1) / 2
        group_middle = (first_seat + last_seat) / 2
        return abs(row_number - middle_row) + abs(group_middle - middle_seat)
    if not shows:
        return []
    spots_by_show = []
    for time, chart in shows: # find valid spots for each show
        spots = valid_spots(chart)
        if not spots:
            return None
        spots_by_show.append(spots)
    plans = {}
    first_chart = shows[0][1]
    for spot in spots_by_show[0]: # first show's spots
        plans[spot] = {
            "moves": 0,
            "distance": spot_distance(first_chart, spot),
            "path": [spot],
        }
    for show_number in range(1, len(shows)): # remaining shows
        chart = shows[show_number][1]
        next_plans = {}
        for spot in spots_by_show[show_number]: # valid spots for current show
            best_plan = None
            for previous_spot, previous_plan in plans.items(): #previous show plans iteration
                moves = previous_plan["moves"]
                if spot != previous_spot: # moves if spot changed
                    moves += 1
                distance = previous_plan["distance"] + spot_distance(chart, spot) # distance from center
                path = previous_plan["path"] + [spot]
                plan = {"moves": moves, "distance": distance, "path": path}
                if best_plan is None:
                    best_plan = plan
                elif plan["moves"] < best_plan["moves"]:
                    best_plan = plan
                elif plan["moves"] == best_plan["moves"] and plan["distance"] < best_plan["distance"]:
                    best_plan = plan
            next_plans[spot] = best_plan
        plans = next_plans
    best_plan = None
    for plan in plans.values(): # finds best plan across the final show's spots
        if best_plan is None: #make best plan 
            best_plan = plan
        elif plan["moves"] < best_plan["moves"]: # prefer plans with fewer moves
            best_plan = plan
        elif plan["moves"] == best_plan["moves"] and plan["distance"] < best_plan["distance"]: # prefer plans with shorter distance if moves are same
            best_plan = plan
    return best_plan["path"] 


if __name__ == "__main__":
    # Try your functions here.
    print(open_seats(CHART))
