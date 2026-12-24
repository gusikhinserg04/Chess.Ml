import numpy as np
import chess

from main import material_advantage, check_shah
from main import normalize, calculate_scores, probability

model = np.load("model.npz")

k = model["k"]
b = model["b"]


def predict(board, x, k, b):
    m = material_advantage(board)
    n = board.ply()
    c = check_shah(board)

    priznaki = np.array(normalize(x, m, n, c))

    z = calculate_scores(priznaki, k, b)
    p = probability(z)

    return p


def predict_game(moves, x, k, b):
    board = chess.Board()
    results = []

    for move in moves.split():
        board.push_san(move) 

        p = predict(board, x, k, b)

        results.append((move, p))

    return results
