import numpy as np
from numpy import random


max_height: int = 10
mh: int = max_height
coin_merge_multiplier: int = 1
cmm: int = coin_merge_multiplier


# must be convex/decreasing or concave/increasing and positive for positive values
def f(x): return x**(-1)
def f_inverse(x): return x**(-1)


filename = 'CoinSort_Sample_Moves'


class Board:
    def __init__(self, stacks: list[list[int]], difficulty: float):
        # stacks is a list of stacks of height at most mh
        self.stacks: list[list[int]] = stacks
        # difficulty is a float between 0 and 1 exclusive
        self.difficulty: float = difficulty

    def __str__(self) -> str:
        padded_stacks: list[str] = [
            ['|   |'] * (mh - len(self.stacks[i]))
            + [f'| {coin} |' for coin in self.stacks[i]]
            + [f'col {i+1}']
            for i in range(len(self.stacks))]
        return str(np.array(padded_stacks).transpose())

    def __add__(self):
        return Board([[]] + self.stacks)

    def __len__(self) -> int:
        return len(self.stacks)

    def max_coin(self) -> int:
        if self.stacks == [[]] * len(self):
            return int(1)
        maxes: tuple[int] = (max(stack)
                             for stack in self.stacks if stack != [])
        return max(maxes)

    def make_move(self, i: int, j: int):
        new = Board([stack[:] for stack in self.stacks], self.difficulty)
        if i != j and 0 <= min(i, j) and max(i, j) < len(self.stacks):
            while new.stacks[i] != [] and len(new.stacks[j]) < mh:
                if new.stacks[j] != []:
                    if new.stacks[i][0] != new.stacks[j][0]:
                        break
                new.stacks[j] = [new.stacks[i].pop(0)] + new.stacks[j]
        return new

    def merge(self):
        new = Board([stack[:] for stack in self.stacks], self.difficulty)
        for i in range(len(new)):
            if new.stacks[i] != []:
                max_coin: int = max(new.stacks[i])
                if sum(new.stacks[i]) == max_coin * mh:
                    new.stacks[i] = [max_coin + 1] * cmm
        return new

    def deal(self):
        new = Board([stack[:] for stack in self.stacks], self.difficulty)
        mc: int = self.max_coin()
        y: float = mh / cmm
        for i in range(len(new)):
            new_coin_count: int = random.binomial(mh - len(new.stacks[i]),
                                                  self.difficulty)
            new_coin_val: int = np.random.choice(a=[j for j in range(1, mc + 1)],
                                                 p=[(j * (y - 1)**2 * y**(mc - j)) /
                                                    (y**(mc + 1) - (mc + 1) * (y - 1) - 1) for j in range(1, mc + 1)])
            new.stacks[i] = new_coin_count * \
                [int(new_coin_val)] + new.stacks[i]
        return new

stack_count: int = int(input('How many coin slots would you like (up to 9)? '))
difficulty_input: int = int(input('Please choose your difficulty (1 to 10): '))
# stack_count: int = 3
# difficulty_input: float = 1 

board: Board = Board(stacks=[[]] * stack_count,
                     difficulty=(difficulty_input - .5) / 10)
board = board.deal().merge()
print(board)


user_input = 0
if int(user_input) == 1:
    old_board = board
    board = board.deal().merge()
    print(board)
    print(f"move 0 : {int(np.floor(board.score()))}")
    l = len(board)
    i = 0
    while sum(map(len, board.stacks)) < mh * l:
        new_board = board.greedy_AI_move()
        if str(new_board) == str(board) or str(new_board) == str(old_board):
            print('deal')
            old_board = board
            board = board.deal().merge()
        else:
            old_board = board
            board = new_board
        print(board)
        print(f"move {i} : {int(np.floor(board.score()))}")
        i += 1

while True:
    user_input: str = input('Enter a move (e.g. 12 to move coins from column 1 to column 2, or \'deal\' to deal new coins, or \'merge\' to merge coins, or \'quit\' to exit): ')
    if user_input.lower() == 'quit':
        break
    if user_input.lower() == 'merge':
        board = board.merge()
    elif user_input.lower() == 'deal':
        board = board.deal()
    elif len(user_input) == 2:
        board = board.make_move(int(user_input[0])-1, int(user_input[1])-1)
    else:
        i = int(user_input)
        j = int(
            input(f'To which column would you like to move the coins from column {i}? '))
        board.make_move(i-1, j-1)
    print(board)









    def score(self) -> float:
        base_score: float = 0
        empty_cols: int = len(self)
        for stack in self.stacks:
            if stack != []:
                base_score += len(stack) * \
                    (mh / cmm)**(sum(stack) / len(stack) - 1)
                # * f_inverse(sum([f((mh / cmm)**(coin - 1)) for coin in stack]) / len(stack))
                empty_cols -= 1
        return base_score + empty_cols * mh - sum([abs(max(self.stacks[i]) - i - 1) for i in range(len(self)) if self.stacks[i] != []])


    def greedy_AI_move(self):
        # chooses the score-optimizing next move, choosing randomly among ties
        moves: list[tuple[int]] = [(i, j) for i in range(len(self)) if self.stacks[i] != []
                                   for j in range(len(self)) if len(self.stacks[j]) < mh and j != i
                                   and not (self.stacks[j] == []
                                            and sum(self.stacks[i]) == len(self.stacks[i]) * min(self.stacks[i]))]
        random.shuffle(moves)
        max_score: float = -np.inf
        best_board: Board = Board([stack[:]
                                  for stack in self.stacks], self.difficulty)
        best_move: tuple[int] = (-1, -1)
        scores: dict[tuple[int]: float] = {}
        for move in moves:
            i, j = move
            new_board: Board = self.make_move(i, j).merge()
            new_score: float = new_board.score()
            scores[(i+1, j+1)] = float(new_score)
            if new_score > max_score:
                best_board: Board = new_board
                best_move: tuple[int] = move
                max_score: float = new_score
        i, j = best_move
        # print(scores)
        print((i+1, j+1))
        return best_board.merge()