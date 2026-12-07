import random
import pygame

# ---------- настройки ----------
CELL = 50          # размер клетки
SIZE = 8           # поле 8 на 8
LEFT = 40          # отступ поля слева
TOP = 80           # отступ поля сверху
WIDTH = 480
HEIGHT = 720

# все фигуры (1 - есть квадратик, 0 - пусто)
SHAPES = [
    [[1]],
    [[1, 1]],
    [[1], [1]],
    [[1, 1, 1]],
    [[1], [1], [1]],
    [[1, 1], [1, 1]],
    [[1, 1, 1], [1, 1, 1], [1, 1, 1]],
    [[1, 1], [1, 0]],
    [[1, 1], [0, 1]],
    [[1, 0], [1, 1]],
    [[0, 1], [1, 1]],
    [[1, 1, 1, 1]],
    [[1], [1], [1], [1]],
    [[1, 0, 0], [1, 0, 0], [1, 1, 1]],
]

COLORS = [(230, 80, 80), (80, 200, 100), (80, 140, 240),
          (240, 200, 60), (180, 100, 220), (240, 140, 60)]


# ---------- функции игры (без pygame, чтобы было проще) ----------
def new_field():
    field = []
    for y in range(SIZE):
        row = []
        for x in range(SIZE):
            row.append(0)   # 0 - клетка пустая
        field.append(row)
    return field


def new_piece():
    shape = random.choice(SHAPES)
    color = random.choice(COLORS)
    return {"shape": shape, "color": color}


def new_pieces():
    return [new_piece(), new_piece(), new_piece()]


def can_place(field, shape, cx, cy):
    # проверяем помещается ли фигура, если её левый верхний угол в клетке (cx, cy)
    for y in range(len(shape)):
        for x in range(len(shape[y])):
            if shape[y][x] == 1:
                fx = cx + x
                fy = cy + y
                if fx < 0 or fx >= SIZE or fy < 0 or fy >= SIZE:
                    return False
                if field[fy][fx] != 0:
                    return False
    return True


def place(field, piece, cx, cy):
    shape = piece["shape"]
    count = 0
    for y in range(len(shape)):
        for x in range(len(shape[y])):
            if shape[y][x] == 1:
                field[cy + y][cx + x] = piece["color"]
                count += 1
    return count


def clear_lines(field):
    # возвращает сколько линий сгорело
    full_rows = []
    full_cols = []
    for y in range(SIZE):
        if all(field[y][x] != 0 for x in range(SIZE)):
            full_rows.append(y)
    for x in range(SIZE):
        if all(field[y][x] != 0 for y in range(SIZE)):
            full_cols.append(x)
    # сначала собрали все, потом чистим (чтобы колонки и строки считались вместе)
    for y in full_rows:
        for x in range(SIZE):
            field[y][x] = 0
    for x in full_cols:
        for y in range(SIZE):
            field[y][x] = 0
    return len(full_rows) + len(full_cols)


def any_move(field, pieces):
    # есть ли хоть один ход
    for piece in pieces:
        if piece is None:
            continue
        for cy in range(SIZE):
            for cx in range(SIZE):
                if can_place(field, piece["shape"], cx, cy):
                    return True
    return False


# ---------- запуск окна ----------
def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Block Blast")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 40)
    big_font = pygame.font.Font(None, 70)

    field = new_field()
    pieces = new_pieces()
    selected = None     # номер выбранной фигуры (0, 1, 2)
    score = 0
    best = 0
    game_over = False

    # где стоят 3 фигуры внизу (центры слотов)
    slots_x = [90, 240, 390]
    slots_y = 590

    running = True
    while running:
        mx, my = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                field = new_field()
                pieces = new_pieces()
                selected = None
                score = 0
                game_over = False

            if event.type == pygame.MOUSEBUTTONDOWN and not game_over:
                # клик по фигуре внизу?
                clicked_piece = False
                for i in range(3):
                    if pieces[i] is not None:
                        if abs(mx - slots_x[i]) < 60 and abs(my - slots_y) < 60:
                            selected = i
                            clicked_piece = True

                # клик по полю - ставим фигуру
                if not clicked_piece and selected is not None:
                    cx = (mx - LEFT) // CELL
                    cy = (my - TOP) // CELL
                    piece = pieces[selected]
                    if can_place(field, piece["shape"], cx, cy):
                        count = place(field, piece, cx, cy)
                        score += count
                        lines = clear_lines(field)
                        score += lines * 10 * lines   # чем больше линий сразу, тем больше очков
                        pieces[selected] = None
                        selected = None

                        # если все три поставили - даём новые
                        if pieces == [None, None, None]:
                            pieces = new_pieces()

                        if score > best:
                            best = score
                        if not any_move(field, pieces):
                            game_over = True

        # ---------- рисуем ----------
        screen.fill((25, 28, 50))

        text = font.render("Счёт: " + str(score), True, (255, 255, 255))
        screen.blit(text, (LEFT, 25))
        text = font.render("Рекорд: " + str(best), True, (250, 220, 70))
        screen.blit(text, (270, 25))

        # поле
        for y in range(SIZE):
            for x in range(SIZE):
                rect = pygame.Rect(LEFT + x * CELL, TOP + y * CELL, CELL - 2, CELL - 2)
                if field[y][x] == 0:
                    pygame.draw.rect(screen, (45, 50, 85), rect)
                else:
                    pygame.draw.rect(screen, field[y][x], rect)

        # подсказка: где встанет фигура
        if selected is not None and not game_over:
            piece = pieces[selected]
            cx = (mx - LEFT) // CELL
            cy = (my - TOP) // CELL
            ok = can_place(field, piece["shape"], cx, cy)
            if ok:
                for y in range(len(piece["shape"])):
                    for x in range(len(piece["shape"][y])):
                        if piece["shape"][y][x] == 1:
                            rect = pygame.Rect(LEFT + (cx + x) * CELL, TOP + (cy + y) * CELL,
                                               CELL - 2, CELL - 2)
                            pygame.draw.rect(screen, (200, 200, 200), rect, 3)

        # фигуры внизу
        for i in range(3):
            piece = pieces[i]
            if piece is None:
                continue
            shape = piece["shape"]
            small = 30
            w = len(shape[0]) * small
            h = len(shape) * small
            start_x = slots_x[i] - w // 2
            start_y = slots_y - h // 2
            for y in range(len(shape)):
                for x in range(len(shape[y])):
                    if shape[y][x] == 1:
                        rect = pygame.Rect(start_x + x * small, start_y + y * small,
                                           small - 2, small - 2)
                        pygame.draw.rect(screen, piece["color"], rect)
            if selected == i:
                frame = pygame.Rect(slots_x[i] - 60, slots_y - 60, 120, 120)
                pygame.draw.rect(screen, (255, 255, 255), frame, 2)

        # конец игры
        if game_over:
            dark = pygame.Surface((WIDTH, HEIGHT))
            dark.set_alpha(170)
            dark.fill((0, 0, 0))
            screen.blit(dark, (0, 0))
            text = big_font.render("GAME OVER", True, (230, 60, 60))
            screen.blit(text, (WIDTH // 2 - text.get_width() // 2, 280))
            text = font.render("Нажми R чтобы начать заново", True, (255, 255, 255))
            screen.blit(text, (WIDTH // 2 - text.get_width() // 2, 350))

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()