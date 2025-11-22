import pygame
import sys

# --- Initialization ---
pygame.init()
pygame.mixer.init() # Initialize the sound mixer

# --- Constants ---
LINE_WIDTH = 10
BOARD_ROWS, BOARD_COLS = 3, 3
CROSS_WIDTH = 25
CIRCLE_WIDTH = 15

# --- Colors (RGB) ---
BG_COLOR = (28, 170, 156)
LINE_COLOR = (23, 145, 135)
CIRCLE_COLOR = (239, 231, 200)
CROSS_COLOR = (66, 66, 66)
WIN_LINE_COLOR = (255, 0, 0)
TEXT_COLOR = (255, 255, 255)

# --- Screen Setup ---
screen_width, screen_height = 400, 500 # Increased height for messages
screen = pygame.display.set_mode((screen_width, screen_height), pygame.RESIZABLE)
pygame.display.set_caption("Tic-Tac-Toe")

# --- Font Setup ---
font = pygame.font.Font(None, 40)

# --- Sound Effects (with error handling) ---
try:
    click_sound = pygame.mixer.Sound('click.wav')
    win_sound = pygame.mixer.Sound('win.wav')
    tie_sound = pygame.mixer.Sound('tie.wav')
except pygame.error:
    print("Warning: Sound files ('click.wav', 'win.wav', 'tie.wav') not found. Game will run without sound.")
    click_sound, win_sound, tie_sound = None, None, None

# --- Game Variables ---
board = [[" " for _ in range(BOARD_COLS)] for _ in range(BOARD_ROWS)]
current_player = "X"
game_over = False
winner = None
win_info = None # Stores win type and index, e.g., ('row', 1)

# --- Functions ---
def draw_lines(width, height, square_size):
    """Draws the grid lines for the board."""
    screen.fill(BG_COLOR)
    pygame.draw.line(screen, LINE_COLOR, (0, square_size), (width, square_size), LINE_WIDTH)
    pygame.draw.line(screen, LINE_COLOR, (0, 2 * square_size), (width, 2 * square_size), LINE_WIDTH)
    pygame.draw.line(screen, LINE_COLOR, (square_size, 0), (square_size, height), LINE_WIDTH)
    pygame.draw.line(screen, LINE_COLOR, (2 * square_size, 0), (2 * square_size, height), LINE_WIDTH)

def draw_figures(square_size):
    """Draws the X's and O's on the board."""
    circle_radius = int(square_size / 2 * 0.7)
    for row in range(BOARD_ROWS):
        for col in range(BOARD_COLS):
            center_x = int(col * square_size + square_size / 2)
            center_y = int(row * square_size + square_size / 2)
            if board[row][col] == 'O':
                pygame.draw.circle(screen, CIRCLE_COLOR, (center_x, center_y), circle_radius, CIRCLE_WIDTH)
            elif board[row][col] == 'X':
                padding = square_size / 4
                pygame.draw.line(screen, CROSS_COLOR, (center_x - padding, center_y - padding), (center_x + padding, center_y + padding), CROSS_WIDTH)
                pygame.draw.line(screen, CROSS_COLOR, (center_x + padding, center_y - padding), (center_x - padding, center_y + padding), CROSS_WIDTH)

