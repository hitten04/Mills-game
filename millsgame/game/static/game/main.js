$(document).ready(function() {
    const positions = {
        0: { top: 0, left: 0 }, 1: { top: 0, left: 300 }, 2: { top: 0, left: 600 },
        3: { top: 100, left: 100 }, 4: { top: 100, left: 300 }, 5: { top: 100, left: 500 },
        6: { top: 200, left: 200 }, 7: { top: 200, left: 300 }, 8: { top: 200, left: 400 },
        9: { top: 300, left: 0 }, 10: { top: 300, left: 100 }, 11: { top: 300, left: 200 },
        12: { top: 300, left: 400 }, 13: { top: 300, left: 500 }, 14: { top: 300, left: 600 },
        15: { top: 400, left: 200 }, 16: { top: 400, left: 300 }, 17: { top: 400, left: 400 },
        18: { top: 500, left: 100 }, 19: { top: 500, left: 300 }, 20: { top: 500, left: 500 },
        21: { top: 600, left: 0 }, 22: { top: 600, left: 300 }, 23: { top: 600, left: 600 }
    };

    let selectedPiece = null;

    // Define connections between points
    const connections = [
        // Outer square lines
        [0, 1], [1, 2],
        [2, 14], [14, 23],
        [23, 22], [22, 21],
        [21, 9], [9, 0],

        // Middle square lines
        [3, 4], [4, 5],
        [5, 13], [13, 20],
        [20, 19], [19, 18],
        [18, 10], [10, 3],

        // Inner square lines
        [6, 7], [7, 8],
        [8, 12], [12, 17],
        [17, 16], [16, 15],
        [15, 11], [11, 6],

        // Vertical connections between squares
        [1, 4], [4, 7], // Top vertical lines
        [16, 19], [19, 22], // Bottom vertical lines
        [0, 9], [2, 14], // Outer vertical lines
        [3, 10], [5, 13], // Middle vertical lines
        [6, 11], [8, 12], // Inner vertical lines
        [15, 18], [17, 20], // Inner vertical lines

        // Horizontal connections on the middle row (as requested)
        [9, 10], [10, 11],
        [12, 13], [13, 14]
    ];

    function updateBoard(board) {
        $('.point').each(function() {
            const pos = $(this).data('pos');
            $(this).css({ top: positions[pos].top + 'px', left: positions[pos].left + 'px' }); // Use pixel values directly
            if (board[pos] === '1') {
                $(this).removeClass('player2').addClass('player1');
            } else if (board[pos] === '2') {
                $(this).removeClass('player1').addClass('player2');
            } else {
                $(this).removeClass('player1 player2');
            }
        });
        drawLines();
    }

    function updateGameInfo(player, phase, status, history) {
        $('#player').text(player);
        $('#phase').text(phase);
        $('#status').text(status);
        updateHistory(history);
    }

    function updateHistory(history) {
        const historyList = $('#history-list');
        historyList.empty();
        history.forEach(function(entry) {
            historyList.append($('<li>').text(entry));
        });
    }

    updateBoard(boardState);
    updateHistory(gameHistory); // Initialize history display
    drawLines(); // Draw lines on initial load

    function drawLines() {
        $('#board').find('.line').remove(); // Clear existing lines
            const pointRadius = 15; // Half of point content width/height
            const borderWidth = 2; // Border width of the point
            const effectiveRadius = pointRadius; // Lines should connect to the center of the point's border
            const lineWidth = 2; // Width/Height of the line

            connections.forEach(function(conn, index) {
                const p1 = positions[conn[0]];
                const p2 = positions[conn[1]];

                // The top/left values in 'positions' are already the center due to transform: translate(-50%, -50%)
                const x1_center = p1.left;
                const y1_center = p1.top;
                const x2_center = p2.left;
                const y2_center = p2.top;

            const line = $('<div class="line"></div>');
            line.css({
                position: 'absolute',
                backgroundColor: '#8b4513'
            });

            if (x1_center === x2_center) { // Vertical line
                const lineLength = Math.abs(y2_center - y1_center) - (2 * effectiveRadius);
                line.css({
                    left: (x1_center - (lineWidth / 2)) + 'px', // Center the line horizontally
                    top: (Math.min(y1_center, y2_center) + effectiveRadius) + 'px', // Start from edge of point
                    width: lineWidth + 'px',
                    height: lineLength + 'px'
                });
            } else if (y1_center === y2_center) { // Horizontal line
                const lineLength = Math.abs(x2_center - x1_center) - (2 * effectiveRadius);
                line.css({
                    left: (Math.min(x1_center, x2_center) + effectiveRadius) + 'px', // Start from edge of point
                    top: (y1_center - (lineWidth / 2)) + 'px', // Center the line vertically
                    width: lineLength + 'px',
                    height: lineWidth + 'px'
                });
            }
            $('#board').append(line);
        });
    }

    $('.point').on('click', function() {
        const pos = $(this).data('pos');
        const status = $('#status').text();

        if (status === 'remove') {
            $.post('/remove_piece/', { position: pos, csrfmiddlewaretoken: csrfToken }, function(data) {
                updateBoard(data.board);
                updateGameInfo(data.player, data.phase, data.status, data.history);
            });
        } else if (status === 'active') {
            const phase = $('#phase').text();
            if (phase === 'placement') {
                $.post('/make_move/', { to: pos, csrfmiddlewaretoken: csrfToken }, function(data) {
                    if (data.valid_move) {
                        updateBoard(data.board);
                        updateGameInfo(data.player, data.phase, data.status, data.history);
                        if (data.new_mill) {
                            $('#status').text('remove');
                        }
                    }
                });
            } else if (phase === 'movement' || phase === 'flying') {
                if (selectedPiece === null) {
                    if ($(this).hasClass('player' + $('#player').text())) {
                        selectedPiece = pos;
                        $(this).addClass('selected');
                    }
                } else {
                    $.post('/make_move/', { from: selectedPiece, to: pos, csrfmiddlewaretoken: csrfToken }, function(data) {
                        if (data.valid_move) {
                            updateBoard(data.board);
                            updateGameInfo(data.player, data.phase, data.status, data.history);
                            if (data.new_mill) {
                                $('#status').text('remove');
                            }
                        }
                        $('.point').removeClass('selected');
                        selectedPiece = null;
                    });
                }
            }
        }
    });

    $('#reset-btn').on('click', function() {
        window.location.href = '/reset';
    });
});
