import time
import pygame
import matplotlib.pyplot as plt

from copy import deepcopy

RED = (255,0,0)
WHITE = (255, 255, 255)

FPS = 60

WIDTH, HEIGHT = 800, 800
ROWS, COLS = 8, 8
SQUARE_SIZE = WIDTH//COLS

# rgb
RED = (255, 0, 0)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (0, 0, 255)
GREY = (128,128,128)

FPS = 60

def get_row_col_from_mouse(pos):
    x, y = pos
    row = y // SQUARE_SIZE
    col = x // SQUARE_SIZE
    return row, col

class Piece:
    PADDING = 15
    OUTLINE = 2

    def __init__(self, row, col, color):
        self.row = row
        self.col = col
        self.color = color
        self.king = False
        self.x = 0
        self.y = 0
        self.calc_pos()

    def calc_pos(self):
        self.x = SQUARE_SIZE * self.col + SQUARE_SIZE // 2
        self.y = SQUARE_SIZE * self.row + SQUARE_SIZE // 2

    def make_king(self):
        self.king = True

    def draw(self, win):
        radius = SQUARE_SIZE//2 - self.PADDING
        pygame.draw.circle(win, GREY, (self.x, self.y), radius + self.OUTLINE)
        pygame.draw.circle(win, self.color, (self.x, self.y), radius)
        if self.king:
            win.blit(CROWN, (self.x - CROWN.get_width()//2, self.y - CROWN.get_height()//2))

    def move(self, row, col):
        self.row = row
        self.col = col
        self.calc_pos()

    def __repr__(self):
        return str(self.color)

    def copy(self):
        new_piece = Piece(self.row, self.col, self.color)
        new_piece.king = self.king
        return new_piece

class Board:
    def __init__(self):
        self.board = []
        self.red_left = self.white_left = 12
        self.red_kings = self.white_kings = 0
        self.create_board()

    def draw_squares(self, win):
        win.fill(BLACK)
        for row in range(ROWS):
            for col in range(row % 2, COLS, 2):
                pygame.draw.rect(win, RED, (row*SQUARE_SIZE, col *SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))

    def evaluate(self):
        """
        TODO:
        Evaluation from WHITE's perspective:
        > 0  => White is better
        < 0  => Red is better
        ~ 0  => Equal
        Students must experiment with different hueristics to improve the evaluation function.
        """

        if self.white_left <= 0: return -float('inf')
        if self.red_left <= 0: return float('inf')

        score = 0
        score += (self.white_left - self.red_left)*1.5
        score += (self.white_kings - self.red_kings)*5.0

        for row in range(ROWS):
            for col in range(COLS):
                piece = self.board[row][col]
                if piece != 0:
                    mult = 1 if piece.color == WHITE else -1

                    dist_to_king = row if piece.color == WHITE else (ROWS - 1 - row)
                    score += mult * (dist_to_king * 0.2)

                    if 2 <= col <= 5:
                        score += mult * 0.3

                    if col == 0 or col == 7:
                        score += mult * 0.4

                    if piece.color == WHITE and row == 0:
                        score += 0.5
                    elif piece.color == RED and row == ROWS - 1:
                        score -= 0.5

        return score


    def get_all_pieces(self, color):
        pieces = []
        for row in self.board:
            for piece in row:
                if piece != 0 and piece.color == color:
                    pieces.append(piece)
        return pieces

    def move(self, piece, row, col):
        self.board[piece.row][piece.col], self.board[row][col] = self.board[row][col], self.board[piece.row][piece.col]
        piece.move(row, col)

        if row == ROWS - 1 or row == 0:
            piece.make_king()
            if piece.color == WHITE:
                self.white_kings += 1
            else:
                self.red_kings += 1 

    def get_piece(self, row, col):
        return self.board[row][col]

    def create_board(self):
        for row in range(ROWS):
            self.board.append([])
            for col in range(COLS):
                if col % 2 == ((row +  1) % 2):
                    if row < 3:
                        self.board[row].append(Piece(row, col, WHITE))
                    elif row > 4:
                        self.board[row].append(Piece(row, col, RED))
                    else:
                        self.board[row].append(0)
                else:
                    self.board[row].append(0)

    def draw(self, win):
        self.draw_squares(win)
        for row in range(ROWS):
            for col in range(COLS):
                piece = self.board[row][col]
                if piece != 0:
                    piece.draw(win)

    def remove(self, pieces):
        for piece in pieces:
            if piece:
                self.board[piece.row][piece.col] = 0

                if piece.color == RED:
                    self.red_left -= 1
                    if piece.king:
                        self.red_kings -= 1
                else:
                    self.white_left -= 1
                    if piece.king:
                        self.white_kings -= 1

    def winner(self):
        if self.red_left <= 0:
            return WHITE
        if self.white_left <= 0:
            return RED
        return None

    def get_valid_moves(self, piece):
        """
        Get all valid moves for a given piece as:
        { (row, col): [list of captured pieces] }.
        """
        moves = {}
        left = piece.col - 1
        right = piece.col + 1
        row = piece.row

        if piece.color == RED or piece.king:
            moves.update(self._traverse_left(row -1, max(row-3, -1), -1, piece.color, left))
            moves.update(self._traverse_right(row -1, max(row-3, -1), -1, piece.color, right))
        if piece.color == WHITE or piece.king:
            moves.update(self._traverse_left(row +1, min(row+3, ROWS), 1, piece.color, left))
            moves.update(self._traverse_right(row +1, min(row+3, ROWS), 1, piece.color, right))

        return moves

    def copy(self):
        new_board = Board.__new__(Board)

        new_board.red_left = self.red_left
        new_board.white_left = self.white_left
        new_board.red_kings = self.red_kings
        new_board.white_kings = self.white_kings

        new_board.board = []
        for row in self.board:
            new_row = []
            for piece in row:
                if isinstance(piece, Piece):
                    new_row.append(piece.copy())
                else:
                    new_row.append(0)
            new_board.board.append(new_row)

        return new_board

    def _traverse_left(self, start, stop, step, color, left, skipped=[]):
        moves = {}
        last = []
        for r in range(start, stop, step):
            if left < 0:
                break

            current = self.board[r][left]
            if current == 0:
                if skipped and not last:
                    break
                elif skipped:
                    moves[(r, left)] = last + skipped
                else:
                    moves[(r, left)] = last

                if last:
                    if step == -1:
                        row = max(r-3, 0)
                    else:
                        row = min(r+3, ROWS)
                    moves.update(self._traverse_left(r+step, row, step, color, left-1,skipped=last))
                    moves.update(self._traverse_right(r+step, row, step, color, left+1,skipped=last))
                break
            elif current.color == color:
                break
            else:
                last = [current]

            left -= 1

        return moves

    def _traverse_right(self, start, stop, step, color, right, skipped=[]):
        moves = {}
        last = []
        for r in range(start, stop, step):
            if right >= COLS:
                break

            current = self.board[r][right]
            if current == 0:
                if skipped and not last:
                    break
                elif skipped:
                    moves[(r,right)] = last + skipped
                else:
                    moves[(r, right)] = last

                if last:
                    if step == -1:
                        row = max(r-3, 0)
                    else:
                        row = min(r+3, ROWS)
                    moves.update(self._traverse_left(r+step, row, step, color, right-1,skipped=last))
                    moves.update(self._traverse_right(r+step, row, step, color, right+1,skipped=last))
                break
            elif current.color == color:
                break
            else:
                last = [current]

            right += 1

        return moves

class Game:
    def __init__(self, win):
        self._init()
        self.win = win

    def update(self):
        self.board.draw(self.win)
        self.draw_valid_moves(self.valid_moves)
        pygame.display.update()

    def _init(self):
        self.selected = None
        self.board = Board()
        self.turn = RED
        self.valid_moves = {}

    def winner(self):
        piece_winner = self.board.winner()
        if piece_winner is not None:
            return piece_winner

        moves = 0
        for p in self.board.get_all_pieces(self.turn):
            moves += len(self.board.get_valid_moves(p))

        if moves == 0:
            return WHITE if self.turn == RED else RED

        return None

    def reset(self):
        self._init()

    def select(self, row, col):
        if self.selected:
            result = self._move(row, col)
            if not result:
                self.selected = None
                self.select(row, col)

        piece = self.board.get_piece(row, col)
        if piece != 0 and piece.color == self.turn:
            self.selected = piece
            self.valid_moves = self.board.get_valid_moves(piece)
            return True

        return False

    def _move(self, row, col):
        piece = self.board.get_piece(row, col)

        if self.selected and piece == 0 and (row, col) in self.valid_moves:
            self.board.move(self.selected, row, col)
            skipped = self.valid_moves[(row, col)]

            if skipped:
                self.board.remove(skipped)

                new_moves = self.board.get_valid_moves(self.selected)
                jump_moves = {m: s for m, s in new_moves.items() if s}

                if jump_moves:
                    self.valid_moves = jump_moves
                    return True

            self.change_turn()

        else:
            return False

        return True

    def draw_valid_moves(self, moves):
        for move in moves:
            row, col = move
            pygame.draw.circle(self.win, BLUE, (col * SQUARE_SIZE + SQUARE_SIZE//2, row * SQUARE_SIZE + SQUARE_SIZE//2), 15)

    def change_turn(self):
        self.valid_moves = {}
        if self.turn == RED:
            self.turn = WHITE
        else:
            self.turn = RED

    def get_board(self):
        return self.board

    def ai_move(self, board):
        self.board = board
        self.change_turn()

# GIVEN HELPER FUNCTIONS FOR YOUR TO USE IN YOUR MINIMAX IMPLIMENTATION

def simulate_move(piece, move, board, skip):
    """
    Simulate moving 'piece' to 'move' on a cloned board, including captures.
    This is used by the search to explore future positions.
    """
    board.move(piece, move[0], move[1])
    if skip:
        board.remove(skip)

    return board


def get_all_moves(board, color):
    """
    Generate all possible next board positions for 'color'.
    """
    moves = []

    for piece in board.get_all_pieces(color):
        valid_moves = board.get_valid_moves(piece)
        for move, skip in valid_moves.items():
            temp_board = board.copy()
            temp_piece = temp_board.get_piece(piece.row, piece.col)
            new_board = simulate_move(temp_piece, move, temp_board, skip)
            moves.append(new_board)

    return moves

# ================================

# ================================
# Requirements:
# - max_player: True => WHITE is the maximizing player
# - max_player: False => RED is the minimizing player
# - Use Board.evaluate() as the heuristic evaluation function.
# - Use get_all_moves(board, color) to get next positions.

def minimax(position, depth, max_player):
    if depth == 0 or position.winner() is not None:
        return position.evaluate(), position

    if max_player:
        max_eval = float('-inf')
        best_move = None
        moves = get_all_moves(position, WHITE)

        if len(moves) == 0:
            return position.evaluate(), position

        for move in moves:
            evaluation = minimax(move, depth - 1, False)[0]
            if evaluation > max_eval:
                max_eval = evaluation
                best_move = move

        return max_eval, best_move

    else:
        min_eval = float('inf')
        best_move = None
        moves = get_all_moves(position, RED)

        if len(moves) == 0:
            return position.evaluate(), position

        for move in moves:
            evaluation = minimax(move, depth - 1, True)[0]
            if evaluation < min_eval:
                min_eval = evaluation
                best_move = move

        return min_eval, best_move

# ======================================

# ======================================
# Implement minimax_alpha_beta with:
# - Same behavior as minimax, but with pruning using (alpha, beta).
# - alpha: best value that the maximizer currently can guarantee.
# - beta : best value that the minimizer currently can guarantee.
# - Prune (break early) as seen in your course materials.


def minimax_alpha_beta(position, depth, alpha, beta, max_player):
    if depth == 0 or position.winner() is not None:
        return position.evaluate(), position

    if max_player: 
        max_eval = float('-inf')
        best_move = None
        moves = get_all_moves(position, WHITE)

        if len(moves) == 0:
            return position.evaluate(), position

        for move in moves:
            evaluation = minimax_alpha_beta(move, depth - 1, alpha, beta, False)[0]

            if evaluation > max_eval:
                max_eval = evaluation
                best_move = move

            alpha = max(alpha, evaluation)
            if beta <= alpha:
                break

        return max_eval, best_move

    else: 
        min_eval = float('inf')
        best_move = None
        moves = get_all_moves(position, RED)

        if len(moves) == 0:
            return position.evaluate(), position

        for move in moves:
            evaluation = minimax_alpha_beta(move, depth - 1, alpha, beta, True)[0]

            if evaluation < min_eval:
                min_eval = evaluation
                best_move = move

            beta = min(beta, evaluation)
            if beta <= alpha:
                break

        return min_eval, best_move

pygame.init()
CROWN = pygame.transform.scale(pygame.image.load('assets/crown.png'), (44, 25))

FPS = 60

WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption('Checkers')
run = True
clock = pygame.time.Clock()
game = Game(WIN)

SEARCH_DEPTH = 4  # Experiment with this depth to see how it affects the game's performance and choose what you deem best.

# ALSO MAKE SURE TO HAVE A MAIN VERSION WITH ALPHA BETA PRUNING SO WE CAN GRADE YOU BASED ON IT!

while run:
    clock.tick(FPS)

    if game.turn == WHITE:
        # AI plays as WHITE using alpha-beta pruning
        _, new_board = minimax_alpha_beta(
            game.get_board(),
            depth=SEARCH_DEPTH,
            alpha=float('-inf'),
            beta=float('inf'),
            max_player=True
        )
        game.ai_move(new_board)

    if game.winner() is not None:
        print("Winner:", "WHITE" if game.winner() == WHITE else "RED")
        run = False

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            pos = pygame.mouse.get_pos()
            row, col = get_row_col_from_mouse(pos)
            game.select(row, col)

    game.update()

pygame.quit()