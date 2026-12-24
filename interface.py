import tkinter as tk
import chess
from predict import predict, k, b


white = 1800
black = 1600
x = white - black

moves = ("e4 e5 Nf3 d6 d4 Bg4 dxe5 Bxf3 "
    "Qxf3 dxe5 Bc4 Nf6 Qb3 Qe7 Nc3 c6 "
    "Bg5 b5 Nxb5 cxb5 Bxb5+ Nbd7 O-O-O Rd8 "
    "Rxd7 Rxd7 Rd1 Qe6 Bxd7+ Nxd7 Qb8+ Nxb8 Rd8#").split()

board = chess.Board()
i = 0


window = tk.Tk()
window.title("Анализ шахматной партии")
window.geometry("900x650")
window.configure(bg="black")


canvas = tk.Canvas(
    window, width=480, height=480,
    bg="black", highlightthickness=0
)
canvas.pack(anchor="nw", padx=20, pady=20)


panel = tk.Canvas(
    window, width=340, height=400,
    bg="black", highlightthickness=0
)
panel.place(x=540, y=20)


def draw_board():
    size = 60

    for row in range(8):
        for col in range(8):

            x1 = col * size
            y1 = row * size
            x2 = x1 + size
            y2 = y1 + size

            if (row + col) % 2 == 0:
                color = "#eeeed2"
            else:
                color = "#769656"

            canvas.create_rectangle(
                x1, y1, x2, y2,
                fill=color, outline=color
            )


def draw_figures(board):
    size = 60

    for i in range(64):
        figure = board.piece_at(i)

        if figure is not None:
            col = i % 8
            row = 7 - i // 8

            x = col * size + size / 2
            y = row * size + size / 2

            canvas.create_text(
                x, y,
                text=figure.unicode_symbol(),
                font=("Segoe UI Symbol", 36)
            )


def draw_prediction():
    panel.delete("all")

    panel.create_text(
        170, 20,
        text="Прогноз исхода",
        fill="white",
        font=("Arial", 20, "bold")
    )

    names = ["Победа белых", "Победа чёрных", "Ничья"]

    p = predict(board, x, k, b)

    values = [
        p[1] * 100,
        p[0] * 100,
        p[2] * 100
    ]

    for i in range(3):
        y = 60 + i * 110

        panel.create_rectangle(
            0, y, 340, y + 95,
            fill="#242424",
            outline=""
        )

        panel.create_text(
            15, y + 30,
            text=names[i],
            fill="white",
            font=("Arial", 14),
            anchor="w"
        )

        panel.create_text(
            325, y + 30,
            text=f"{values[i]:.2f}%",
            fill="white",
            font=("Arial", 22, "bold"),
            anchor="e"
        )

        panel.create_rectangle(
            15, y + 65, 325, y + 75,
            fill="#444444",
            outline=""
        )

        panel.create_rectangle(
            15, y + 65,
            15 + 310 * values[i] / 100, y + 75,
            fill="#dddddd",
            outline=""
        )


def update_board():
    canvas.delete("all")
    draw_board()
    draw_figures(board)
    draw_prediction()

    move_label.configure(
        text=f"Полуход: {i} / {len(moves)}"
    )


def next_move():
    global i

    if i < len(moves):
        board.push_san(moves[i])
        i += 1
        update_board()


def previous_move():
    global i

    if i > 0:
        board.pop()
        i -= 1
        update_board()


buttons = tk.Frame(window, bg="black")
buttons.pack(anchor="nw", padx=20)

tk.Button(
    buttons, text="Назад",
    command=previous_move,
    width=20, bg="#242424", fg="white"
).pack(side="left", padx=5)

tk.Button(
    buttons, text="Вперёд",
    command=next_move,
    width=20, bg="#242424", fg="white"
).pack(side="left", padx=5)

move_label = tk.Label(
    window,
    bg="black",
    fg="white",
    font=("Arial", 13)
)
move_label.pack(anchor="nw", padx=25, pady=10)

update_board()
window.mainloop()