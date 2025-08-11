import random
import math

class MockGame:
    def __init__(self, state):
        self.board_list = state['board']
        self.player = state['player']
        self.phase = state['phase']
        self.player1_pieces = state['player1_pieces']
        self.player2_pieces = state['player2_pieces']
        self.player1_unplaced_pieces = state['player1_unplaced_pieces']
        self.player2_unplaced_pieces = state['player2_unplaced_pieces']
        self.status = state['status']
    
    def get_board(self):
        return self.board_list
    
    def set_board(self, board):
        self.board_list = board

class GameLogic:
    def __init__(self, game):
        self.game = game
        self.board = self.game.get_board()
        self.positions = {
            0: (0, 0), 1: (0, 3), 2: (0, 6),
            3: (1, 1), 4: (1, 3), 5: (1, 5),
            6: (2, 2), 7: (2, 3), 8: (2, 4),
            9: (3, 0), 10: (3, 1), 11: (3, 2),
            12: (3, 4), 13: (3, 5), 14: (3, 6),
            15: (4, 2), 16: (4, 3), 17: (4, 4),
            18: (5, 1), 19: (5, 3), 20: (5, 5),
            21: (6, 0), 22: (6, 3), 23: (6, 6),
        }
        self.neighbors = {
            0: [1, 9], 1: [0, 2, 4], 2: [1, 14],
            3: [4, 10], 4: [1, 3, 5, 7], 5: [4, 13],
            6: [7, 11], 7: [4, 6, 8], 8: [7, 12],
            9: [0, 10, 21], 10: [3, 9, 11, 18], 11: [6, 10, 15],
            12: [8, 13, 17], 13: [5, 12, 14, 20], 14: [2, 13, 23],
            15: [11, 16], 16: [15, 17, 19], 17: [12, 16],
            18: [10, 19], 19: [16, 18, 20, 22], 20: [13, 19],
            21: [9, 22], 22: [19, 21, 23], 23: [14, 22]
        }
        self.mills = [
            [0, 1, 2], [3, 4, 5], [6, 7, 8],
            [9, 10, 11], [12, 13, 14], [15, 16, 17],
            [18, 19, 20], [21, 22, 23],
            [0, 9, 21], [3, 10, 18], [6, 15, 11], # Typo in original, should be 6, 11, 15
            [1, 4, 7], [16, 19, 22], [8, 12, 17], # Typo in original, should be 8, 17, 12
            [5, 13, 20], [2, 14, 23]
        ]
        # Correcting typos in mills
        self.mills[10] = [6, 11, 15]
        self.mills[12] = [8, 12, 17]


    def place_piece(self, pos, player):
        if self.board[pos] == '-':
            self.board[pos] = str(player)
            if player == 1:
                self.game.player1_unplaced_pieces -= 1
            else:
                self.game.player2_unplaced_pieces -= 1
            
            if self.game.player1_unplaced_pieces == 0 and self.game.player2_unplaced_pieces == 0:
                self.game.phase = 'movement'

            self.game.set_board(self.board)
            return True, self.check_mill(pos, player)
        return False, False

    def move_piece(self, start_pos, end_pos, player):
        if self.board[start_pos] == str(player) and self.board[end_pos] == '-' and end_pos in self.neighbors[start_pos]:
            self.board[start_pos] = '-'
            self.board[end_pos] = str(player)
            self.game.set_board(self.board)
            return True, self.check_mill(end_pos, player)
        return False, False

    def fly_piece(self, start_pos, end_pos, player):
        if self.board[start_pos] == str(player) and self.board[end_pos] == '-':
            self.board[start_pos] = '-'
            self.board[end_pos] = str(player)
            self.game.set_board(self.board)
            return True, self.check_mill(end_pos, player)
        return False, False

    def remove_piece(self, pos, player_to_remove):
        # A player cannot remove a piece from a mill unless no other pieces are available.
        is_in_mill = False
        for mill in self.mills:
            if pos in mill and all(self.board[p] == str(player_to_remove) for p in mill):
                is_in_mill = True
                break
        
        all_pieces_in_mills = True
        for i in range(24):
            if self.board[i] == str(player_to_remove):
                piece_in_mill = False
                for mill in self.mills:
                    if i in mill and all(self.board[p] == str(player_to_remove) for p in mill):
                        piece_in_mill = True
                        break
                if not piece_in_mill:
                    all_pieces_in_mills = False
                    break

        if self.board[pos] == str(player_to_remove) and (not is_in_mill or all_pieces_in_mills):
            self.board[pos] = '-'
            if player_to_remove == 1:
                self.game.player1_pieces -= 1
            else:
                self.game.player2_pieces -= 1
            
            # Check for phase 3 (flying) transition
            if self.game.player1_pieces == 3:
                self.game.phase = 'flying'
            if self.game.player2_pieces == 3:
                self.game.phase = 'flying'

            self.check_win_condition()
            self.game.set_board(self.board)
            return True
        return False

    def check_mill(self, pos, player):
        for mill in self.mills:
            if pos in mill:
                if all(self.board[p] == str(player) for p in mill):
                    return True
        return False

    def check_win_condition(self):
        if self.game.phase == 'movement' or self.game.phase == 'flying':
            if self.game.player1_pieces < 3:
                self.game.status = 'win_player_2'
            elif self.game.player2_pieces < 3:
                self.game.status = 'win_player_1'
            else:
                # Check if a player has no valid moves
                if self.game.player == 1 and not self.has_valid_moves(1):
                    self.game.status = 'win_player_2'
                elif self.game.player == 2 and not self.has_valid_moves(2):
                    self.game.status = 'win_player_1'

    def has_valid_moves(self, player):
        if self.game.phase == 'movement':
            for i in range(24):
                if self.board[i] == str(player):
                    for neighbor in self.neighbors[i]:
                        if self.board[neighbor] == '-':
                            return True
        elif self.game.phase == 'flying':
            return True # Can always fly to an empty spot
        return False

    def _create_temp_game_state(self):
        return {
            'board': list(self.board), # Deep copy the board list
            'player': self.game.player,
            'phase': self.game.phase,
            'player1_pieces': self.game.player1_pieces,
            'player2_pieces': self.game.player2_pieces,
            'player1_unplaced_pieces': self.game.player1_unplaced_pieces,
            'player2_unplaced_pieces': self.game.player2_unplaced_pieces,
            'status': self.game.status
        }

    def get_ai_move(self):
        _, move_data = self.minimax(3, True, -math.inf, math.inf)
        return move_data # move_data will now contain {'move': ..., 'remove_pos': ...}

    def minimax(self, depth, maximizing_player, alpha, beta):
        if depth == 0 or self.game.status != 'active':
            return self.evaluate_board(), None

        if maximizing_player: # AI's turn (Player 2)
            max_eval = -math.inf
            best_move_data = None

            for move in self.get_possible_moves(2):
                temp_state = self._create_temp_game_state()
                temp_game = MockGame(temp_state)
                temp_logic = GameLogic(temp_game)
                
                new_mill = False
                if temp_logic.game.phase == 'placement':
                    _, new_mill = temp_logic.place_piece(move['to'], 2)
                elif temp_logic.game.phase == 'movement':
                    _, new_mill = temp_logic.move_piece(move['from'], move['to'], 2)
                elif temp_logic.game.phase == 'flying':
                    _, new_mill = temp_logic.fly_piece(move['from'], move['to'], 2)

                current_eval = -math.inf
                current_remove_pos = None

                if new_mill:
                    # If AI forms a mill, it needs to choose a piece to remove
                    best_remove_eval = -math.inf
                    possible_removals = []
                    for i in range(24):
                        if temp_logic.board[i] == '1': # Opponent's piece
                            # Check if it's not in a mill or all opponent pieces are in mills
                            is_in_mill = False
                            for mill in temp_logic.mills:
                                if i in mill and all(temp_logic.board[p] == '1' for p in mill):
                                    is_in_mill = True
                                    break
                            
                            all_opponent_pieces_in_mills = True
                            for j in range(24):
                                if temp_logic.board[j] == '1':
                                    piece_in_mill = False
                                    for mill_check in temp_logic.mills:
                                        if j in mill_check and all(temp_logic.board[p] == '1' for p in mill_check):
                                            piece_in_mill = True
                                            break
                                    if not piece_in_mill:
                                        all_opponent_pieces_in_mills = False
                                        break

                            if not is_in_mill or all_opponent_pieces_in_mills:
                                possible_removals.append(i)
                    
                    if possible_removals:
                        for remove_pos in possible_removals:
                            temp_state_after_move = temp_logic._create_temp_game_state()
                            temp_game_after_move = MockGame(temp_state_after_move)
                            temp_logic_after_move = GameLogic(temp_game_after_move)
                            temp_logic_after_move.remove_piece(remove_pos, 1) # AI removes player 1's piece
                            
                            evaluation, _ = temp_logic_after_move.minimax(depth - 1, False, alpha, beta)
                            if evaluation > best_remove_eval:
                                best_remove_eval = evaluation
                                current_remove_pos = remove_pos
                        current_eval = best_remove_eval
                    else:
                        # No pieces to remove, proceed to next turn
                        evaluation, _ = temp_logic.minimax(depth - 1, False, alpha, beta)
                        current_eval = evaluation
                else:
                    evaluation, _ = temp_logic.minimax(depth - 1, False, alpha, beta)
                    current_eval = evaluation

                if current_eval > max_eval:
                    max_eval = current_eval
                    best_move_data = {'move': move, 'remove_pos': current_remove_pos}
                alpha = max(alpha, current_eval)
                if beta <= alpha:
                    break
            return max_eval, best_move_data
        else: # Minimizing player's turn (Player 1)
            min_eval = math.inf
            best_move_data = None
            for move in self.get_possible_moves(1):
                temp_state = self._create_temp_game_state()
                temp_game = MockGame(temp_state)
                temp_logic = GameLogic(temp_game)

                new_mill = False
                if temp_logic.game.phase == 'placement':
                    _, new_mill = temp_logic.place_piece(move['to'], 1)
                elif temp_logic.game.phase == 'movement':
                    _, new_mill = temp_logic.move_piece(move['from'], move['to'], 1)
                elif temp_logic.game.phase == 'flying':
                    _, new_mill = temp_logic.fly_piece(move['from'], move['to'], 1)

                current_eval = math.inf
                current_remove_pos = None

                if new_mill:
                    # If Player 1 forms a mill, they remove a piece (this is bad for AI)
                    worst_remove_eval = math.inf
                    possible_removals = []
                    for i in range(24):
                        if temp_logic.board[i] == '2': # AI's piece
                            is_in_mill = False
                            for mill in temp_logic.mills:
                                if i in mill and all(temp_logic.board[p] == '2' for p in mill):
                                    is_in_mill = True
                                    break
                            
                            all_opponent_pieces_in_mills = True
                            for j in range(24):
                                if temp_logic.board[j] == '2':
                                    piece_in_mill = False
                                    for mill_check in temp_logic.mills:
                                        if j in mill_check and all(temp_logic.board[p] == '2' for p in mill_check):
                                            piece_in_mill = True
                                            break
                                    if not piece_in_mill:
                                        all_opponent_pieces_in_mills = False
                                        break

                            if not is_in_mill or all_opponent_pieces_in_mills:
                                possible_removals.append(i)
                    
                    if possible_removals:
                        for remove_pos in possible_removals:
                            temp_state_after_move = temp_logic._create_temp_game_state()
                            temp_game_after_move = MockGame(temp_state_after_move)
                            temp_logic_after_move = GameLogic(temp_game_after_move)
                            temp_logic_after_move.remove_piece(remove_pos, 2) # Player 1 removes AI's piece
                            
                            evaluation, _ = temp_logic_after_move.minimax(depth - 1, True, alpha, beta)
                            if evaluation < worst_remove_eval:
                                worst_remove_eval = evaluation
                                current_remove_pos = remove_pos
                        current_eval = worst_remove_eval
                    else:
                        # No pieces to remove, proceed to next turn
                        evaluation, _ = temp_logic.minimax(depth - 1, True, alpha, beta)
                        current_eval = evaluation
                else:
                    evaluation, _ = temp_logic.minimax(depth - 1, True, alpha, beta)
                    current_eval = evaluation

                if current_eval < min_eval:
                    min_eval = current_eval
                    best_move_data = {'move': move, 'remove_pos': current_remove_pos}
                beta = min(beta, current_eval)
                if beta <= alpha:
                    break
            return min_eval, best_move_data

    def get_possible_moves(self, player):
        moves = []
        if self.game.phase == 'placement':
            for i in range(24):
                if self.board[i] == '-':
                    moves.append({'from': None, 'to': i})
        elif self.game.phase == 'movement':
            for i in range(24):
                if self.board[i] == str(player):
                    for neighbor in self.neighbors[i]:
                        if self.board[neighbor] == '-':
                            moves.append({'from': i, 'to': neighbor})
        elif self.game.phase == 'flying':
            for i in range(24):
                if self.board[i] == str(player):
                    for j in range(24):
                        if self.board[j] == '-':
                            moves.append({'from': i, 'to': j})
        return moves

    def evaluate_board(self):
        score = 0
        # Piece difference
        score += (self.game.player2_pieces - self.game.player1_pieces) * 10
        # Mills
        for mill in self.mills:
            if all(self.board[p] == '2' for p in mill):
                score += 5
            elif all(self.board[p] == '1' for p in mill):
                score -= 5
        # Blocked opponent pieces
        player1_moves = len(self.get_possible_moves(1))
        player2_moves = len(self.get_possible_moves(2))
        score += (player2_moves - player1_moves)
        return score
