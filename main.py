import customtkinter as ctk
from tkinter import simpledialog, messagebox
from random import choice
import json
import os

# -----------------------------
# App Setup
# -----------------------------
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

app = ctk.CTk()
app.title("Smart Tic Tac Toe")
app.geometry("550x700")
app.resizable(False, False)

# -----------------------------
# Player Name
# -----------------------------
player_name = simpledialog.askstring(
    "Player Name",
    "Enter your name:"
)

if not player_name:
    player_name = "Player"

# -----------------------------
# Variables
# -----------------------------
board = [["" for _ in range(3)] for _ in range(3)]
buttons = []

player_score = 0
computer_score = 0
ties = 0

SCORE_FILE = "scores.json"

# -----------------------------
# Score Functions
# -----------------------------
def load_scores():
    global player_score, computer_score, ties

    if os.path.exists(SCORE_FILE):
        try:
            with open(SCORE_FILE, "r") as file:
                data = json.load(file)

            player_score = data.get("player", 0)
            computer_score = data.get("computer", 0)
            ties = data.get("ties", 0)

        except Exception:
            pass


def save_scores():
    data = {
        "player": player_score,
        "computer": computer_score,
        "ties": ties
    }

    with open(SCORE_FILE, "w") as file:
        json.dump(data, file)


def update_scoreboard():
    score_label.configure(
        text=f"{player_name}: {player_score}    Computer: {computer_score}    Ties: {ties}"
    )

# -----------------------------
# Game Logic
# -----------------------------
def board_full():
    for row in board:
        for cell in row:
            if cell == "":
                return False
    return True


def check_winner(symbol):

    # Rows
    for row in board:
        if row.count(symbol) == 3:
            return True

    # Columns
    for col in range(3):
        if (
            board[0][col] == symbol and
            board[1][col] == symbol and
            board[2][col] == symbol
        ):
            return True

    # Diagonal 1
    if (
        board[0][0] == symbol and
        board[1][1] == symbol and
        board[2][2] == symbol
    ):
        return True

    # Diagonal 2
    if (
        board[0][2] == symbol and
        board[1][1] == symbol and
        board[2][0] == symbol
    ):
        return True

    return False


def find_winning_move(symbol):

    for r in range(3):
        for c in range(3):

            if board[r][c] == "":

                board[r][c] = symbol

                if check_winner(symbol):
                    board[r][c] = ""
                    return (r, c)

                board[r][c] = ""

    return None

# -----------------------------
# UI Helpers
# -----------------------------
def disable_board():
    for row in buttons:
        for btn in row:
            btn.configure(state="disabled")


def highlight_board():
    for row in buttons:
        for btn in row:
            btn.configure(fg_color="green")


def end_game(message):

    highlight_board()
    disable_board()

    status_label.configure(text=message)

    messagebox.showinfo(
        "Game Over",
        message
    )

# -----------------------------
# Computer Move
# -----------------------------
def computer_move():

    global computer_score
    global ties

    move = find_winning_move("X")

    if move:

        row, col = move

    else:

        move = find_winning_move("O")

        if move:

            row, col = move

        elif board[1][1] == "":

            row, col = (1, 1)

        else:

            corners = []

            for r, c in [(0, 0), (0, 2), (2, 0), (2, 2)]:

                if board[r][c] == "":
                    corners.append((r, c))

            if corners:

                row, col = choice(corners)

            else:

                free = []

                for r in range(3):
                    for c in range(3):

                        if board[r][c] == "":
                            free.append((r, c))

                row, col = choice(free)

    board[row][col] = "X"

    buttons[row][col].configure(text="X")

    if check_winner("X"):

        computer_score += 1

        save_scores()
        update_scoreboard()

        end_game("Computer Wins!")

        return

    if board_full():

        ties += 1

        save_scores()
        update_scoreboard()

        end_game("It's a Tie!")

        return

    status_label.configure(text="Your Turn")

# -----------------------------
# Player Move
# -----------------------------
def player_move(row, col):

    global player_score
    global ties

    if board[row][col] != "":
        return

    board[row][col] = "O"

    buttons[row][col].configure(text="O")

    if check_winner("O"):

        player_score += 1

        save_scores()
        update_scoreboard()

        end_game(f"{player_name} Wins!")

        return

    if board_full():

        ties += 1

        save_scores()
        update_scoreboard()

        end_game("It's a Tie!")

        return

    status_label.configure(
        text="Computer Thinking..."
    )

    app.after(
        500,
        computer_move
    )

# -----------------------------
# Restart Game
# -----------------------------
def restart_game():

    global board

    board = [["" for _ in range(3)] for _ in range(3)]

    for r in range(3):
        for c in range(3):

            buttons[r][c].configure(
                text="",
                state="normal"
            )

    status_label.configure(
        text="Your Turn"
    )

# -----------------------------
# Theme Change
# -----------------------------
def change_theme(choice):
    ctk.set_appearance_mode(choice)

# -----------------------------
# Title
# -----------------------------
title = ctk.CTkLabel(
    app,
    text="SMART TIC TAC TOE",
    font=("Arial", 30, "bold")
)

title.pack(pady=20)

# -----------------------------
# Scoreboard
# -----------------------------
score_label = ctk.CTkLabel(
    app,
    text="",
    font=("Arial", 18)
)

score_label.pack(pady=10)

# -----------------------------
# Game Frame
# -----------------------------
game_frame = ctk.CTkFrame(app)
game_frame.pack(pady=20)

for row in range(3):

    button_row = []

    for col in range(3):

        btn = ctk.CTkButton(
            game_frame,
            text="",
            width=120,
            height=120,
            font=("Arial", 34, "bold"),
            command=lambda r=row, c=col: player_move(r, c)
        )

        btn.grid(
            row=row,
            column=col,
            padx=5,
            pady=5
        )

        button_row.append(btn)

    buttons.append(button_row)

# -----------------------------
# Status Label
# -----------------------------
status_label = ctk.CTkLabel(
    app,
    text="Your Turn",
    font=("Arial", 18)
)

status_label.pack(pady=10)

# -----------------------------
# Restart Button
# -----------------------------
restart_button = ctk.CTkButton(
    app,
    text="Restart Game",
    command=restart_game
)

restart_button.pack(pady=10)

# -----------------------------
# Theme Menu
# -----------------------------
theme_menu = ctk.CTkOptionMenu(
    app,
    values=["Dark", "Light"],
    command=change_theme
)

theme_menu.pack(pady=10)

# -----------------------------
# Start
# -----------------------------
load_scores()
update_scoreboard()

app.mainloop()
