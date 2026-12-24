import csv
import random
import chess
import numpy as np
from scipy.special import softmax



def load_data():
    x = []      
    y = []    
    moves = []

    with open("games.csv", "r", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:

            white = int(row["white_rating"])
            black = int(row["black_rating"])
            winner = row["winner"]

            if winner == "white":
                y.append(1)
            elif winner == "black":
                y.append(0)
            elif winner == "draw":
                y.append(2)
            else:
                continue

            x.append(white - black)
            moves.append(row["moves"])

    return x, y, moves


def split_data(x, winner, moves):

    games = list(zip(x, winner, moves))

    random.shuffle(games)

    border = int(len(games) * 0.8)

    learn = games[:border]
    test = games[border:]

    return learn, test



def material_advantage(board):

    white = (
        len(board.pieces(chess.PAWN, chess.WHITE)) * 1 +
        len(board.pieces(chess.KNIGHT, chess.WHITE)) * 3 +
        len(board.pieces(chess.BISHOP, chess.WHITE)) * 3 +
        len(board.pieces(chess.ROOK, chess.WHITE)) * 5 +
        len(board.pieces(chess.QUEEN, chess.WHITE)) * 9
    )

    black = (
        len(board.pieces(chess.PAWN, chess.BLACK)) * 1 +
        len(board.pieces(chess.KNIGHT, chess.BLACK)) * 3 +
        len(board.pieces(chess.BISHOP, chess.BLACK)) * 3 +
        len(board.pieces(chess.ROOK, chess.BLACK)) * 5 +
        len(board.pieces(chess.QUEEN, chess.BLACK)) * 9
    )

    m = white - black
    return m



def check_shah(board):

    if board.is_check():

        if board.turn == chess.BLACK:
            return 1

        elif board.turn == chess.WHITE:
            return -1

    return 0


def calculate_move(moves):
    board = chess.Board()
    priznaki = []

    for move in moves.split():

        board.push_san(move)

        m = material_advantage(board)
        n = board.ply()
        c = check_shah(board)

        priznaki.append((m, n, c))

    return priznaki



def normalize(x, m, n, c):

    x_norm = x / 1000
    m_norm = m / 39
    n_norm = n / 100
    c_norm = c

    return x_norm, m_norm, n_norm, c_norm



def prepare_data(games):

    data = []

    for game in games:

        x = game[0]
        winner = game[1]  
        moves = game[2]   

        priznaki = calculate_move(moves)

        for position in priznaki:

            m = position[0]
            n = position[1]
            c = position[2]

            x_norm, m_norm, n_norm, c_norm = normalize(x, m, n, c)

            data.append((x_norm, m_norm, n_norm, c_norm, winner))

    return data




def calculate_scores(priznaki, k, b):

    z = priznaki @ k.T + b

    return z


def probability(z):
    p = softmax(z, axis=-1)

    return p


def gradient(p, winner):

    target = np.zeros_like(p)
    target[np.arange(len(winner)), winner] = 1
    g = p - target

    return g



def coeff_gradient(g, priznaki):

    dk = g.T @ priznaki / len(priznaki)
    db = np.mean(g, axis=0)

    return dk, db





def train(learn_data, k, b, alpha, epochs, batch_size):

    data = np.array(learn_data)

    count = len(data)

    for epoch in range(epochs):

        np.random.shuffle(data)

        for i in range(0, count, batch_size):

            batch = data[i:i + batch_size]

            priznaki = batch[:, :4]

            winner = batch[:, 4].astype(int)

            z = calculate_scores(priznaki, k, b)

            p = probability(z)

            g = gradient(p, winner)

            dk, db = coeff_gradient(g, priznaki)

            k = k - alpha * dk
            b = b - alpha * db

    return k, b




def accuracy(test_data, k, b):

    data = np.array(test_data)

    priznaki = data[:, :4]

    winner = data[:, 4].astype(int)

    z = calculate_scores(priznaki, k, b)
    p = probability(z)

    prediction = np.argmax(p, axis=1)

    result = np.mean(prediction == winner) * 100

    return result



if __name__ == "__main__":

    x, winner, moves = load_data()

    learn, test = split_data(x, winner, moves)

    learn_data = prepare_data(learn)
    test_data = prepare_data(test)


    k = np.zeros((3, 4))
    b = np.zeros(3)

    alpha = 0.05
    epochs = 100
    batch_size = 512

    k, b = train(learn_data, k, b, alpha, epochs, batch_size)

    np.savez("model.npz", k=k, b=b)

    print("Обучение завершено")
    print("Коэффициенты k:")
    print(k)
    print("Коэффициенты b:")
    print(b)

    result = accuracy(test_data, k, b)

    print("Точность модели:", result, "%")
