import collections
import heapq
import json


def round_winner(move1, move2):
    if move1 == move2:
        return 0
    if (move1 == 'R' and move2 == 'S') or (move1 == 'P' and move2 == 'R') or (move1 == 'S' and move2 == 'P'):
        return 1
    if (move1 == 'S' and move2 == 'R') or (move1 == 'R' and move2 == 'P') or (move1 == 'P' and move2 == 'S'):
        return 2
def mergesort(L, func = lambda p: (-p.score, p.name.lower())):
    # Base Case!
    if len(L) < 2:
        return list(L)
    # Divide!
    mid = len(L) // 2
    A = L[:mid]
    B = L[mid:]
    # Conquer!
    mergesort(A,func)
    mergesort(B,func)
    # Combine!
    merge(A, B, L, func)
    return list(L)
def merge(A, B, L, func):
    i = 0 # index into A
    j = 0 # index into B
    while i < len(A) and j < len(B):
        if func(A[i]) < func(B[j]):
            L[i+j] = A[i]
            i = i + 1
        else:
            L[i+j] = B[j]
            j = j + 1
    # Add any remaining elements once one list is empty
    L[i+j:] = A[i:] + B[j:]


class Player:
    def __init__(self, name : str):
        self.name = name
        self.score = 0
        self.volatile_score = 0 # per-game score, as opposed to cumulative
        self.games_won = 0
        self.games_played = 0

class Tournament:
    def __init__(self):
        self.p2 = None
        self.p1 = None
        self.leaderboard = {}
        self.challengers = collections.deque()
        self.undodog = []
    def add_player(self,name):
        if name.upper().strip() in self.leaderboard.keys():
            raise ValueError("Duplicate player")
        player = Player(name.strip())
        self.leaderboard[name.upper().strip()] = player
        self.challengers.append(name.upper().strip())
        return player
    def kill_player(self,name):
        if name.upper().strip() not in self.leaderboard.keys():
            raise ValueError("Nonexistent player")
        self.leaderboard.pop(name.upper().strip())
        self.challengers.remove(name.upper().strip())
        #they dissolve in the void after they are no longer referenced in the game
    def save(self, filename):
        savefile = {"players": {}, "challengers": ()}
        for uppername, player in self.leaderboard.items():
            savefile["players"][uppername] = {"name": player.name, "score": player.score, "games_won": player.games_won, "games_played": player.games_played}
        tempchallengers = []
        for i in (self.p1,self.p2):
            if i is not None:
                tempchallengers.insert(0,i.name.upper().strip())
        tempchallengers.extend(list(self.challengers))
        savefile["challengers"] = tuple(tempchallengers)
        with open(filename, "w") as f: json.dump(savefile, f)
    def load(self,filename):
        self.__init__()
        with open(filename) as f: data = json.load(f)
        for uppername, fakebaby in data["players"].items():
            tmpplayer = Player(fakebaby["name"])
            tmpplayer.score = fakebaby["score"]
            tmpplayer.games_won = fakebaby["games_won"]
            tmpplayer.games_played = fakebaby["games_played"]
            self.leaderboard[uppername] = tmpplayer
        self.challengers.extend(data["challengers"])
    def start_game(self):
        if self.p1 is None:
            self.p1 = self.leaderboard[self.challengers.popleft()]
        if self.p2 is None:
            self.p2 = self.leaderboard[self.challengers.popleft()]
        self.p1.volatile_score = 0
        self.p2.volatile_score = 0
    def play_round(self, move1, move2):
        for i in (move1, move2):
            if i not in ('R', 'P', 'S'): raise ValueError("Invalid move")
        win_val = round_winner(move1, move2)
        if win_val == 0:
            self.undodog.append(None)
            return "Nobody"
        elif win_val == 1:
            self.p1.score += 1
            self.p1.volatile_score += 1
            self.undodog.append(self.p1)
            return self.p1.name
        elif win_val == 2:
            self.p2.score += 1
            self.p2.volatile_score += 1
            self.undodog.append(self.p2)
            return self.p2.name
    def end_game(self,p1won : bool,tied : bool):
        self.p1.games_played += 1
        self.p2.games_played += 1
        self.p1.volatile_score = 0
        self.p2.volatile_score = 0
        if p1won:
            self.challengers.append(self.p2.name.upper().strip())
            self.p2 = None
            if not tied: self.p1.games_won += 1
        else:
            self.challengers.append(self.p1.name.upper().strip())
            self.p1 = None
            if not tied: self.p2.games_won += 1
        self.undodog = []
    def undo_last_round(self):
        revertmypoint = self.undodog.pop()
        if revertmypoint is not None:
            revertmypoint.score -= 1
            revertmypoint.volatile_score -= 1
    def by_name(self):
        return sorted(self.leaderboard.values(), key=lambda p: p.name.lower())
    def by_score(self):
        return mergesort(list(self.leaderboard.values()))
    def top_k(self,k):
        hq = []
        pq = []
        for p in self.by_name():
            hq.append((-p.score, p.name.lower(),p.name))
        heapq.heapify(hq)
        for i in range(min(k, len(hq))):
            heaphelper = heapq.heappop(hq)
            pq.append(self.find_player(heaphelper[2]))
        return pq
    def find_player(self,name):
        L = self.by_name()
        left, right = 0, len(L)
        while right - left > 1:
            median = (right + left) // 2
            if name < L[median].name:
                right = median
            else:
                left = median
        if right > left and L[left].name == name:
            return L[left]
        try:
            try:
                raise ValueError("Name not found. Did you mean " + L[left].name + " or " + L[right].name + "?")
            except IndexError:
                raise ValueError("Name not found. Did you mean " + L[left].name + "?")
        except IndexError:
            raise ValueError("No names found.")

