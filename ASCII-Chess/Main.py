from pynput import keyboard
import sys
import os
import time
import threading

board_height = 8
board_width = 8
board = []
height_array = ["8", "7", "6", "5", "4", "3", "2", "1"]
width_array = ["A", "B", "C", "D", "E", "F", "G", "H"]
coord_lst = []
activeBoard = []
selectedCoords = [0, 0]
initCoords = [3, 3]
pieceSelected = False
flash_state = True
flash_timer = None
gameActive = True
playerTurn = "White"

def flash_tick():
    global flash_state, flash_timer
    if pieceSelected:
        flash_state = not flash_state
        printBoard()
        flash_timer = threading.Timer(0.5, flash_tick)
        flash_timer.start()

def start_flash():
    global flash_timer
    flash_timer = threading.Timer(0.5, flash_tick)
    flash_timer.start()

def stop_flash():
    global flash_timer, flash_state
    if flash_timer:
        flash_timer.cancel()
        flash_timer = None
    flash_state = True

def highlight(text):
    return f"\033[44m{text}\033[0m"

def on_press(key, injected):
    global selectedCoords
    global initCoords
    global activeBoard
    global pieceSelected
    
    if key == keyboard.Key.esc:
        # Stop listener
        return False
    if key == keyboard.Key.right:
        if selectedCoords[1] < 7:
            selectedCoords[1] += 1
            printBoard()
        else:
            pass
    if key == keyboard.Key.left:
        if selectedCoords[1] > 0:
            selectedCoords[1] -= 1
            printBoard()
        else:
            pass
    if key == keyboard.Key.up:
        if selectedCoords[0] > 0:
            selectedCoords[0] -= 1
            printBoard()
        else:
            pass
    if key == keyboard.Key.down:
        if selectedCoords[0] < 7:
            selectedCoords[0] += 1
            printBoard()
        else:
            pass
    if key == keyboard.Key.enter:
        global playerTurn
        global gameActive
        if activeBoard[initCoords[0]][initCoords[1]].cur_piece != activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece:
            if activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece != "Empty":
                if not pieceSelected:
                    if playerTurn == "White":
                        if activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece.color == "White":
                            playerTurn = "Black"
                            pieceSelected = True
                            initCoords = selectedCoords.copy()
                            start_flash()
                        else:
                            pass
                    else:
                        if activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece.color == "Black":
                            playerTurn = "White"
                            pieceSelected = True
                            initCoords = selectedCoords.copy()
                            start_flash()
                        else:
                            pass
                elif pieceSelected and activeBoard[initCoords[0]][initCoords[1]].cur_piece.pieceMove() == True:
                    if activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece.rank.rankName == "King":
                        if activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece.color == "White":
                            gameActive = False
                            printWinBoard("Black")
                        else:
                            gameActive = False
                            printWinBoard("White")
                    stop_flash()
                    activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece = \
                        activeBoard[initCoords[0]][initCoords[1]].cur_piece
                    activeBoard[initCoords[0]][initCoords[1]].cur_piece = "Empty"
                    pieceSelected = False
                    printBoard()
            else:
                if pieceSelected and activeBoard[initCoords[0]][initCoords[1]].cur_piece.pieceMove() == True:
                    stop_flash()
                    activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece = \
                        activeBoard[initCoords[0]][initCoords[1]].cur_piece
                    activeBoard[initCoords[0]][initCoords[1]].cur_piece = "Empty"
                    pieceSelected = False
                    printBoard()
        else:
            stop_flash()
            pieceSelected = False

def on_release(key, injected):
    pass
            



class playerClass:
    kingRemaining = True

    def __init__(self, color):
        self.color = color

#Class for spaces on the board
class boardSpace:
    char = "[ ]"

    def __init__(self, coords, cur_piece):
        self.coords = coords
        self.cur_piece = cur_piece

#Main chess piece class
class chessPiece:
    selected = False

    def __init__(self, cur_coords, rank, color):
        self.cur_coords = cur_coords
        self.rank = rank
        self.color = color
        self.rank.pieceColor = color
        if color == "Black":
            self.rank.char = f"\033[90m{self.rank.char}\033[0m"
        else:
            self.rank.char = f"\033[97m{self.rank.char}\033[0m"

    def pieceMove(self):
        if self.rank.moveLogic() == True:
            return True
        else:
            return False



