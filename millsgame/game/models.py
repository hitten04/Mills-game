from django.db import models
import json

def get_default_board():
    return json.dumps(['-'] * 24)

class Game(models.Model):
    board = models.CharField(max_length=1000, default=get_default_board)
    player = models.IntegerField(default=1)
    phase = models.CharField(max_length=20, default='placement')
    player1_pieces = models.IntegerField(default=9)
    player2_pieces = models.IntegerField(default=9)
    player1_unplaced_pieces = models.IntegerField(default=9)
    player2_unplaced_pieces = models.IntegerField(default=9)
    status = models.CharField(max_length=20, default='active')
    history = models.CharField(max_length=5000, default="[]") # New field for game history

    def get_board(self):
        return json.loads(self.board)

    def get_history(self):
        return json.loads(self.history)

    def add_to_history(self, entry):
        current_history = self.get_history()
        current_history.append(entry)
        self.history = json.dumps(current_history)

    def set_board(self, board):
        self.board = json.dumps(board)

    def __str__(self):
        return f"Game {self.id} - {self.status}"
