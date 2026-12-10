import copy
import csv
from enum import Enum
import struct
from PIL import Image

from consistency import solve_minesweeper_consistency
from graph import Graph

STRUCT_BYTES_MAP = {
    4 : "I",
    2 : "H",
    1 : "B"
}

MAXINT_32 = (2**32 - 1)
MAXINT_16 = (2**16 - 1)
MAXINT_8 = (2**8 - 1)

CELL_TYPE_MAPPING = {}
RGB_LOOKUP = {}

class CellType(Enum):
    ONE = (1, 0, 0, 255)
    TWO = (2, 0, 128, 0)
    THREE = (3, 255, 0, 0)
    FOUR = (4, 0, 0, 128)
    FIVE = (5, 128, 0, 0)
    SIX = (6, 0, 128, 128)
    SEVEN = (7, 128, 0, 128)
    EIGHT = (8, 128, 128, 0)
    HIDDEN = (9, 192, 192, 192)
    FLAG = (10, 0, 0, 0)

    def __init__(self, id, r, g, b):
        self.id = id
        self.rgb = (r, g, b)
        CELL_TYPE_MAPPING[id] = self
        RGB_LOOKUP[(r,g,b)] = self

class Cell():
    def __init__(self, x, y, val=CellType.HIDDEN):
        self.x = x
        self.y = y
        self.val = val
    def __repr__(self):
        return f"({self.x},{self.y})={self.val}"