#Rank classes
class pawnRank:
    global selectedCoords
    global initCoords
    char = "[P]"
    firstMove = True
    pieceColor = ""
    rankName = "Pawn"

    def moveLogic(self):
        if activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece == "Empty":
            if self.pieceColor == "Black":
                if self.firstMove:
                    if selectedCoords[0] - initCoords[0] == 1 and selectedCoords[1] - initCoords[1] == 0:
                        self.firstMove = False
                        return True
                    elif selectedCoords[0] - initCoords[0] == 2 and selectedCoords[1] - initCoords[1] == 0:
                        self.firstMove = False
                        return True
                    else:
                        return False
                if selectedCoords[0] - initCoords[0] == 1 and selectedCoords[1] - initCoords[1] == 0:
                    self.firstMove = False
                    return True
                else:
                    return False
            else:
                if self.firstMove:
                    if selectedCoords[0] - initCoords[0] == -1 and selectedCoords[1] - initCoords[1] == 0:
                        self.firstMove = False
                        return True
                    elif selectedCoords[0] - initCoords[0] == -2 and selectedCoords[1] - initCoords[1] == 0:
                        self.firstMove = False
                        return True
                    else:
                        return False
                if selectedCoords[0] - initCoords[0] == -1 and selectedCoords[1] - initCoords[1] == 0:
                    self.firstMove = False
                    return True
                else:
                    return False
        else:
            if self.pieceColor == "Black":
                if selectedCoords[0] - initCoords[0] == 1 and (selectedCoords[1] - initCoords[1] == 1 or selectedCoords[1] - initCoords[1] == -1) and activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece.color != activeBoard[initCoords[0]][initCoords[1]].cur_piece.color:
                    return True
                else:
                    return False
            else:
                if selectedCoords[0] - initCoords[0] == - 1 and (selectedCoords[1] - initCoords[1] == 1 or selectedCoords[1] - initCoords[1] == -1) and activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece.color != activeBoard[initCoords[0]][initCoords[1]].cur_piece.color:
                    return True
                else:
                    return False
            

class kingRank:
    char = "[K]"
    rankName = "King"
    pieceColor = ""

    def moveLogic(self):
        moveRangeX = selectedCoords[1] - initCoords[1]
        moveRangeY = selectedCoords[0] - initCoords[0]
        

        if moveRangeX > 1 or moveRangeY > 1:
            return False
        else:
            if activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece != "Empty":
                if activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece.color != activeBoard[initCoords[0]][initCoords[1]].cur_piece.color:
                    return True
                else:
                    return False
            else:
                return True
        