def draw_hover_figure(square_size):
    """Draws a semi-transparent figure when hovering over an empty square."""
    mouseX, mouseY = pygame.mouse.get_pos()
    board_size = min(screen.get_width(), screen.get_height())
    if mouseY < board_size:
        hover_row = mouseY // square_size
        hover_col = mouseX // square_size
        if 0 <= hover_row < BOARD_ROWS and 0 <= hover_col < BOARD_COLS and board[hover_row][hover_col] == " ":
            transparent_surface = pygame.Surface((square_size, square_size), pygame.SRCALPHA)
            color = (*CIRCLE_COLOR, 100) if current_player == 'O' else (*CROSS_COLOR, 100)
            circle_radius = int(square_size / 2 * 0.7)
            if current_player == 'O':
                pygame.draw.circle(transparent_surface, color, (square_size // 2, square_size // 2), circle_radius, CIRCLE_WIDTH)
            else:
                padding = square_size / 4
                pygame.draw.line(transparent_surface, color, (padding, padding), (square_size - padding, square_size - padding), CROSS_WIDTH)
                pygame.draw.line(transparent_surface, color, (square_size - padding, padding), (padding, square_size - padding), CROSS_WIDTH)
            screen.blit(transparent_surface, (hover_col * square_size, hover_row * square_size))

def check_winner(board):
    """Checks for a winner and returns the winner and the winning line info."""
    for i in range(BOARD_ROWS):
        if board[i][0] == board[i][1] == board[i][2] and board[i][0] != " ":
            return board[i][0], ('row', i)
    for i in range(BOARD_COLS):
        if board[0][i] == board[1][i] == board[2][i] and board[0][i] != " ":
            return board[0][i], ('col', i)
    if board[0][0] == board[1][1] == board[2][2] and board[0][0] != " ":
        return board[0][0], ('diag', 1)
    if board[0][2] == board[1][1] == board[2][0] and board[0][2] != " ":
        return board[0][2], ('diag', 2)
    return None, None

def draw_winning_line(win_info, square_size, board_size):
    """Draws a line through the winning marks."""
    win_type, index = win_info
    if win_type == 'row':
        y_pos = index * square_size + square_size / 2
        pygame.draw.line(screen, WIN_LINE_COLOR, (15, y_pos), (board_size - 15, y_pos), 10)
    elif win_type == 'col':
        x_pos = index * square_size + square_size / 2
        pygame.draw.line(screen, WIN_LINE_COLOR, (x_pos, 15), (x_pos, board_size - 15), 10)
    elif win_type == 'diag' and index == 1:
        pygame.draw.line(screen, WIN_LINE_COLOR, (25, 25), (board_size - 25, board_size - 25), 10)
    elif win_type == 'diag' and index == 2:
        pygame.draw.line(screen, WIN_LINE_COLOR, (25, board_size - 25), (board_size - 25, 25), 10)

def display_messages(width, height):
    """Displays messages for winner, loser, tie, and restart."""
    if winner:
        loser = "O" if winner == "X" else "X"
        winner_text = font.render(f"Player {winner} Wins!", True, TEXT_COLOR)
        loser_text = font.render(f"Better Luck Next Time, {loser}!", True, TEXT_COLOR)
        screen.blit(winner_text, (width / 2 - winner_text.get_width() / 2, height - 150))
        screen.blit(loser_text, (width / 2 - loser_text.get_width() / 2, height - 110))
    elif is_board_full(board):
        tie_text = font.render("It's a Tie!", True, TEXT_COLOR)
        screen.blit(tie_text, (width / 2 - tie_text.get_width() / 2, height - 130))
    restart_text = font.render("Press 'R' to Restart", True, TEXT_COLOR)
    screen.blit(restart_text, (width / 2 - restart_text.get_width() / 2, height - 60))

def is_board_full(board):
    """Checks if the board is full."""
    return all(cell != " " for row in board for cell in row)

def restart_game():
    """Resets the game to its initial state."""
    global board, current_player, game_over, winner, win_info
    board = [[" " for _ in range(BOARD_COLS)] for _ in range(BOARD_ROWS)]
    current_player = "X"
    game_over = False
    winner = None
    win_info = None

# --- Main Game Loop ---
running = True
while running:
    current_width, current_height = screen.get_size()
    board_size = min(current_width, current_height)
    square_size = board_size // BOARD_COLS

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            sys.exit()

        if event.type == pygame.MOUSEBUTTONDOWN and not game_over:
            mouseX, mouseY = event.pos
            if mouseY < board_size:
                clicked_row = mouseY // square_size
                clicked_col = mouseX // square_size
                if 0 <= clicked_row < BOARD_ROWS and 0 <= clicked_col < BOARD_COLS and board[clicked_row][clicked_col] == " ":
                    board[clicked_row][clicked_col] = current_player
                    if click_sound: click_sound.play() # Play click sound
                    winner, win_info = check_winner(board)
                    if winner:
                        game_over = True
                        if win_sound: win_sound.play() # Play win sound
                    elif is_board_full(board):
                        game_over = True
                        if tie_sound: tie_sound.play() # Play tie sound
                    current_player = "O" if current_player == "X" else "X"
        
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                restart_game()

    # --- Drawing ---
    screen.fill(BG_COLOR)
    draw_lines(board_size, board_size, square_size)
    draw_figures(square_size)
    
    if not game_over:
        draw_hover_figure(square_size)

    if game_over:
        if winner:
            draw_winning_line(win_info, square_size, board_size)
        display_messages(current_width, current_height)

    pygame.display.update()