# Command-line interface begins here
def main_playnext(tourney):
    tourney.start_game()
    rnd = 1
    while rnd <= 10:
        glitcher = True
        print("Round", rnd)
        print(tourney.p1.volatile_score, "|", tourney.p2.volatile_score)
        try:
            m1 = input(tourney.p1.name + ", enter your move: ")
            m2 = input(tourney.p2.name + ", enter your move: ")
            continuer = False
            for i in (m1, m2):
                if i.upper() == 'U':
                    try:
                        tourney.undo_last_round()
                        print("Undoing!")
                        rnd -= 1
                        continuer = True
                        break
                    except IndexError:
                        print("Nothing to undo!")
                        continuer = True
                        break
            if continuer: continue
            print(tourney.play_round(m1.upper(), m2.upper()) + " wins")
            rnd += 1
        except ValueError as vx:
            print(vx)
            continue
    if tourney.p1.volatile_score == tourney.p2.volatile_score:
        print("Both players tie this round. " + tourney.p1.name + " stays to play again out of tradition.")
    elif tourney.p1.volatile_score > tourney.p2.volatile_score:
        print(tourney.p1.name + " wins, giving them " + str(tourney.p1.score) + " total points.")
    else:
        print(tourney.p2.name + " wins, giving them " + str(tourney.p2.score) + " total points.")
    tourney.end_game(tourney.p1.volatile_score >= tourney.p2.volatile_score, tourney.p1.volatile_score == tourney.p2.volatile_score)

def main_showboard(arr):
    for player in arr:
        print(player.name + ": " + str(player.score) + " points, " + str(player.games_won) + " out of " + str(player.games_played) + " games won")

def main():
    tourney = Tournament()
    quitted = False
    while not quitted:
        print("""
    P:Play next game, 
    A:Add player, 
    R:Remove player,
    L:Load, 
    S:Save, 
    B:Show leaderboard, 
    T:Top players, 
    F:Find player, 
    Q:Quit""")
        action = input("> ")[0].upper()
        match action:
            case 'P':
                if len(tourney.leaderboard) == 0:
                    print("No, no, no! You can't start a TOURNAMENT without PLAYERs!")
                elif len(tourney.leaderboard) == 1:
                    print("Player 1 wins by default!")
                    print("(Not really, you still have to add a second player)")
                elif len(tourney.leaderboard) < 5:
                    print("Actually, you need 5 or more players. Mandates and such.")
                else:
                    main_playnext(tourney)
            case 'A':
                namer = input("Enter player name: ")
                try:
                    tourney.add_player(namer)
                except ValueError as v:
                    print("Error: ", v)
            case 'R':
                namer = input("Enter player name: ")
                try:
                    tourney.kill_player(namer)
                except ValueError as v:
                    print("Error: ", v)
            case 'L':
                file = input("Enter source file: ")
                try:
                    tourney.load(file)
                except Exception as v:
                    print(v)
            case 'S':
                file = input("Enter destination file: ")
                try:
                    tourney.save(file)
                except Exception as v:
                    print(v)
            case 'B':
                print("""
Which view do you want?
    N:Sorted by Name
    S:Sorted by Score
    B:Sorted both ways""")
                inp = input(">")[0].upper()
                match inp:
                    case 'N':
                        main_showboard(tourney.by_name())
                    case 'S':
                        main_showboard(tourney.by_score())
                    case 'B':
                        main_showboard(tourney.by_name())
                        print("------")
                        main_showboard(tourney.by_score())
                    case _:
                        print("Sorry, I didn't quite understand that. Try responding with a single key press next time.")
            case 'T':
                kay = int(input("How many top players to retrieve: "))
                main_showboard(list(tourney.top_k(kay)))
            case 'F':
                nam = input("Enter player name: ")
                try:
                    main_showboard([tourney.find_player(nam)])
                except ValueError as ve:
                    print(ve)
            case 'Q':
                print("Goodbye!")
                quitted = True
            case _:
                print("Re-read the list of ACTIONs below, and choose one of them.")

if __name__ == '__main__':
    print("Welcome to the Rock Paper Scissors tournament program! Pick an action from the list below.")
    main()