class queenRank:
    global selectedCoords
    global initCoords
    pieceColor = ""
    char = "[Q]"  
    rankName = "Queen"  

    

    def moveLogic(self):
        moveRangeX = selectedCoords[1] - initCoords[1]
        moveRangeY = selectedCoords[0] - initCoords[0]
            
        initX = initCoords[1]
        initY = initCoords[0]

        selX = selectedCoords[1]
        selY = selectedCoords[0]
        
        if activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece == "Empty":
            if selectedCoords[0] == initCoords[0]:
                moveRange = abs(selectedCoords[1] - initCoords[1])
                for x in range(moveRange - 1):
                    if initCoords[1] < selectedCoords[1]:
                        if activeBoard[initCoords[0]][initCoords[1] + (x + 1)].cur_piece != "Empty":
                            return False
                    else:
                        if activeBoard[initCoords[0]][initCoords[1] - (x + 1)].cur_piece != "Empty":
                            return False
                else:
                    return True
            elif selectedCoords[1] == initCoords[1]:
                moveRange = abs(selectedCoords[0] - initCoords[0])
                for x in range(moveRange - 1):
                    if initCoords[0] < selectedCoords[0]:
                        if activeBoard[initCoords[0] + (x + 1)][initCoords[1]].cur_piece != "Empty":
                            return False
                    else:
                        if activeBoard[initCoords[0] - (x + 1)][initCoords[1]].cur_piece != "Empty":
                            return False
                return True
            elif (initX != selX and initY != selY) and (abs(moveRangeX) == abs(moveRangeY)):
                if moveRangeX < 0 and moveRangeY < 0:
                    for x in range(abs(moveRangeX) - 1):
                        if activeBoard[initCoords[0] + ((x + 1) * -1)][initCoords[1] + ((x + 1) * -1)].cur_piece != "Empty":
                            return False
                    if activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece != "Empty":
                        if activeBoard[initCoords[0]][initCoords[1]].cur_piece.color != activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece.color:
                            return True
                    else:
                        return True
                elif moveRangeX < 0 and moveRangeY > 0:
                    for x in range(abs(moveRangeX) - 1):
                        if activeBoard[initCoords[0] + ((x + 1))][initCoords[1] + ((x + 1) * -1)].cur_piece != "Empty":
                            return False
                    if activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece != "Empty":
                        if activeBoard[initCoords[0]][initCoords[1]].cur_piece.color != activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece.color:
                            return True
                    else:
                        return True
                elif moveRangeX > 0 and moveRangeY < 0:
                    for x in range(abs(moveRangeX) - 1):
                        if activeBoard[initCoords[0] + ((x + 1) * -1)][initCoords[1] + ((x + 1))].cur_piece != "Empty":
                            return False
                    if activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece != "Empty":
                        if activeBoard[initCoords[0]][initCoords[1]].cur_piece.color != activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece.color:
                            return True
                    else:
                        return True
                else:
                    for x in range(abs(moveRangeX) - 1):
                        if activeBoard[initCoords[0] + ((x + 1))][initCoords[1] + ((x + 1))].cur_piece != "Empty":
                            return False
                    if activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece != "Empty":
                        if activeBoard[initCoords[0]][initCoords[1]].cur_piece.color != activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece.color:
                            return True
                    else:
                        return True
            else:
                return False
        else:
            if self.pieceColor != activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece.color:
                if selectedCoords[0] == initCoords[0]:
                    moveRange = abs(selectedCoords[1] - initCoords[1])
                    for x in range(moveRange - 1):
                        if initCoords[1] < selectedCoords[1]:
                            if activeBoard[initCoords[0]][initCoords[1] + (x + 1)].cur_piece != "Empty":
                                return False
                        else:
                            if activeBoard[initCoords[0]][initCoords[1] - (x + 1)].cur_piece != "Empty":
                                return False
                    else:
                        return True
                elif selectedCoords[1] == initCoords[1]:
                    moveRange = abs(selectedCoords[0] - initCoords[0])
                    for x in range(moveRange - 1):
                        if initCoords[0] < selectedCoords[0]:
                            if activeBoard[initCoords[0] + (x + 1)][initCoords[1]].cur_piece != "Empty":
                                return False
                        else:
                            if activeBoard[initCoords[0] - (x + 1)][initCoords[1]].cur_piece != "Empty":
                                return False
                    else:
                        return True
                else:
                    return False
            else:
                return False


class bishopRank:
    global selectedCoords
    global initCoords
    pieceColor = ""
    char = "[B]"
    rankName = "Bishop"

    def moveLogic(self):
        moveRangeX = selectedCoords[1] - initCoords[1]
        moveRangeY = selectedCoords[0] - initCoords[0]
        
        initX = initCoords[1]
        initY = initCoords[0]

        selX = selectedCoords[1]
        selY = selectedCoords[0]
        
        if (initX != selX and initY != selY) and (abs(moveRangeX) == abs(moveRangeY)):
            if moveRangeX < 0 and moveRangeY < 0:
                for x in range(abs(moveRangeX) - 1):
                    if activeBoard[initCoords[0] + ((x + 1) * -1)][initCoords[1] + ((x + 1) * -1)].cur_piece != "Empty":
                        return False
                if activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece != "Empty":
                    if activeBoard[initCoords[0]][initCoords[1]].cur_piece.color != activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece.color:
                        return True
                else:
                    return True
            elif moveRangeX < 0 and moveRangeY > 0:
                for x in range(abs(moveRangeX) - 1):
                    if activeBoard[initCoords[0] + ((x + 1))][initCoords[1] + ((x + 1) * -1)].cur_piece != "Empty":
                        return False
                if activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece != "Empty":
                    if activeBoard[initCoords[0]][initCoords[1]].cur_piece.color != activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece.color:
                        return True
                else:
                    return True
            elif moveRangeX > 0 and moveRangeY < 0:
                for x in range(abs(moveRangeX) - 1):
                    if activeBoard[initCoords[0] + ((x + 1) * -1)][initCoords[1] + ((x + 1))].cur_piece != "Empty":
                        return False
                if activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece != "Empty":
                    if activeBoard[initCoords[0]][initCoords[1]].cur_piece.color != activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece.color:
                        return True
                else:
                    return True
            else:
                for x in range(abs(moveRangeX) - 1):
                    if activeBoard[initCoords[0] + ((x + 1))][initCoords[1] + ((x + 1))].cur_piece != "Empty":
                        return False
                if activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece != "Empty":
                    if activeBoard[initCoords[0]][initCoords[1]].cur_piece.color != activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece.color:
                        return True
                else:
                    return True
        else:
            return False


