import random
import tkinter as tk
from tkinter import messagebox, ttk
from typing import List, Optional

# ============================================================
# CORE GAME LOGIC
# ============================================================

class TicTacToe:
    def __init__(self):
        self.board = [" " for _ in range(9)]
        self.current_player = "X"
        self.winner = None
        self.game_over = False
        self.move_count = 0

    def make_move(self, position: int) -> bool:
        if position < 0 or position > 8 or self.board[position] != " " or self.game_over:
            return False

        self.board[position] = self.current_player
        self.move_count += 1

        if self.check_winner(self.board, self.current_player):
            self.winner = self.current_player
            self.game_over = True
        elif self.move_count == 9:
            self.game_over = True
        else:
            self.current_player = "O" if self.current_player == "X" else "X"
        return True

    @staticmethod
    def check_winner(board: List[str], player: str) -> bool:
        winning_combinations = [
            [0, 1, 2], [3, 4, 5], [6, 7, 8],  # Rows
            [0, 3, 6], [1, 4, 7], [2, 5, 8],  # Columns
            [0, 4, 8], [2, 4, 6]               # Diagonals
        ]
        for combo in winning_combinations:
            if board[combo[0]] == board[combo[1]] == board[combo[2]] == player:
                return True
        return False

    def get_available_moves(self) -> List[int]:
        return [i for i, cell in enumerate(self.board) if cell == " "]

    def reset(self):
        self.__init__()

# ============================================================
# AI PLAYER (FIXED MINIMAX)
# ============================================================

class AIPlayer:
    def __init__(self, player_symbol: str = "O"):
        self.symbol = player_symbol
        # FIXED: Opponent logic corrected
        self.opponent = "X" if player_symbol == "O" else "O"

    def get_best_move(self, game: TicTacToe) -> int:
        best_score = float('-inf')
        best_move = -1
        
        for move in game.get_available_moves():
            game.board[move] = self.symbol
            score = self._minimax(game.board, 0, False)
            game.board[move] = " "
            if score > best_score:
                best_score = score
                best_move = move
        return best_move

    def _minimax(self, board: List[str], depth: int, is_maximizing: bool) -> int:
        if TicTacToe.check_winner(board, self.symbol):
            return 10 - depth
        if TicTacToe.check_winner(board, self.opponent):
            return depth - 10
        if " " not in board:
            return 0

        avail_moves = [i for i, cell in enumerate(board) if cell == " "]

        if is_maximizing:
            best_score = float('-inf')
            for move in avail_moves:
                board[move] = self.symbol
                score = self._minimax(board, depth + 1, False)
                board[move] = " "
                best_score = max(score, best_score)
            return best_score
        else:
            best_score = float('inf')
            for move in avail_moves:
                board[move] = self.opponent
                score = self._minimax(board, depth + 1, True)
                board[move] = " "
                best_score = min(score, best_score)
            return best_score

class EasyAI:
    def __init__(self, player_symbol: str = "O"):
        self.symbol = player_symbol
    def get_best_move(self, game: TicTacToe) -> int:
        available = game.get_available_moves()
        return random.choice(available) if available else -1

# ============================================================
# GUI VERSION (FIXED)
# ============================================================

class TicTacToeGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Tic-Tac-Toe Pro")
        self.root.geometry("400x600")
        self.root.configure(bg="#1a1a2e")
        
        self.game = TicTacToe()
        self.ai = None
        self.buttons = []
        self.mode = tk.StringVar(value="pvp")
        self.setup_ui()

    def setup_ui(self):
        tk.Label(self.root, text="TIC-TAC-TOE", font=("Arial", 24, "bold"), bg="#1a1a2e", fg="#e94560").pack(pady=20)
        
        # Mode Selection
        m_frame = tk.Frame(self.root, bg="#1a1a2e")
        m_frame.pack()
        for text, val in [("PvP", "pvp"), ("Easy AI", "easy"), ("Hard AI", "hard")]:
            tk.Radiobutton(m_frame, text=text, variable=self.mode, value=val, bg="#1a1a2e", fg="white", selectcolor="#16213e", command=self.reset_game).pack(side=tk.LEFT, padx=5)

        self.status_label = tk.Label(self.root, text="Player X's Turn", font=("Arial", 14), bg="#1a1a2e", fg="#00d9ff")
        self.status_label.pack(pady=10)

        # Board
        board_frame = tk.Frame(self.root, bg="#0f3460", padx=5, pady=5)
        board_frame.pack()
        for i in range(9):
            btn = tk.Button(board_frame, text="", font=("Arial", 24, "bold"), width=4, height=2, bg="#16213e", fg="white", command=lambda pos=i: self.on_click(pos))
            btn.grid(row=i//3, column=i%3, padx=2, pady=2)
            self.buttons.append(btn)

        tk.Button(self.root, text="RESET GAME", font=("Arial", 12, "bold"), bg="#e94560", fg="white", command=self.reset_game).pack(pady=20)

    def on_click(self, pos):
        if self.game.board[pos] != " " or self.game.game_over: return
        
        if self.game.make_move(pos):
            self.update_ui()
            if not self.game.game_over and self.ai:
                self.root.after(500, self.ai_move)

    def ai_move(self):
        move = self.ai.get_best_move(self.game)
        if move != -1:
            self.game.make_move(move)
            self.update_ui()

    def update_ui(self):
        for i, cell in enumerate(self.game.board):
            color = "#e94560" if cell == "X" else "#00d9ff"
            self.buttons[i].config(text=cell, fg=color)
        
        if self.game.game_over:
            if self.game.winner:
                self.status_label.config(text=f"WINNER: {self.game.winner}!", fg="#ffba08")
            else:
                self.status_label.config(text="DRAW!", fg="white")
        else:
            self.status_label.config(text=f"Player {self.game.current_player}'s Turn")

    def reset_game(self):
        self.game.reset()
        m = self.mode.get()
        self.ai = EasyAI() if m == "easy" else AIPlayer() if m == "hard" else None
        for btn in self.buttons: btn.config(text="")
        self.status_label.config(text="Player X's Turn", fg="#00d9ff")

if __name__ == "__main__":
    root = tk.Tk()
    app = TicTacToeGUI(root)
    root.mainloop()
          
