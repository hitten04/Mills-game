from django.shortcuts import render, redirect
from django.http import JsonResponse
from .models import Game
from .game_logic import GameLogic

def game_view(request):
    game = Game.objects.first()
    if not game:
        game = Game()
        game.save()
    
    context = {
        'game': game,
        'board': game.get_board(),
        'player': game.player,
        'phase': game.phase,
        'status': game.status,
        'history': game.get_history() # Pass history to template
    }
    return render(request, 'game/game.html', context)

def make_move(request):
    if request.method == 'POST':
        game = Game.objects.first()
        data = request.POST
        move_from = data.get('from', None)
        move_to = int(data.get('to'))

        if move_from is not None:
            move_from = int(move_from)

        game_logic = GameLogic(game)
        
        player_making_move = game.player
        move_type = ""
        
        if game.phase == 'placement':
            valid_move, new_mill = game_logic.place_piece(move_to, game.player)
            move_type = "place"
            game.add_to_history(f"Player {player_making_move} placed a piece at {move_to}")
        elif game.phase == 'movement':
            valid_move, new_mill = game_logic.move_piece(move_from, move_to, game.player)
            move_type = "move"
            game.add_to_history(f"Player {player_making_move} moved a piece from {move_from} to {move_to}")
        elif game.phase == 'flying':
            valid_move, new_mill = game_logic.fly_piece(move_from, move_to, game.player)
            move_type = "fly"
            game.add_to_history(f"Player {player_making_move} flew a piece from {move_from} to {move_to}")
        else:
            valid_move = False
            new_mill = False

        if valid_move:
            if new_mill:
                game.status = 'remove'
                game.add_to_history(f"Player {player_making_move} formed a mill.")
            else:
                game.player = 3 - game.player
                # AI's turn
                if game.player == 2:
                    ai_move_data = game_logic.get_ai_move()
                    if ai_move_data and ai_move_data['move']:
                        ai_move = ai_move_data['move']
                        ai_remove_pos = ai_move_data['remove_pos']

                        ai_move_type = ""
                        if game.phase == 'placement':
                            game_logic.place_piece(ai_move['to'], 2)
                            ai_move_type = "place"
                            game.add_to_history(f"AI placed a piece at {ai_move['to']}")
                        elif game.phase == 'movement':
                            game_logic.move_piece(ai_move['from'], ai_move['to'], 2)
                            ai_move_type = "move"
                            game.add_to_history(f"AI moved a piece from {ai_move['from']} to {ai_move['to']}")
                        elif game.phase == 'flying':
                            game_logic.fly_piece(ai_move['from'], ai_move['to'], 2)
                            ai_move_type = "fly"
                            game.add_to_history(f"AI flew a piece from {ai_move['from']} to {ai_move['to']}")
                        
                        if ai_remove_pos is not None:
                            game_logic.remove_piece(ai_remove_pos, 1) # AI removes player 1's piece
                            game.add_to_history(f"AI removed Player 1's piece at {ai_remove_pos}")
                        
                        game.player = 1 # Switch back to human player

            game.save()

        return JsonResponse({
            'board': game.get_board(),
            'player': game.player,
            'phase': game.phase,
            'status': game.status,
            'valid_move': valid_move,
            'new_mill': new_mill,
            'history': game.get_history() # Return updated history
        })

def remove_piece(request):
    if request.method == 'POST':
        game = Game.objects.first()
        position = int(request.POST.get('position'))
        game_logic = GameLogic(game)
        
        player_removing = 3 - game.player # The player whose turn it was before the remove status
        if game_logic.remove_piece(position, 3 - game.player):
            game.add_to_history(f"Player {player_removing} removed Player {3 - player_removing}'s piece at {position}")
            game.player = 3 - game.player
            game.status = 'active'
            game.save()

            # AI's turn
            if game.player == 2:
                ai_move_data = game_logic.get_ai_move()
                if ai_move_data and ai_move_data['move']:
                    ai_move = ai_move_data['move']
                    ai_remove_pos = ai_move_data['remove_pos']

                    ai_move_type = ""
                    if game.phase == 'placement':
                        game_logic.place_piece(ai_move['to'], 2)
                        ai_move_type = "place"
                        game.add_to_history(f"AI placed a piece at {ai_move['to']}")
                    elif game.phase == 'movement':
                        game_logic.move_piece(ai_move['from'], ai_move['to'], 2)
                        ai_move_type = "move"
                        game.add_to_history(f"AI moved a piece from {ai_move['from']} to {ai_move['to']}")
                    elif game.phase == 'flying':
                        game_logic.fly_piece(ai_move['from'], ai_move['to'], 2)
                        ai_move_type = "fly"
                        game.add_to_history(f"AI flew a piece from {ai_move['from']} to {ai_move['to']}")
                    
                    if ai_remove_pos is not None:
                        game_logic.remove_piece(ai_remove_pos, 1) # AI removes player 1's piece
                        game.add_to_history(f"AI removed Player 1's piece at {ai_remove_pos}")
                    
                    game.player = 1 # Switch back to human player
                game.save()

        return JsonResponse({
            'board': game.get_board(),
            'player': game.player,
            'phase': game.phase,
            'status': game.status,
            'history': game.get_history() # Return updated history
        })

def reset_game(request):
    game = Game.objects.first()
    game.set_board(['-'] * 24)
    game.player = 1
    game.phase = 'placement'
    game.player1_pieces = 9
    game.player2_pieces = 9
    game.player1_unplaced_pieces = 9
    game.player2_unplaced_pieces = 9
    game.status = 'active'
    game.history = "[]" # Reset history on game reset
    game.save()
    return redirect('game_view')