class knightRank:
    global selectedCoords
    global initCoords
    pieceColor = ""
    char = "[k]"
    rankName = "Knight"

    def moveLogic(self):
        if selectedCoords[0] == initCoords[0] + 1 or selectedCoords[0] == initCoords[0] - 1:
            if selectedCoords[1] == initCoords[1] + 2 or selectedCoords[1] == initCoords[1] - 2:
                if activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece != "Empty":
                    if activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece.color != activeBoard[initCoords[0]][initCoords[1]].cur_piece.color:
                        return True
                    else:
                        return False
                else: 
                    return True
            else:
                return False
        elif selectedCoords[0] == initCoords[0] + 2 or selectedCoords[0] == initCoords[0] - 2:
            if selectedCoords[1] == initCoords[1] + 1 or selectedCoords[1] == initCoords[1] - 1:
                if activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece != "Empty":
                    if activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece.color != activeBoard[initCoords[0]][initCoords[1]].cur_piece.color:
                        return True
                    else:
                        return False
                else: 
                    return True
            else:
                return False
        else:
            return False


class rookRank:
    global selectedCoords
    global initCoords
    pieceColor = ""
    char = "[R]"
    rankName = "Rook"

    def moveLogic(self):
        if activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece == "Empty":
            if selectedCoords[0] == initCoords[0]:
                moveRange = abs(selectedCoords[1] - initCoords[1])
                for x in range(moveRange - 1):
                    if initCoords[1] < selectedCoords[1]:
                        if activeBoard[initCoords[0]][initCoords[1] + (x + 1)].cur_piece != "Empty":
                            return False
                    else:
                        if activeBoard[initCoords[0]][initCoords[1] - (x + 1)].cur_piece != "Empty":
                            return False
                else:
                    return True
            elif selectedCoords[1] == initCoords[1]:
                moveRange = abs(selectedCoords[0] - initCoords[0])
                for x in range(moveRange - 1):
                    if initCoords[0] < selectedCoords[0]:
                        if activeBoard[initCoords[0] + (x + 1)][initCoords[1]].cur_piece != "Empty":
                            return False
                    else:
                        if activeBoard[initCoords[0] - (x + 1)][initCoords[1]].cur_piece != "Empty":
                            return False
                return True
            else:
                return False
        else:
            if self.pieceColor != activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece.color:
                if selectedCoords[0] == initCoords[0]:
                    moveRange = abs(selectedCoords[1] - initCoords[1])
                    for x in range(moveRange - 1):
                        if initCoords[1] < selectedCoords[1]:
                            if activeBoard[initCoords[0]][initCoords[1] + (x + 1)].cur_piece != "Empty":
                                return False
                        else:
                            if activeBoard[initCoords[0]][initCoords[1] - (x + 1)].cur_piece != "Empty":
                                return False
                    else:
                        return True
                elif selectedCoords[1] == initCoords[1]:
                    moveRange = abs(selectedCoords[0] - initCoords[0])
                    for x in range(moveRange - 1):
                        if initCoords[0] < selectedCoords[0]:
                            if activeBoard[initCoords[0] + (x + 1)][initCoords[1]].cur_piece != "Empty":
                                return False
                        else:
                            if activeBoard[initCoords[0] - (x + 1)][initCoords[1]].cur_piece != "Empty":
                                return False
                    else:
                        return True
                else:
                    return False
            else:
                return False