class Minesweeper():
    def __init__(self, cells=None):
        self.cells = []
        self.max_x = 0
        self.max_y = 0
        if cells != None:
            self.add_cells(cells)
    def add_cells(self, new_cells: list):
        self.cells.extend(new_cells)
        for c in new_cells:
            if c.x > self.max_x:
                self.max_x = c.x
            if c.y > self.max_y:
                self.max_y = c.y
        self.sort_cells()
        self.verify()
    def sort_cells(self):
        self.cells.sort(key=lambda c: (c.x, c.y))
    def verify(self):
        if len(self.cells) <= 0:
            return
        cleaned = [self.cells.pop()]
        try:
            while True:
                p = self.cells.pop()
                if p.x != cleaned[-1].x or p.y != cleaned[-1].y:
                    cleaned.append(p)
        except IndexError:
            pass
        cleaned.reverse()
        self.cells = cleaned
    def get_neighbors(self, x, y):
        return [
            self.get(x-1,y+1), # bot left
            self.get(x-1,y), # mid left
            self.get(x-1,y-1), # top left
            self.get(x,y-1), # top center
            self.get(x+1,y-1), # top right
            self.get(x+1,y), # mid right
            self.get(x+1,y+1), # bot right
            self.get(x,y+1), # bot center
        ]
    def get(self, x, y):
        return self.__get(x,y,0,len(self.cells))
    def __get(self, x, y, bot, top):
        while bot < top:
            mid = bot + (top - bot) // 2
            c = self.cells[mid]
            
            if (x,y) == (c.x, c.y):
                return c
            elif (x,y) < (c.x, c.y):
                top = mid
            else: # elif (x,y) > (c.x, c.y):
                bot = mid + 1

        return None
    def export_to_img(self, path="minesweeper.png"):
        width, height = self.max_x+1, self.max_y+1
        img = Image.new("RGB", (width, height), color=(255,255,255))
        for c in self.cells:
            img.putpixel( (c.x,c.y), c.val.rgb )
        img.save(path)

    def save_board(self, path="board.mswpr", force_sparse=False, force_dense=False):
        assert self.max_x <= MAXINT_32 and self.max_y <= MAXINT_32, "Board is to big to save"

        if self.max_x > MAXINT_16:
            x_bytes = 4
        elif self.max_x > MAXINT_8:
            x_bytes = 2
        else:
            x_bytes = 1

        if self.max_y > MAXINT_16:
            y_bytes = 4
        elif self.max_y > MAXINT_8:
            y_bytes = 2
        else:
            y_bytes = 1

        if not force_sparse ^ force_dense:
            sparse_size = (len(self.cells) * (x_bytes + y_bytes + 1)) + 1
            dense_size = ((self.max_x+1)*(self.max_y+1) // 2) + 6
            if sparse_size < dense_size:
                return self.__save_board_sparse(path, x_bytes, y_bytes)
            else:
                return self.__save_board_dense(path)
        elif force_sparse:
            return self.__save_board_sparse(path, x_bytes, y_bytes)
        else: # elif force_dense:
            return self.__save_board_dense(path)

    def __save_board_dense(self, path):
    
        header = 0x80
        packed_header = header.to_bytes(1, "little")

        col_size = self.max_y + 1
        packed_col_size = col_size.to_bytes(4, "little")
        
        packer = struct.Struct(f"<B")

        with open(path, "wb") as f:
            f.write(packed_header)
            f.write(packed_col_size)
            i = 0
            x = 0
            y = 0
            odd = True
            buffer = 0
            c = self.cells[i]
            for x in range(0, self.max_x+1):
                for y in range(0, self.max_y+1):
                    if c != None and c.x == x and c.y == y:
                        to_write = c.val.id
                        i += 1
                        if i >= len(self.cells):
                            c = None
                        else:
                            c = self.cells[i]
                    else:
                        to_write = 0

                    if odd:
                        buffer = to_write
                        odd = False
                    else:
                        f.write(packer.pack((buffer << 4) | (to_write & 0x0F)))
                        odd = True

            if not odd:
                f.write(packer.pack(buffer << 4))


    def __save_board_sparse(self, path, x_bytes, y_bytes):
        x_bytes_char = STRUCT_BYTES_MAP.get(x_bytes)
        y_bytes_char = STRUCT_BYTES_MAP.get(y_bytes)

        meta_data = (x_bytes << 4) | (y_bytes)
        packed_meta_data = meta_data.to_bytes(1, "little")
        
        packer = struct.Struct(f"<{x_bytes_char}{y_bytes_char}B")

        with open(path, "wb") as f:
            f.write(packed_meta_data)
            for c in self.cells:
                f.write(packer.pack(c.x, c.y, c.val.id))

    def paste(self, overlay: Minesweeper, x, y):
        overlay_cells = []
        for c in overlay.cells:
            overlay_cells.append(Cell(c.x+x, c.y+y, c.val))
            self.add_cells(overlay_cells)

    def rotate(self, pad_mod=1):
        max_y = (((self.max_y // pad_mod) + 1) * pad_mod) - 1
        fm_x = 0
        fm_y = 0
        for c in self.cells:
            c.x, c.y = max_y - c.y, c.x
            if c.x > fm_x: fm_x = c.x
            if c.y > fm_y: fm_y = c.y
        self.max_x, self.max_y = fm_x, fm_y
        self.sort_cells()
    def rotated(self, pad_mod=1):
        c = copy.deepcopy(self)
        c.rotate(pad_mod=pad_mod)
        return c

    def flip_horizontal(self, pad_mod=1):
        max_y = (((self.max_y // pad_mod) + 1) * pad_mod) - 1
        fm_y = 0
        for c in self.cells:
            c.x, c.y = c.x, max_y - c.y
            if c.y > fm_y: fm_y = c.y
        self.max_y = fm_y
        self.sort_cells()

    def flip_vertical(self, pad_mod=1):
        max_x = (((self.max_x // pad_mod) + 1) * pad_mod) - 1
        fm_x = 0
        for c in self.cells:
            c.x, c.y = max_x - c.x, c.y
            if c.x > fm_x: fm_x = c.x
        self.max_x = fm_x
        self.sort_cells()

    def build_consistency_graph(self):
        graph = Graph()
        nodes = {}
        for c in self.cells:
            print(c)

            neighbors = self.get_neighbors(c.x, c.y)
            print(neighbors)

            if c.val == CellType.FLAG:
                continue

            elif c.val == CellType.HIDDEN:
                n = graph.add_node(f"({c.x},{c.y})V", 255)
                nodes[(c.x,c.y)] = n

            else: # c.val in [CellType.ONE, CellType.TWO, ..., CellType.EIGHT]:
                count = c.val.id
                for neighbor in neighbors:
                    if neighbor != None and neighbor.val == CellType.FLAG:
                        count -= 1
                n = graph.add_node(f"({c.x},{c.y})C", count)
                nodes[(c.x,c.y)] = n

            for i in range(0,4):
                if neighbors[i] != None and neighbors[i].val != CellType.FLAG:
                    z = nodes[(neighbors[i].x,neighbors[i].y)]
                    graph.add_edge(n,z)
                    graph.add_edge(z,n)
        print(graph.get_adjacency_list())
        return graph

    def to_matrix(self):
        board = [[0 for _ in range(self.max_y + 1)] for _ in range(self.max_x + 1)]
        for c in self.cells:
            val = c.val.id
            if val >= 9: val = None
            board[c.x][c.y] = val
        return board

    def check_consistency(self):
        return solve_minesweeper_consistency(self.to_matrix(), max_solutions_per_component=1)

def load_board(path):
    with open(path, "rb") as f:
        meta_data_packed = f.read(1)
        meta_data = struct.unpack("B", meta_data_packed)[0]

        if (meta_data & 0x80) == 0: # first bit = 0 -> original sparse format
            x_bytes = meta_data >> 4
            y_bytes = meta_data & 0x0F
            x_byte_char = STRUCT_BYTES_MAP.get(x_bytes)
            y_byte_char = STRUCT_BYTES_MAP.get(y_bytes)
            packer = struct.Struct(f"<{x_byte_char}{y_byte_char}B")
            binary = f.read()
            cells = [
                Cell(x, y, CELL_TYPE_MAPPING.get(t))
                for x, y, t in packer.iter_unpack(binary)
            ]
            return Minesweeper(cells)
        else: # first bit = 1 -> new dense format
            col_size = int.from_bytes(f.read(4), byteorder="little")

            cells = []
            binary = f.read()
            for byte_num, byte in enumerate(binary):
                if byte > 0:
                    left_side = byte >> 4
                    right_side = byte & 0x0F

                    if left_side > 0:
                        left_count = byte_num*2
                        l_x, l_y = left_count // col_size, left_count % col_size
                        cells.append(Cell(l_x, l_y, CELL_TYPE_MAPPING.get(left_side)))

                    if right_side > 0:
                        right_count = (byte_num*2) + 1
                        r_x, r_y = right_count // col_size, right_count % col_size
                        cells.append(Cell(r_x, r_y, CELL_TYPE_MAPPING.get(right_side)))
            return Minesweeper(cells)


def load_board_csv(path):
    with open(path, mode="r", newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        arr = list(reader)

    cells = []
    for y, row in enumerate(arr):
        for x, val in enumerate(row):
            ct = None
            if val == None: break
            elif val == "1": ct = CellType.ONE
            elif val == "2": ct = CellType.TWO
            elif val == "3": ct = CellType.THREE
            elif val == "4": ct = CellType.FOUR
            elif val == "5": ct = CellType.FIVE
            elif val == "6": ct = CellType.SIX
            elif val == "7": ct = CellType.SEVEN
            elif val == "8": ct = CellType.EIGHT
            elif val == "F": ct = CellType.FLAG
            elif val == "?": ct = CellType.HIDDEN

            if ct == None: continue
            cells.append(Cell(x, y, ct))

    return Minesweeper(cells)

def load_board_png(path):
    img = Image.open(path).convert("RGB")
    pixels = img.load()

    width, height = img.size

    # Loop through every pixel row by row (top to bottom, left to right)
    cells = []
    for y in range(height):
        for x in range(width):
            r, g, b = pixels[x, y]
            ct = RGB_LOOKUP.get((r,g,b))
            if ct != None:
                cells.append(Cell(x,y,ct))

    return Minesweeper(cells)

def build_xor_gate():
    nand = load_board_csv("gates/csv/nand.csv")
    notg = load_board_csv("gates/csv/not.csv")
    split1 = load_board_csv("gates/csv/split1.csv")
    split2 = load_board_csv("gates/csv/split2.csv")
    split3 = load_board_csv("gates/csv/split3.csv")
    split4 = load_board_csv("gates/csv/split4.csv")
    split6 = load_board_csv("gates/csv/split6.csv")
    wire_r = load_board_csv("gates/csv/wire.csv")
    wire_d = wire_r.rotated(pad_mod=3)
    wire_u = wire_d.rotated(pad_mod=3).rotated(pad_mod=3)

    board = Minesweeper()

    board.paste(split1, 0, 0)
    board.paste(split3, 45, 0)
    board.paste(split3, 90, 18)
    board.paste(split4, 0, 75)
    board.paste(split2, 45, 39)
    board.paste(split6, 45, 75)
    board.paste(split6, 90, 57)

    board.paste(notg, 18, 3)
    board.paste(notg, 18, 75)

    board.paste(nand, 9, 30)
    board.paste(nand, 54, 12)
    board.paste(nand, 54, 48)
    board.paste(nand, 99, 30)
    
    for i in range(30, 45, 3):
        board.paste(wire_r, i, 6)

    for i in range(30, 45, 3):
        board.paste(wire_r, i, 78)

    for i in range(12, 30, 3):
        board.paste(wire_d, 12, i)

    for i in range(57, 75, 3):
        board.paste(wire_u, 12, i)

    board.save_board("gates/mswpr/xor.mswpr")
    board.export_to_img("gates/png/xor.png")

    return board

def build_crossover():
    xor = build_xor_gate()
    notg = load_board_csv("gates/csv/not.csv")
    notg_u = notg.rotated(pad_mod=3).rotated(pad_mod=3).rotated(pad_mod=3)
    wire_r = load_board_csv("gates/csv/wire.csv")
    wire_d = wire_r.rotated(pad_mod=3)
    wire_l = wire_d.rotated(pad_mod=3)
    wire_u = wire_l.rotated(pad_mod=3)
    split1_u = load_board_csv("gates/csv/split1.csv").rotated(pad_mod=3).rotated(pad_mod=3).rotated(pad_mod=3)

    split6_d = load_board_csv("gates/csv/split6.csv").rotated(pad_mod=3)
    split6_u = split6_d.rotated(pad_mod=3).rotated(pad_mod=3)

    split3_l = load_board_csv("gates/csv/split3.csv").rotated(pad_mod=3).rotated(pad_mod=3)
    split3_u = split3_l.rotated(pad_mod=3)
    split2 = load_board_csv("gates/csv/split2.csv")
    split2_u = split2.rotated(pad_mod=3).rotated(pad_mod=3).rotated(pad_mod=3)


    split6 = load_board_csv("gates/csv/split6.csv")

    board = Minesweeper()

    board.paste(split6, 0, 102)
    for i in range(84, 102, 3):
        board.paste(wire_u, 12, i)

    board.paste(split1_u, 6, 66)
    board.paste(notg_u, 9, 54)
    notg_u.export_to_img("gates/png/notg_u.png")

    for i in range(30, 54, 3):
        board.paste(wire_u, 12, i)

    board.paste(split3_u, 6, 9)

    for i in range(18, 171, 3):
        board.paste(wire_r, i, 15)

    board.paste(xor, 18, 63)
    board.paste(xor, 171, 9)
    board.paste(xor, 171, 120)

    board.paste(split2, 153, 102)
    board.paste(split3_u, 159, 81)
    board.paste(wire_d, 165, 111)
    board.paste(split6_d, 159, 114)
    board.paste(split6, 306, 48)
    for i in range(21, 48, 3):
        board.paste(wire_u, 318, i)
    board.paste(split6_u, 315, 0)
    for i in range(177, 315, 3):
        board.paste(wire_l, i, 6)
    board.paste(split3_l, 156, 3)

    board.paste(wire_u, 162, 0)
    board.paste(split6, 306, 159)
    for i in range(120, 159, 3):
        board.paste(wire_u, 318, i)
    board.paste(split3_u, 312, 99)

    board.paste(split2_u, 159, 192)
    board.paste(wire_r, 168, 198)

    for i in range(27, 159, 3):
        board.paste(wire_l, i, 198)
    board.paste(split3_l, 6, 195)

    for i in range(156, 195, 3):
        board.paste(wire_u, 12, i)

    board.paste(split3_u, 6, 135)

    board.paste(wire_r, 324, 105)

    board.flip_horizontal(pad_mod=3)

    board.save_board("gates/mswpr/crossover.mswpr")
    board.export_to_img("gates/png/crossover.png")

    return board

def build_spaced_and():

    board = Minesweeper()

    andg = load_board_csv("gates/csv/and.csv")
    wire_r = load_board_csv("gates/csv/wire.csv")
    wire_u = wire_r.rotated(pad_mod=3).rotated(pad_mod=3).rotated(pad_mod=3)
    split3 = load_board_csv("gates/csv/split3.csv")
    split3_u = split3.rotated(pad_mod=3).rotated(pad_mod=3).rotated(pad_mod=3)

    board.paste(andg, 486, 93)
    board.paste(split3_u, 156, 81)
    board.paste(split3, 477, 81)
    
    for i in range(102, 213, 3):
        board.paste(wire_u, 162, i)
    for i in range(168, 477, 3):
        board.paste(wire_r, i, 87)
    for i in range(120, 213, 3):
        board.paste(wire_u, 489, i)
    for i in range(510, 654, 3):
        board.paste(wire_r, i, 105)

    board.flip_horizontal()

    board.save_board("gates/mswpr/spaced_and.mswpr")
    board.export_to_img("gates/png/spaced_and.png")

def build_elbow():
    board = Minesweeper()
    wire_r = load_board_csv("gates/csv/wire.csv")
    wire_d = wire_r.rotated(pad_mod=3)
    split3 = load_board_csv("gates/csv/split3.csv")
    for i in range(0,150,3):
        board.paste(wire_r, i, 105)
    board.paste(split3, 150, 99)
    for i in range(111, 213, 3):
        board.paste(wire_d, 162, i)

    board.save_board("gates/mswpr/elbow.mswpr")
    board.export_to_img("gates/png/elbow.png")

def build_wire():
    board = Minesweeper()
    wire_r = load_board_csv("gates/csv/wire.csv")
    for i in range(0,327,3):
        board.paste(wire_r, i, 105)
    board.save_board("gates/mswpr/wire_r.mswpr")
    board.export_to_img("gates/png/wire_r.png")

def build_wire_d():
    board = Minesweeper()
    wire_d = load_board_csv("gates/csv/wire.csv").rotated(pad_mod=3)
    for i in range(0,213,3):
        board.paste(wire_d, 162, i)
    board.save_board("gates/mswpr/wire_d.mswpr")
    board.export_to_img("gates/png/wire_d.png")

def build_one():
    board = Minesweeper()
    end = load_board_csv("gates/csv/end.csv").rotated(pad_mod=3)
    board.paste(end, 162, 0)
    board.save_board("gates/mswpr/one.mswpr")
    board.export_to_img("gates/png/one.png")

def build_source():
    board = Minesweeper()
    end = load_board_csv("gates/csv/source.csv")
    board.paste(end, 321, 102)
    board.save_board("gates/mswpr/source.mswpr")
    board.export_to_img("gates/png/source.png")

def build_t():
    board = Minesweeper()
    wire_r = load_board_csv("gates/csv/wire.csv")
    wire_d = wire_r.rotated(pad_mod=3)
    split3 = load_board_csv("gates/csv/split1.csv")
    notg = load_board_csv("gates/csv/not.csv")
    for i in range(0,150,3):
        board.paste(wire_r, i, 105)
    board.paste(split3, 150, 99)
    for i in range(111, 213, 3):
        board.paste(wire_d, 162, i)

    board.paste(notg, 168, 102)
    for i in range(180, 327, 3):
        board.paste(wire_r, i, 105)

    board.save_board("gates/mswpr/t.mswpr")
    board.export_to_img("gates/png/t.png")

def build_or():
    or_gate = Minesweeper()

    nand = load_board_csv("gates/csv/nand.csv")
    split3 = load_board_csv("gates/csv/split3.csv")
    split6 = load_board_csv("gates/csv/split6.csv")
    notg = load_board_csv("gates/csv/not.csv")

    or_gate.paste(nand, 21, 12)
    or_gate.paste(notg, 0, 3)
    or_gate.paste(notg, 0, 39)
    or_gate.paste(split3, 12, 0)
    or_gate.paste(split6, 12, 39)

    or_gate.export_to_img("gates/png/just_or.png")

    board = Minesweeper()

    wire_r = load_board_csv("gates/csv/wire.csv")
    wire_u = wire_r.rotated(pad_mod=3).rotated(pad_mod=3).rotated(pad_mod=3)
    split3 = load_board_csv("gates/csv/split3.csv")
    split3_u = split3.rotated(pad_mod=3).rotated(pad_mod=3).rotated(pad_mod=3)

    board.paste(or_gate, 516, 81)
    board.paste(split3_u, 156, 81)
    
    for i in range(102, 213, 3):
        board.paste(wire_u, 162, i)
    for i in range(168, 515, 3):
        board.paste(wire_r, i, 87)
    for i in range(138, 213, 3):
        board.paste(wire_u, 489, i)
    for i in range(573, 654, 3):
        board.paste(wire_r, i, 105)

    board.paste(split3_u, 483, 117)
    for i in range(495, 516, 3):
        board.paste(wire_r, i, 123)
    
    board.flip_horizontal()

    board.save_board("gates/mswpr/or.mswpr")
    board.export_to_img("gates/png/or.png")

def build_not():
    board = Minesweeper()

    wire_r = load_board_csv("gates/csv/wire.csv")
    wire_d = wire_r.rotated(pad_mod=3)
    split6_d = load_board_csv("gates/csv/split6.csv").rotated(pad_mod=3)
    notg = load_board_csv("gates/csv/not.csv")

    for i in range(0, 93, 3):
        board.paste(wire_d, 162, i)
    board.paste(split6_d, 156, 93)
    board.paste(notg, 168, 102)
    for i in range(180, 327, 3):
        board.paste(wire_r, i, 105)

    board.save_board("gates/mswpr/not.mswpr")
    board.export_to_img("gates/png/not.png")

def build_spaced_xor():
    board = Minesweeper()

    xor = build_xor_gate()
    wire_r = load_board_csv("gates/csv/wire.csv")
    wire_u = wire_r.rotated(pad_mod=3).rotated(pad_mod=3).rotated(pad_mod=3)
    split6_r = load_board_csv("gates/csv/split6.csv")
    split3_u = load_board_csv("gates/csv/split3.csv").rotated(pad_mod=3).rotated(pad_mod=3).rotated(pad_mod=3)

    board.paste(xor, 495, 81)
    board.paste(split3_u, 156, 81)
    board.paste(split3_u, 483, 153)
    board.paste(split6_r, 630, 120)
    board.paste(split3_u, 636, 99)
    
    for i in range(102, 213, 3):
        board.paste(wire_u, 162, i)
    for i in range(168, 495, 3):
        board.paste(wire_r, i, 87)
    for i in range(174, 213, 3):
        board.paste(wire_u, 489, i)
    for i in range(648, 654, 3):
        board.paste(wire_r, i, 105)
    
    board.flip_horizontal()
    
    board.save_board("gates/mswpr/spaced_xor.mswpr")
    board.export_to_img("gates/png/spaced_xor.png")

def generate_spaced_mswpr_files():
    build_xor_gate()
    build_crossover()
    build_spaced_and()
    build_wire()
    build_elbow()
    build_source()
    build_one()
    build_wire_d()
    build_t()
    build_not()
    build_or()
    build_spaced_xor()

    # o = load_board("gates/mswpr/or.mswpr")
    # o.export_to_img("test.png")

    # o.save_board(path="dense_test.mswpr",force_dense=True)
    # o.save_board(path="sparse_test.mswpr",force_sparse=True)

def test_xor():
    xor = build_xor_gate()
    board = Minesweeper()
    src = load_board_csv("gates/csv/source.csv")
    one = load_board_csv("gates/csv/end.csv")
    board.paste(src, 0, 3)
    board.paste(src, 0, 75)
    board.paste(xor, 6, 0)
    board.paste(one, 141, 42)
    board.export_to_img("xor_test.png")
    print(board.check_consistency())

def test_split():
    board = Minesweeper()
    split3 = load_board_csv("gates/csv/split3.csv")
    split6 = load_board_csv("gates/csv/split6.csv").rotated(pad_mod=3)
    src = load_board_csv("gates/csv/source.csv")
    one = load_board_csv("gates/csv/end.csv")
    board.paste(src, 0, 3)
    board.paste(split3, 6, 0)
    board.paste(split6, 12,12)
    board.paste(one, 24,24)
    board.export_to_img("split_test.png")
    print(board.check_consistency())

def test_nand():
    board = Minesweeper()
    nand = load_board_csv("gates/csv/nand.csv")
    src_d = load_board_csv("gates/csv/source.csv").rotated(pad_mod=3)
    src_u = src_d.rotated(pad_mod=3).rotated(pad_mod=3)
    one = load_board_csv("gates/csv/end.csv")
    board.paste(src_d, 0, 0)
    board.paste(nand, 0, 6)
    board.paste(src_u, 0, 33)
    board.paste(one, 36, 18)
    board.export_to_img("nand_test.png")
    print(board.check_consistency())

def test_and():
    board = load_board_csv("gates/csv/and_test.csv")
    board.export_to_img("and_test.png")
    print(board.check_consistency())

def test_crossover():
    src_r = load_board_csv("gates/csv/source.csv")
    src_d = src_r.rotated(pad_mod=3)
    one_r = load_board_csv("gates/csv/end.csv")
    one_d = one_r.rotated(pad_mod=3)
    one_l = one_d.rotated(pad_mod=3)
    one_u = one_l.rotated(pad_mod=3)
    crossover = build_crossover()

    board = Minesweeper()

    board.paste(crossover, 6, 6)


    board.paste(src_d, 165, 0)
    board.paste(src_r, 0, 108)
    board.add_cells([
        Cell(169, 5, CellType.ONE), #
        Cell(5, 112, CellType.ONE) #
    ])
    # board.paste(one_r, 333, 111)
    # board.paste(one_d, 168, 219)

    # board.paste(one_u, 168, 3)
    # board.paste(one_l, 3, 111)

    board.paste(one_r, 332, 111)
    board.paste(one_d, 168, 218)

    board.export_to_img("crossover_test.png")
    print(board.check_consistency())

if __name__ == "__main__":
    # and_gate = load_board_csv("gates/csv/and.csv")
    # and_gate.build_consistency_graph()
    generate_spaced_mswpr_files()
    # print("hi")
    # b = load_board_csv("gates/csv/and_test.csv")
    # print(b.check_consistency())
    # print("TESTING XOR")
    # test_xor()
    # print("TESTING SPLIT")
    # test_split()
    # print("TESTING NAND")
    # test_nand()
    # print("TESTING AND")
    # test_and()
    # print("TESTING CROSSOVER")
    # test_crossover()
    # b = load_board_png("testing.png")
    # print(b.check_consistency())