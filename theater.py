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


# -------- Level 2 -------- #To-do 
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

# -------- Level 3 --------
# The (row, seat) of the leftmost seat of the best spot, or None.
# The README has the space rule, the distance rule and the tie rules.
def best_spot(chart, size):
    #To-do 


# -------- Level 4 --------
# Run a night of bookings and cancellations.
# Returns (final_chart, seated, waitlist).
def run_night(chart, events):
    #To-do 


# -------- Level 5 --------
# One spot per show for a group that stays all night, with the fewest moves.
def marathon_plan(shows, size):
    #To-do 


if __name__ == "__main__":
    # Try your functions here.
    print(open_seats(CHART))
