from pynput import keyboard
import sys
import os
import time
import threading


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
        #If initial piece does NOT equal highlighted piece
        if activeBoard[initCoords[0]][initCoords[1]].cur_piece != activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece:
            #If highlighted space is NOT empty
            if activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece != "Empty":
                #If there is no piece selected
                if not pieceSelected:
                    #If it is white players turn
                    if playerTurn == "White":
                        #If highlighted piece color equals white
                        if activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece.color == "White":
                            pieceSelected = True
                            initCoords = selectedCoords.copy()
                            start_flash()
                        else:
                            pass
                    #If it is black players turn
                    else:
                        #If highlighted piece color equals black
                        if activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece.color == "Black":
                            pieceSelected = True
                            initCoords = selectedCoords.copy()
                            start_flash()
                        else:
                            pass
                #If there is a piece selected and the pieceMove method returns true
                elif pieceSelected and activeBoard[initCoords[0]][initCoords[1]].cur_piece.pieceMove() == True:
                    #If highlighted piece is a king piece
                    if activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece.rank.rankName == "King":
                        #Black win logic
                        if activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece.color == "White":
                            gameActive = False
                            printWinBoard("Black")
                            return
                        #White win logic
                        else:
                            gameActive = False
                            printWinBoard("White")
                            return
                    if playerTurn == "White":
                        playerTurn = "Black"
                    else:
                        playerTurn = "White"
                    stop_flash()
                    activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece = \
                        activeBoard[initCoords[0]][initCoords[1]].cur_piece
                    activeBoard[initCoords[0]][initCoords[1]].cur_piece = "Empty"
                    pieceSelected = False
                    printBoard()
            #If highlighted space is empty
            else:
                #If there is a piece selected and the pieceMove method returns true
                if pieceSelected and activeBoard[initCoords[0]][initCoords[1]].cur_piece.pieceMove() == True:
                    stop_flash()
                    if playerTurn == "White":
                        playerTurn = "Black"
                    else:
                        playerTurn = "White"
                    activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece = \
                        activeBoard[initCoords[0]][initCoords[1]].cur_piece
                    activeBoard[initCoords[0]][initCoords[1]].cur_piece = "Empty"
                    pieceSelected = False
                    printBoard()
        #If initial piece is the same piece as highlighted space
        else:
            stop_flash()
            pieceSelected = False

def on_release(key, injected):
    pass
            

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
        elif moveRangeX < -1 or moveRangeY < -1:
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
        
        #If highlighted space equals empty
        if activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece == "Empty":
            #If the first value in highlighted coords is equal to the first value in initial coords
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
            #If the second value in highlighted coords is equal to the first value in initial coords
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
                            return False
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
                            return False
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
                            return False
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
                            return False
                    else:
                        return True
            else:
                return False
        #If highlighted space does NOT equal empty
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
                #If the second value in highlighted coords is equal to the first value in initial coords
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
                                return False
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
                                return False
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
                                return False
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
        
        #If initial x does NOT equal highlighted x AND initial y does NOT equal highlighted y   AND   the absolute x move range does NOT equal the absolute y move range
        if (initX != selX and initY != selY) and (abs(moveRangeX) == abs(moveRangeY)):
            #If move range x and move range y are greater than zero
            if moveRangeX < 0 and moveRangeY < 0:
                for x in range(abs(moveRangeX) - 1):
                    if activeBoard[initCoords[0] + ((x + 1) * -1)][initCoords[1] + ((x + 1) * -1)].cur_piece != "Empty":
                        return False
                if activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece != "Empty":
                    if activeBoard[initCoords[0]][initCoords[1]].cur_piece.color != activeBoard[selectedCoords[0]][selectedCoords[1]].cur_piece.color:
                        return True
                    else:
                        return False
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
                        return False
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
                        return False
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
                        return False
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
    lst8 = [boardSpace("",chessPiece("", rookRank(), "Black")), boardSpace("",chessPiece("", knightRank(), "Black")), boardSpace("",chessPiece("", bishopRank(), "Black")), boardSpace("",chessPiece("", queenRank(), "Black")), boardSpace("",chessPiece("", kingRank(), "Black")), boardSpace("",chessPiece("", bishopRank(), "Black")), boardSpace("",chessPiece("", knightRank(), "Black")), boardSpace("",chessPiece("", rookRank(), "Black"))]
    lst7 = [boardSpace("",chessPiece("", pawnRank(), "Black")) for i in range(len(width_array))]
    lst6 = [boardSpace("","Empty") for i in range(len(width_array))]
    lst5 = [boardSpace("","Empty") for i in range(len(width_array))]
    lst4 = [boardSpace("","Empty") for i in range(len(width_array))]
    lst3 = [boardSpace("","Empty") for i in range(len(width_array))]
    lst2 = [boardSpace("",chessPiece("", pawnRank(), "White")) for i in range(len(width_array))]
    lst1 = [boardSpace("",chessPiece("", rookRank(), "White")), boardSpace("",chessPiece("", knightRank(), "White")), boardSpace("",chessPiece("", bishopRank(), "White")), boardSpace("",chessPiece("", queenRank(), "White")), boardSpace("",chessPiece("", kingRank(), "White")), boardSpace("",chessPiece("", bishopRank(), "White")), boardSpace("",chessPiece("", knightRank(), "White")), boardSpace("",chessPiece("", rookRank(), "White"))]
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
    global activeBoard
    global gameActive
    os.system('cls' if os.name == 'nt' else 'clear')
    for x in range(8):
        if color == "Black":
            sys.stdout.write("[B] [L] [A] [C] [K] [W] [I] [N] [S] [!]\n")
            time.sleep(.5)
        else:
            sys.stdout.write("[W] [H] [I] [T] [E] [W] [I] [N] [S] [!]\n")
            time.sleep(.5)
    sys.stdout.flush()
    gameActive = True
    startGame()

def startGame():
    global activeBoard
    global pieceSelected
    global selectedCoords
    global initCoords
    global playerTurn

    selectedCoords = [0, 0]
    initCoords = [3, 3]
    playerTurn = "White"

    pieceSelected = False
    
    
    activeBoard = initiate_activeBoard()

    #Set coordinates for all board spaces
    for x in range(8):
        set_coords(activeBoard[x], x + 1)
    
    printBoard()
    with keyboard.Listener(on_press=on_press, on_release=on_release) as listener:
        listener.join()

def main():
    global activeBoard
    
    build_coordLst()
    
    startGame()
    
    sys.stdout.flush()

    
    

    

main()







