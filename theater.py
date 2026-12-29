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
    #To-Do


# -------- Level 5 --------
# One spot per show for a group that stays all night, with the fewest moves.
def marathon_plan(shows, size):
    #To-Do


if __name__ == "__main__":
    # Try your functions here.
    print(open_seats(CHART))
