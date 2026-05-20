import tkinter
from tkinter import simpledialog
import random
import sqlite3

connection = sqlite3.connect("snake_database.db")
cursor = connection.cursor()

cursor.execute("""CREATE TABLE IF NOT EXISTS
               scores(name TEXT PRIMARY KEY, high_score INTEGER DEFAULT 0)""")

ROWS = 25
COLS = 25
TILE_SIZE = 25

HEIGHT = ROWS * TILE_SIZE
WIDTH = COLS * TILE_SIZE

class Tile:
    def __init__(self, x, y):
        self.x = x
        self.y = y

food = Tile(random.randint(0, COLS - 1) * TILE_SIZE, random.randint(0, ROWS - 1) * TILE_SIZE)
snake = Tile(COLS//2 * TILE_SIZE, ROWS//2 * TILE_SIZE)
direction = ""
snake_body = []
score = 0
high_score = 0
dead = False

#Create Game Window
snakeWindow = tkinter.Tk()
snakeWindow.title("Snake Game")
snakeWindow.resizable(False, False)

snakeCanvas = tkinter.Canvas(snakeWindow, bg = "black", height = HEIGHT, width = WIDTH, highlightthickness = 0)
snakeCanvas.pack()
snakeWindow.update()

name = simpledialog.askstring("Input", "What is your name?", parent = snakeWindow)
cursor.execute("""INSERT OR IGNORE INTO scores (name) VALUES (?)""", (name,))

cursor.execute("""SELECT high_score FROM scores WHERE name = ?""", (name,))
(high_score,) = cursor.fetchone()

def draw():
    global snake, food, snake_body, score, high_score, dead
    move()
    snakeCanvas.delete("all")

    snakeCanvas.create_rectangle(food.x, food.y, food.x + TILE_SIZE, food.y + TILE_SIZE, fill = "red")
    snakeCanvas.create_rectangle(snake.x, snake.y, snake.x + TILE_SIZE, snake.y + TILE_SIZE, fill = "green")
    for tile in snake_body:
        snakeCanvas.create_rectangle(tile.x, tile.y, tile.x + TILE_SIZE, tile.y + TILE_SIZE, fill = "green")
    
    if (dead):
        snakeCanvas.create_text(COLS/2 * TILE_SIZE, ROWS/2 * TILE_SIZE, font = "Arial 20", text = f"Game Over\nFinal Score: {score}\nPress space for new game or Enter to quit", fill = "white")
    else:
        snakeCanvas.create_text(TILE_SIZE * 2, TILE_SIZE, justify = "left", font = "Arial 10", text = f"{name}\nScore: {score}\nHigh Score: {high_score}", fill = "white")

    snakeWindow.after(50, draw)

def move():
    global snake, food, direction, snake_body, score, dead

    if (dead):
        return

    for i in range(len(snake_body) - 1, -1, -1):
        if (i == 0):
            snake_body[i].x = snake.x
            snake_body[i].y = snake.y
        else:
            snake_body[i].x = snake_body[i-1].x
            snake_body[i].y = snake_body[i-1].y

    match direction:
        case "UP":
            snake.y -= TILE_SIZE
        case "DOWN":
            snake.y += TILE_SIZE
        case "RIGHT":
            snake.x += TILE_SIZE
        case "LEFT":
            snake.x -= TILE_SIZE
        #case _:
            #print("MOVE")

    if (snake.x < 0 or snake.x >= WIDTH or snake.y < 0 or snake.y >= HEIGHT):
        dead = True
        return

    for tile in snake_body:
        if (snake.x == tile.x and snake.y == tile.y):
            dead = True
            return

    if (snake.x == food.x and snake.y == food.y):
        snake_body.append(Tile(food.x, food.y))
        food.x = random.randint(0, COLS - 1) * TILE_SIZE
        food.y = random.randint(0, ROWS - 1) * TILE_SIZE
        score += 1


def set_Direction(e):
    global direction, dead, score

    if (dead):
        if (e.keysym == "Return"):
            if (score > high_score):
                print("new score")
                cursor.execute("""UPDATE scores SET high_score = ? WHERE name = ?""", (score, name))
            snakeWindow.destroy()
            return
        
        if (e.keysym == "space"):
            if (score > high_score):
                print("new score")
                cursor.execute("""UPDATE scores SET high_score = ? WHERE name = ?""", (score, name))
            connection.commit()
            reset()
        return

    if (e.keysym == "Up" or e.keysym == "w" and direction != "DOWN"):
        direction = "UP"

    if (e.keysym == "Down" or e.keysym == "s" and direction != "UP"):
        direction = "DOWN"

    if (e.keysym == "Right" or e.keysym == "d" and direction != "LEFT"):
        direction = "RIGHT"

    if (e.keysym == "Left" or e.keysym == "a" and direction != "RIGHT"):
        direction = "LEFT"

def reset():
    global food, snake, direction, snake_body, score, high_score, dead

    cursor.execute("""SELECT high_score FROM scores WHERE name = ?""", (name,))
    (high_score,) = cursor.fetchone()

    food = Tile(random.randint(0, COLS - 1) * TILE_SIZE, random.randint(0, ROWS - 1) * TILE_SIZE)
    snake = Tile(COLS//2 * TILE_SIZE, ROWS//2 * TILE_SIZE)
    direction = ""
    snake_body = []
    score = 0
    dead = False

#Run Game
draw()
snakeWindow.bind("<KeyPress>", set_Direction)
snakeWindow.mainloop()
connection.commit()