#Build coordinate list
def build_coordLst():
    for x in height_array:
        for i in width_array:
            coord_lst.append(x + i)

#Assign initial pieces and empty spaces to lists
def initiate_activeBoard():
    lst8 = [boardSpace("",chessPiece("", rookRank(), "Black")), boardSpace("",chessPiece("", knightRank(), "Black")), boardSpace("",chessPiece("", bishopRank(), "Black")), boardSpace("",chessPiece("", kingRank(), "Black")), boardSpace("",chessPiece("", queenRank(), "Black")), boardSpace("",chessPiece("", bishopRank(), "Black")), boardSpace("",chessPiece("", knightRank(), "Black")), boardSpace("",chessPiece("", rookRank(), "Black"))]
    lst7 = [boardSpace("",chessPiece("", pawnRank(), "Black")) for i in range(len(width_array))]
    lst6 = [boardSpace("","Empty") for i in range(len(width_array))]
    lst5 = [boardSpace("","Empty") for i in range(len(width_array))]
    lst4 = [boardSpace("","Empty") for i in range(len(width_array))]
    lst3 = [boardSpace("","Empty") for i in range(len(width_array))]
    lst2 = [boardSpace("",chessPiece("", pawnRank(), "White")) for i in range(len(width_array))]
    lst1 = [boardSpace("",chessPiece("", rookRank(), "White")), boardSpace("",chessPiece("", knightRank(), "White")), boardSpace("",chessPiece("", bishopRank(), "White")), boardSpace("",chessPiece("", kingRank(), "White")), boardSpace("",chessPiece("", queenRank(), "White")), boardSpace("",chessPiece("", bishopRank(), "White")), boardSpace("",chessPiece("", knightRank(), "White")), boardSpace("",chessPiece("", rookRank(), "White"))]
    activeBoard = [lst8, lst7, lst6, lst5, lst4, lst3, lst2, lst1]
    return activeBoard

#Assign coordinates to board spaces
def set_coords(lst, lstNum):
    for i, space in enumerate(lst):
        space.coords = str(lstNum) + width_array[i]

#Display the board
def printRow(activeBoard, rowNum):
    for i, lst in enumerate(activeBoard):
        for j, space in enumerate(lst):
            if space.coords.startswith(rowNum):
                char = space.cur_piece.rank.char if space.cur_piece != "Empty" else space.char
                if [i, j] == selectedCoords and not pieceSelected:
                    char = highlight(char)
                if [i, j] == selectedCoords and pieceSelected:
                    if flash_state:
                        flash_char = activeBoard[initCoords[0]][initCoords[1]].cur_piece.rank.char
                        char = highlight(flash_char)
                    else:
                        if space.cur_piece != "Empty":
                            char = space.cur_piece.rank.char
                        else:
                            char = space.char
                sys.stdout.write(char + " ")
                if space.coords.endswith("H"):
                    print("\n", end="")

def printBoard():
    if gameActive:
        os.system('cls' if os.name == 'nt' else 'clear')
        for x in range(8):
            printRow(activeBoard, str(x + 1))
    
def printWinBoard(color):
    os.system('cls' if os.name == 'nt' else 'clear')
    sys.stdout.flush()
    for x in range(8):
        if color == "Black":
            sys.stdout.write("[B] [L] [A] [C] [K] [W] [I] [N] [S] [!]\n")
        else:
            sys.stdout.write("[W] [H] [I] [T] [E] [W] [I] [N] [S] [!]\n")

def main():
    global activeBoard
    
    
    listener = keyboard.Listener(
    on_press=on_press,
    on_release=on_release)
    
    build_coordLst()

    activeBoard = initiate_activeBoard()

    #Set coordinates for all board spaces
    for x in range(8):
        set_coords(activeBoard[x], x + 1)

    #Display the board
    printBoard()
        

    sys.stdout.flush()

    with keyboard.Listener(on_press=on_press, on_release=on_release) as listener:
        listener.join()
    

    

main()







