import sys


class Tetris:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.total_cells = width * height
        self.settled_indices = set()
        self.active_piece = None
        self.state_idx = 0
        self.anchor = width // 2 - 1

    def get_piece_states(self, shape):
        w = self.width
        a = self.anchor
        # Dynamic piece mapping based on board width
        shapes = {
            'O': [[a, a + w, a + w + 1, a + 1]],
            'I': [[a, a + w, a + w * 2, a + w * 3], [a - 1, a, a + 1, a + 2]],
            'S': [[a + 1, a, a + w, a + w - 1], [a, a + w, a + w + 1, a + w * 2 + 1]],
            'Z': [[a, a + 1, a + 1 + w, a + w + 2], [a + 1, a + 1 + w, a + w, a + w * 2]],
            'L': [[a, a + w, a + w * 2, a + w * 2 + 1], [a + 1, a + w + 1, a + w, a + w - 1],
                  [a, a + 1, a + w + 1, a + 1 + w * 2], [a + 2, a + 1, a, a + w]],
            'J': [[a + 1, a + 1 + w, a + 1 + w * 2, a + w * 2], [a + 1 + w, a + 1, a, a - 1],
                  [a + 1, a, a + w, a + w * 2], [a, a + w, a + w + 1, a + w + 2]],
            'T': [[a, a + w, a + w * 2, a + w + 1], [a, a + w - 1, a + w, a + w + 1],
                  [a + 1, a + w + 1, a + 1 + w * 2, a + w], [a, a + 1, a + 2, a + w + 1]]
        }
        return shapes.get(shape, [])

    def display_grid(self):
        grid = ['-'] * self.total_cells
        for idx in self.settled_indices:
            if 0 <= idx < self.total_cells:
                grid[idx] = '0'
        if self.active_piece:
            for idx in self.active_piece[self.state_idx]:
                if 0 <= idx < self.total_cells:
                    grid[idx] = '0'

        for n in range(0, self.total_cells, self.width):
            print(' '.join(grid[n:n + self.width]))
        print()

    def move(self, cmd):
        if not self.active_piece:
            return

        h_shift = 0
        new_state = self.state_idx
        current_pos = self.active_piece[self.state_idx]

        # 1. Handle command (Left/Right/Rotate)
        if cmd == 'left':
            if all(i % self.width != 0 and (i - 1) not in self.settled_indices for i in current_pos):
                h_shift = -1
        elif cmd == 'right':
            if all(i % self.width != self.width - 1 and (i + 1) not in self.settled_indices for i in current_pos):
                h_shift = 1
        elif cmd == 'rotate':
            new_state = (self.state_idx + 1) % len(self.active_piece)
            # Basic collision check for rotation
            if any(idx in self.settled_indices or idx % self.width < 0 for idx in self.active_piece[new_state]):
                new_state = self.state_idx

        # Apply shifts to internal state
        self.state_idx = new_state
        for state in self.active_piece:
            for i in range(len(state)):
                state[i] += h_shift

        # 2. Downward step (Required for all movement commands)
        current_pos = self.active_piece[self.state_idx]
        if all(i + self.width < self.total_cells and (i + self.width) not in self.settled_indices for i in current_pos):
            for state in self.active_piece:
                for i in range(len(state)):
                    state[i] += self.width
        else:
            # Piece settles
            for idx in current_pos:
                self.settled_indices.add(idx)

            # Check for Game Over: Settled in top row
            if any(idx < self.width for idx in current_pos):
                self.display_grid()
                print("Game Over!")
                sys.exit()

            self.active_piece = None

    def break_rows(self):
        rows_to_remove = []
        for r in range(self.height):
            if all((r * self.width + c) in self.settled_indices for c in range(self.width)):
                rows_to_remove.append(r)

        if not rows_to_remove:
            return

        new_settled = set()
        for r in range(self.height):
            if r in rows_to_remove:
                continue
            # Shift count: how many full rows were below this row
            shift = sum(1 for fr in rows_to_remove if fr > r)
            for c in range(self.width):
                old_idx = r * self.width + c
                if old_idx in self.settled_indices:
                    new_settled.add(old_idx + (shift * self.width))
        self.settled_indices = new_settled


def main():
    try:
        line = sys.stdin.readline()
        if not line: return
        w, h = map(int, line.split())
        game = Tetris(w, h)
        game.display_grid()  # Initial empty board

        while True:
            cmd = sys.stdin.readline().strip().lower()
            if not cmd or cmd == "exit":
                break

            if cmd == "piece":
                shape = sys.stdin.readline().strip().upper()
                new_piece = game.get_piece_states(shape)
                if any(idx in game.settled_indices for idx in new_piece[0]):
                    game.active_piece = new_piece
                    game.display_grid()
                    print("Game Over!")
                    break
                game.active_piece = new_piece
                game.state_idx = 0
            elif cmd == "break":
                game.break_rows()
            elif cmd in ["left", "right", "rotate", "down"]:
                game.move(cmd)

            game.display_grid()

    except EOFError:
        pass


if __name__ == "__main__":
    main()