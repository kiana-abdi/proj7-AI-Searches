import tkinter as tk
from tkinter import ttk
import heapq
from collections import deque
import time
import math
import random

class SearchGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Search Algorithm Project")
        self.root.configure(bg="#F7EBFC")
        self.delay = 0.05
        self.tree_config = {"X_STEP": 40, "Y_STEP": 70}
        self.mode = "MAP" 
        self.results_table = []
        
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TButton", padding=6, relief="flat", background="#DDB7F6", foreground="black", font=("Segoe UI", 9, "bold"))
        style.map("TButton", background=[("active", "#C59AF2")])
        
        left_container = tk.Frame(self.root, bg="#F5D7FF", width=250)
        left_container.pack(side="left", fill="y")

        canvas = tk.Canvas(left_container, bg="#F5D7FF", highlightthickness=0)
        canvas.pack(side="left", fill="both", expand=True)

        scrollbar = tk.Scrollbar(left_container, orient="vertical", command=canvas.yview)
        scrollbar.pack(side="right", fill="y")

        canvas.configure(yscrollcommand=scrollbar.set)

        left_frame = tk.Frame(canvas, bg="#F5D7FF")
        canvas.create_window((0, 0), window=left_frame, anchor="nw")

        
        center_frame = tk.Frame(root, bg="#F7EBFC")
        center_frame.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        
        log_frame = tk.Frame(root, bg="#F7EBFC")
        log_frame.pack(side="right", fill="y")
        
        tk.Label(center_frame, text="Romania Map", bg="#F7EBFC", font=("Segoe UI", 10, "bold"), fg="#7A3EA1").pack(pady=(0, 5))
        self.map_canvas = tk.Canvas(center_frame, bg="#FFF9FF", width=650, height=400, highlightthickness=2, highlightbackground="#CFA7E8")
        self.map_canvas.pack(padx=5, pady=5)
        
        tk.Label(center_frame, text="Search Tree", bg="#F7EBFC", font=("Segoe UI", 10, "bold"), fg="#7A3EA1").pack(pady=(5, 5))
        self.tree_canvas = tk.Canvas(center_frame, bg="#FFF9FF", width=650, height=400, scrollregion=(0, 0, 3000, 3000), highlightthickness=2, highlightbackground="#CFA7E8")
        self.tree_canvas.pack(padx=5, pady=5, fill="both", expand=True)
        
        vbar = tk.Scrollbar(self.tree_canvas, orient=tk.VERTICAL)
        vbar.pack(side=tk.RIGHT, fill=tk.Y)
        vbar.config(command=self.tree_canvas.yview)
        hbar = tk.Scrollbar(self.tree_canvas, orient=tk.HORIZONTAL)
        hbar.pack(side=tk.BOTTOM, fill=tk.X)
        hbar.config(command=self.tree_canvas.xview)
        self.tree_canvas.config(yscrollcommand=vbar.set, xscrollcommand=hbar.set)
        
        tk.Label(left_frame, text="Buttons", bg="#F5D7FF", font=("Segoe UI", 11, "bold"), fg="#5C2E7E").pack(pady=5)
        ttk.Button(left_frame, text="Load Romania Map", command=self.load_map).pack(pady=2, padx=10, fill="x")
        ttk.Button(left_frame, text="Load Grid Maze", command=self.load_grid).pack(pady=2, padx=10, fill="x")
        ttk.Button(left_frame, text="Load 8-Puzzle", command=self.load_puzzle).pack(pady=2, padx=10, fill="x")
        
        tk.Label(left_frame, text="Uninformed Search", bg="#F5D7FF", font=("Segoe UI", 10, "bold"), fg="#5C2E7E").pack(pady=(10,2))
        ttk.Button(left_frame, text="BFS", command=lambda: self.run_algo(self.bfs_search, "BFS")).pack(pady=2, padx=10, fill="x")
        ttk.Button(left_frame, text="DFS", command=lambda: self.run_algo(self.dfs_search, "DFS")).pack(pady=2, padx=10, fill="x")

        tk.Label(left_frame, text="DLS Depth Limit", bg="#F5D7FF").pack(pady=(5,0))
        self.dls_limit_var = tk.IntVar(value=3)
        tk.Entry(left_frame, textvariable=self.dls_limit_var).pack(padx=10, fill="x")

        ttk.Button(left_frame, text="DLS", command=lambda: self.run_algo(self.dls_search_entry, "DLS")).pack(pady=2, padx=10, fill="x")
        ttk.Button(left_frame, text="UCS", command=lambda: self.run_algo(self.ucs_search, "UCS")).pack(pady=2, padx=10, fill="x")
        ttk.Button(left_frame, text="IDS", command=lambda: self.run_algo(self.ids_search, "IDS")).pack(pady=2, padx=10, fill="x")
        ttk.Button(left_frame, text="Bidirectional BFS", command=lambda: self.run_algo(self.bidirectional_search, "Bi-Dir")).pack(pady=2, padx=10, fill="x")
        
        tk.Label(left_frame, text="Informed Search", bg="#F5D7FF", font=("Segoe UI", 10, "bold"), fg="#5C2E7E").pack(pady=(10,2))
        ttk.Button(left_frame, text="Greedy Best-First", command=lambda: self.run_algo(self.greedy_search, "Greedy")).pack(pady=2, padx=10, fill="x")
        ttk.Button(left_frame, text="A*", command=lambda: self.run_algo(self.astar_search, "A*")).pack(pady=2, padx=10, fill="x")
        ttk.Button(left_frame, text="IDA*", command=lambda: self.run_algo(self.ida_star_search, "IDA*")).pack(pady=2, padx=10, fill="x")
        ttk.Button(left_frame, text="RBFS", command=lambda: self.run_algo(self.rbfs_search, "RBFS")).pack(pady=2, padx=10, fill="x")
        
        tk.Label(left_frame, text="Extra", bg="#F5D7FF", font=("Segoe UI", 10, "bold"), fg="#5C2E7E").pack(pady=(10,2))
        ttk.Button(left_frame, text="N-Queens Backtracking", command=self.run_nqueens).pack(pady=2, padx=10, fill="x")
        ttk.Button(left_frame, text="Metrics Table", command=self.show_comparison_table).pack(pady=2, padx=10, fill="x")


        tk.Label(left_frame, text="Speed", bg="#F5D7FF", font=("Segoe UI", 9)).pack(pady=(10,0))
        self.speed_scale = tk.Scale(left_frame, from_=0.0, to=1.0, resolution=0.05, orient="horizontal", bg="#F5D7FF", command=self.update_speed, length=200)
        self.speed_scale.set(self.delay)
        self.speed_scale.pack(padx=10)
        
        tk.Label(log_frame, text="Logs & Metrics", bg="#F7EBFC", fg="#7A3EA1", font=("Segoe UI", 11, "bold")).pack(pady=5)
        log_container = tk.Frame(log_frame)
        log_container.pack(fill="both", expand=True, padx=5, pady=5)

        self.log_text = tk.Text(log_container, wrap="none")
        self.log_text.grid(row=0, column=0, sticky="nsew")

        v_scroll = tk.Scrollbar(log_container,orient="vertical",command=self.log_text.yview)
        v_scroll.grid(row=0, column=1, sticky="ns")

        h_scroll = tk.Scrollbar(log_container,orient="horizontal",command=self.log_text.xview)
        h_scroll.grid(row=1, column=0, sticky="ew")

        self.log_text.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)

        log_container.rowconfigure(0, weight=1)
        log_container.columnconfigure(0, weight=1)

        
        self.setup_data()
        self.reset_objects()

        left_frame.update_idletasks()
        canvas.configure(scrollregion=canvas.bbox("all"))


    def setup_data(self):
        self.city_positions = {
            "Arad": (80, 140), "Zerind": (90, 70), "Oradea": (160, 50), "Sibiu": (200, 170),
            "Fagaras": (290, 180), "Rimnicu Vilcea": (230, 240), "Pitesti": (300, 280),
            "Bucharest": (380, 320), "Craiova": (250, 340), "Dobreta": (160, 330),
            "Mehadia": (140, 280), "Lugoj": (140, 240), "Timisoara": (90, 230),
            "Giurgiu": (360, 380), "Urziceni": (420, 270), "Vaslui": (470, 210),
            "Iasi": (460, 150), "Neamt": (400, 120), "Hirsova": (470, 300), "Eforie": (490, 350)
        }
        self.romania_edges = {
            "Arad": [("Zerind", 75), ("Sibiu", 140), ("Timisoara", 118)],
            "Zerind": [("Oradea", 71), ("Arad", 75)],
            "Oradea": [("Sibiu", 151), ("Zerind", 71)],
            "Sibiu": [("Fagaras", 99), ("Rimnicu Vilcea", 80), ("Arad", 140), ("Oradea", 151)],
            "Fagaras": [("Bucharest", 211), ("Sibiu", 99)],
            "Rimnicu Vilcea": [("Pitesti", 97), ("Sibiu", 80), ("Craiova", 146)],
            "Pitesti": [("Bucharest", 101), ("Rimnicu Vilcea", 97), ("Craiova", 138)],
            "Bucharest": [("Giurgiu", 90), ("Pitesti", 101), ("Fagaras", 211), ("Urziceni", 85)],
            "Craiova": [("Pitesti", 138), ("Rimnicu Vilcea", 146), ("Dobreta", 120)],
            "Dobreta": [("Mehadia", 75), ("Craiova", 120)],
            "Mehadia": [("Lugoj", 70), ("Dobreta", 75)],
            "Lugoj": [("Timisoara", 111), ("Mehadia", 70)],
            "Timisoara": [("Arad", 118), ("Lugoj", 111)],
            "Giurgiu": [("Bucharest", 90)],
            "Urziceni": [("Bucharest", 85), ("Vaslui", 142), ("Hirsova", 98)],
            "Vaslui": [("Urziceni", 142), ("Iasi", 92)],
            "Iasi": [("Neamt", 87), ("Vaslui", 92)],
            "Neamt": [("Iasi", 87)],
            "Hirsova": [("Urziceni", 98), ("Eforie", 86)],
            "Eforie": [("Hirsova", 86)]
        }
        self.romania_h = {
            "Arad": 366, "Bucharest": 0, "Craiova": 160, "Dobreta": 242, "Eforie": 161,
            "Fagaras": 176, "Giurgiu": 77, "Hirsova": 151, "Iasi": 226, "Lugoj": 244,
            "Mehadia": 241, "Neamt": 234, "Oradea": 380, "Pitesti": 100, "Rimnicu Vilcea": 193,
            "Sibiu": 253, "Timisoara": 329, "Urziceni": 80, "Vaslui": 199, "Zerind": 374
        }
        self.grid = None
        self.puzzle_start = None
        self.puzzle_goal = (1, 2, 3, 4, 5, 6, 7, 8, 0)
    
    def reset_objects(self):
        self.map_node_objects = {}
        self.map_metric_label_objects = {}
        self.tree_node_objects = {}
        self.tree_metric_label_objects = {}
        self.map_canvas.delete("all")
        self.tree_canvas.delete("all")

    def update_speed(self, val):
        self.delay = float(val)

    def load_map(self):
        self.reset_objects()
        self.mode = "MAP"
        self.grid = None
        self.draw_romania_map()
        self.log("Loaded: Romania Map")

    def load_grid(self):
        self.reset_objects()
        self.mode = "GRID"
        self.grid_cols = 12
        self.grid_rows = 9
        self.grid = [
            [0,0,0,0,0,1,0,0,0,0,0,0],
            [1,1,0,1,0,1,0,1,1,1,1,0],
            [0,0,0,1,0,0,0,1,0,0,0,0],
            [0,1,1,1,0,1,1,1,0,1,1,0],
            [0,0,0,0,0,0,0,0,0,1,0,0],
            [0,1,0,1,1,1,1,1,0,1,0,0],
            [0,1,0,0,0,0,1,0,0,1,1,1],
            [0,0,0,1,1,0,0,0,0,0,0,0],
            [0,0,0,0,0,0,0,1,0,0,0,0]
        ]
        self.grid_start = (0,0)
        self.grid_goal = (11,8)
        self.draw_grid()
        self.log("Loaded: Grid Maze")

    def load_puzzle(self):
        self.reset_objects()
        self.mode = "PUZZLE"
        self.grid = None
        self.puzzle_start = (1, 2, 3, 0, 5, 6, 4, 7, 8) 
        self.draw_puzzle(self.puzzle_start)
        self.log("Loaded: 8-Puzzle")
        self.log("Start: " + str(self.puzzle_start))
        self.log("Goal : " + str(self.puzzle_goal))

    def draw_romania_map(self):
        self.map_canvas.delete("all")
        all_edges = set()
        for city, neighbors in self.romania_edges.items():
            x1, y1 = self.city_positions[city]
            for nb, dist in neighbors:
                edge = tuple(sorted((city, nb)))
                if edge in all_edges: 
                    continue
                all_edges.add(edge)
                x2, y2 = self.city_positions[nb]
                self.map_canvas.create_line(x1, y1, x2, y2, fill="#A97FFB", width=2)
                mx, my = (x1+x2)/2, (y1+y2)/2
                self.map_canvas.create_text(mx, my-8, text=str(dist), font=("Consolas", 7, "bold"), fill="#3498DB")
        for city, (x, y) in self.city_positions.items():
            r = 16
            oid = self.map_canvas.create_oval(x-r, y-r, x+r, y+r, fill="#FAD7FF", outline="#9B59B6", width=2)
            self.map_node_objects[city] = oid
            self.map_canvas.create_text(x, y, text=city, font=("Segoe UI", 8, "bold"), fill="#5C2E7E")
            self.map_metric_label_objects[city] = self.map_canvas.create_text(x, y+r+20, text="", font=("Consolas", 7), fill="#34495E")

    def draw_grid(self):
        self.map_canvas.delete("all")
        self.cell_size = 35
        ox, oy = 20, 20
        for y in range(self.grid_rows):
            for x in range(self.grid_cols):
                x1, y1 = ox + x*self.cell_size, oy + y*self.cell_size
                x2, y2 = x1 + self.cell_size, y1 + self.cell_size
                tag = f"cell_{x}_{y}"
                fill = "#FFFFFF" if self.grid[y][x]==0 else "#444444"
                rect = self.map_canvas.create_rectangle(x1, y1, x2, y2, fill=fill, outline="#DDDDDD", tags=tag)
                self.map_node_objects[tag] = rect
                if (x,y) == self.grid_start:
                    self.map_canvas.create_text(x1+10, y1+10, text="S", font=("Arial", 10, "bold"))
                if (x,y) == self.grid_goal:
                    self.map_canvas.create_text(x2-10, y2-10, text="G", font=("Arial", 10, "bold"))

    def draw_puzzle(self, state):
        self.map_canvas.delete("all")
        self.map_node_objects = {}
        start_x, start_y = 150, 50
        cell_w = 80
        for i in range(9):
            r, c = i // 3, i % 3
            val = state[i]
            x1 = start_x + c * cell_w
            y1 = start_y + r * cell_w
            x2, y2 = x1 + cell_w, y1 + cell_w
            fill = "#FAD7FF" if val != 0 else "#FFFFFF"
            rect = self.map_canvas.create_rectangle(x1, y1, x2, y2, fill=fill, outline="#9B59B6", width=3)
            if val != 0:
                self.map_canvas.create_text((x1+x2)/2, (y1+y2)/2, text=str(val), font=("Segoe UI", 24, "bold"), fill="#5C2E7E")

    def visualize_step(self, current_node, parent_map, frontier, algo_name, g=0, h=0, f=0):
        if self.mode == "PUZZLE":
            self.draw_puzzle(current_node)
        elif self.mode == "GRID":
            tag = f"cell_{current_node[0]}_{current_node[1]}"
            if tag in self.map_node_objects:
                self.map_canvas.itemconfig(self.map_node_objects[tag], fill="#F0E68C")
        else: 
            if current_node in self.map_node_objects:
                self.map_canvas.itemconfig(self.map_node_objects[current_node], fill="#F0E68C")
                
                if "Greedy" in algo_name:
                    txt = f"h={h}"
                elif "A*" in algo_name:
                    txt = f"g={g}\nh={h}\nf={f}"
                else:
                    txt = "v"
                
                self.map_canvas.itemconfig(self.map_metric_label_objects[current_node], text=txt)
        
        if len(parent_map) < 80:
            self.draw_tree(parent_map, current_node, frontier)
        
        if self.delay > 0:
            self.root.update()
            time.sleep(self.delay)
        else:
             if len(parent_map) % 20 == 0:
                 self.root.update()

    def draw_tree(self, parent_map, current, frontier):

        self.tree_canvas.configure(scrollregion=(0, 0, 3000, 2000))
        
        self.tree_canvas.delete("all")
        self.tree_node_objects = {}
        if not parent_map: return
        
        roots = [n for n, p in parent_map.items() if p is None]
        if not roots: return
        root = roots[0]
        
        center_x = 1500
        q = deque([(root, 0, center_x, 40)]) 
        
        if not hasattr(self, '_tree_scrolled'):
            self.tree_canvas.xview_moveto(0.35)
            self._tree_scrolled = True

        processed_draw = set()

        while q:
            node, depth, x, y = q.popleft()
            if node in processed_draw: continue
            processed_draw.add(node)
            
            color = "#FAD7FF"
            if node == current: color = "#FF007F"
            elif node in frontier: color = "#B0E0E6"
            
            sz = 8 if self.mode != "PUZZLE" else 3
            oid = self.tree_canvas.create_oval(x-sz, y-sz, x+sz, y+sz, fill=color, outline="#9B59B6")
            self.tree_node_objects[node] = oid
            
            if self.mode != "PUZZLE":
                label = str(node)[:5]
                self.tree_canvas.create_text(x, y-sz-7, text=label, font=("Tahoma", 7), fill="#333")
            
            children = [k for k, v in parent_map.items() if v == node]
            n = len(children)
            if n > 0:
                h_spacing = max(20, 60 / (depth + 0.7)) 
                
                start_x = x - ((n - 1) * h_spacing) / 2
                
                for i, child in enumerate(children):
                    cx = start_x + (i * h_spacing)
                    cy = y + 55 
                    
                    self.tree_canvas.create_line(x, y+sz, cx, cy-sz, fill="#CCC")
                    q.append((child, depth + 1, cx, cy))

    def get_neighbors(self, state):
        if self.mode == "GRID":
            x, y = state
            moves = []
            for dx, dy in [(-1,0), (1,0), (0,-1), (0,1)]:
                nx, ny = x+dx, y+dy
                if 0<=nx<self.grid_cols and 0<=ny<self.grid_rows and self.grid[ny][nx]==0:
                    moves.append(((nx,ny), 1))
            return moves
        elif self.mode == "PUZZLE":
            idx = state.index(0)
            r, c = idx // 3, idx % 3
            moves = []
            for dr, dc in [(-1,0), (1,0), (0,-1), (0,1)]:
                nr, nc = r+dr, c+dc
                if 0<=nr<3 and 0<=nc<3:
                    nidx = nr*3 + nc
                    lst = list(state)
                    lst[idx], lst[nidx] = lst[nidx], lst[idx]
                    moves.append((tuple(lst), 1))
            return moves
        else:
            return self.romania_edges.get(state, [])

    def heuristic(self, a, b):
        if self.mode == "GRID":
            return abs(a[0]-b[0]) + abs(a[1]-b[1])
        elif self.mode == "PUZZLE":
            dist = 0
            for i in range(9):
                val = a[i]
                if val != 0:
                    target_idx = b.index(val)
                    r1, c1 = i // 3, i % 3
                    r2, c2 = target_idx // 3, target_idx % 3
                    dist += abs(r1-r2) + abs(c1-c2)
            return dist
        else:
            return self.romania_h.get(a, 0)

    def reconstruct_path(self, parent, goal):
        path = []
        curr = goal
        while curr is not None:
            path.append(curr)
            curr = parent.get(curr)
        return path[::-1]

    def get_path_cost(self, path):
        cost =0
        for i in range(len(path)-1):
            if self.mode == "MAP":
                for nb, w in self.romania_edges.get(path[i], []):
                    if nb == path[i+1]:
                        cost += w
                        break
            else:
                cost += 1
        return cost

    def bfs_search(self, start, goal):
        q = deque([start])
        visited = {start}
        parent = {start: None}
        nodes = 0
        max_mem = 1
        while q:
            max_mem = max(max_mem, len(q))
            curr = q.popleft()
            nodes += 1
            self.visualize_step(curr, parent, list(q), "BFS")
            if curr == goal:
                return self.reconstruct_path(parent, goal), nodes, max_mem
            for nb, _ in self.get_neighbors(curr):
                if nb not in visited:
                    visited.add(nb)
                    parent[nb] = curr
                    q.append(nb)
        return None, nodes, max_mem

    def dfs_search(self, start, goal):
        stack = [start]
        visited = set()
        parent = {start: None}
        nodes = 0
        max_mem = 1
        while stack:
            max_mem = max(max_mem, len(stack))
            curr = stack.pop()
            if curr in visited: 
                continue
            visited.add(curr)
            nodes += 1
            self.visualize_step(curr, parent, list(stack), "DFS")
            if curr == goal:
                return self.reconstruct_path(parent, goal), nodes, max_mem
            for nb, _ in reversed(self.get_neighbors(curr)):
                if nb not in visited:
                    parent[nb] = curr
                    stack.append(nb)
        return None, nodes, max_mem

    def dls_search_entry(self, start, goal):
        limit = self.dls_limit_var.get()
        return self.dls_search(start, goal, limit)


    def dls_search(self, start, goal, limit):
        stack = [(start, 0)]
        visited_depth = {}
        parent = {start: None}

        nodes = 0
        max_mem = 1
        VIS_STEP = 20  

        while stack:
            max_mem = max(max_mem, len(stack))
            curr, depth = stack.pop()

            if curr in visited_depth and visited_depth[curr] <= depth:
                continue
            visited_depth[curr] = depth

            nodes += 1

            if nodes % VIS_STEP == 0:
                self.visualize_step(curr, parent, [x[0] for x in stack], f"DLS (L={limit})")

            if curr == goal:
                self.visualize_step(curr, parent, [], f"DLS (L={limit})")
                return self.reconstruct_path(parent, goal), nodes, max_mem

            if depth < limit:
                for nb, _ in reversed(self.get_neighbors(curr)):
                    if nb not in parent:
                        parent[nb] = curr
                        stack.append((nb, depth + 1))

        return None, nodes, max_mem


    def ucs_search(self, start, goal):
        pq = [(0, start)]
        parent = {start: None}
        cost_so_far = {start: 0}
        nodes = 0
        max_mem = 1
        while pq:
            max_mem = max(max_mem, len(pq))
            cost, curr = heapq.heappop(pq)
            nodes += 1
            self.visualize_step(curr, parent, [x[1] for x in pq], "UCS", g=cost)
            if curr == goal:
                return self.reconstruct_path(parent, goal), nodes, max_mem
            for nb, w in self.get_neighbors(curr):
                new_cost = cost + w
                if nb not in cost_so_far or new_cost < cost_so_far[nb]:
                    cost_so_far[nb] = new_cost
                    parent[nb] = curr
                    heapq.heappush(pq, (new_cost, nb))
        return None, nodes, max_mem

    def greedy_search(self, start, goal):
        pq = [(self.heuristic(start, goal), start)]
        parent = {start: None}
        visited = set()
        nodes = 0
        max_mem = 1
        while pq:
            max_mem = max(max_mem, len(pq))
            _, curr = heapq.heappop(pq)
            if curr in visited: continue
            visited.add(curr)
            nodes += 1
            h_val = self.heuristic(curr, goal)
            self.visualize_step(curr, parent, [x[1] for x in pq], "Greedy", h=h_val)
            if curr == goal:
                return self.reconstruct_path(parent, goal), nodes, max_mem
            for nb, _ in self.get_neighbors(curr):
                if nb not in visited:
                    parent[nb] = curr
                    heapq.heappush(pq, (self.heuristic(nb, goal), nb))
        return None, nodes, max_mem

    def astar_search(self, start, goal):
        pq = [(0, 0, start)] 
        parent = {start: None}
        g_score = {start: 0}
        nodes = 0
        max_mem = 1
        while pq:
            max_mem = max(max_mem, len(pq))
            f, g, curr = heapq.heappop(pq)
            h_val = self.heuristic(curr, goal)
            nodes += 1
            self.visualize_step(curr, parent, [x[2] for x in pq], "A*", g=g, h=h_val, f=f)
            if curr == goal:
                return self.reconstruct_path(parent, goal), nodes, max_mem
            for nb, w in self.get_neighbors(curr):
                new_g = g + w
                if nb not in g_score or new_g < g_score[nb]:
                    g_score[nb] = new_g
                    new_f = new_g + self.heuristic(nb, goal)
                    parent[nb] = curr
                    heapq.heappush(pq, (new_f, new_g, nb))
        return None, nodes, max_mem

    def ids_search(self, start, goal):
        nodes_total = 0
        max_mem_total = 0
        for depth in range(50):
            parent = {start: None}
            found, nodes, mem, path = self.dls_recursive(start, goal, depth, parent)
            nodes_total += nodes
            max_mem_total = max(max_mem_total, mem)
            if found:
                return path, nodes_total, max_mem_total
        return None, nodes_total, max_mem_total

    def dls_recursive(self, node, goal, limit, parent):
        if node == goal: 
            return True, 1, 1, self.reconstruct_path(parent, goal)
        if limit <= 0: 
            return False, 1, 1, None
        
        nodes = 1
        mem = 1
        for nb, _ in self.get_neighbors(node):
            if nb not in parent: 
                parent[nb] = node
                self.visualize_step(nb, parent, [], "IDS")
                found, n, m, path = self.dls_recursive(nb, goal, limit-1, parent)
                nodes += n
                mem = max(mem, m + 1)
                if found: 
                    return True, nodes, mem, path
        return False, nodes, mem, None

    def bidirectional_search(self, start, goal):
        q_s = deque([start])
        q_g = deque([goal])
        p_s = {start: None}
        p_g = {goal: None}
        vis_s = {start}
        vis_g = {goal}
        nodes = 0
        max_mem = 2
        
        while q_s and q_g:
            max_mem = max(max_mem, len(q_s) + len(q_g))
            
            curr_s = q_s.popleft()
            nodes += 1
            self.visualize_step(curr_s, p_s, list(q_s), "Bi-Dir-Fwd")
            for nb, _ in self.get_neighbors(curr_s):
                if nb not in vis_s:
                    p_s[nb] = curr_s
                    vis_s.add(nb)
                    q_s.append(nb)
                    if nb in vis_g:
                        return self.merge_paths(nb, p_s, p_g), nodes, max_mem
            
            curr_g = q_g.popleft()
            nodes += 1
            self.visualize_step(curr_g, p_g, list(q_g), "Bi-Dir-Bwd")
            for nb, _ in self.get_neighbors(curr_g):
                if nb not in vis_g:
                    p_g[nb] = curr_g
                    vis_g.add(nb)
                    q_g.append(nb)
                    if nb in vis_s:
                        return self.merge_paths(nb, p_s, p_g), nodes, max_mem
        return None, nodes, max_mem

    def merge_paths(self, meet, p_s, p_g):
        path_s = []
        c = meet
        while c:
            path_s.append(c)
            c = p_s.get(c)
        path_s.reverse()
        path_g = []
        c = p_g.get(meet)
        while c:
            path_g.append(c)
            c = p_g.get(c)
        return path_s + path_g

    def ida_star_search(self, start, goal):
        bound = self.heuristic(start, goal)
        path = [start]
        parent = {start: None}
        nodes_total = 0
        self.log(f"Starting IDA* - Initial bound: {bound}")
        
        while True:
            self.log(f">> Iteration with f-limit: {bound}")
            t, nodes, found_path = self.search_ida(path, 0, bound, goal, parent)
            nodes_total += nodes
            if found_path:
                self.log(f"Goal found at f-limit: {bound}")
                return found_path, nodes_total, len(path)
            if t == float('inf'):
                return None, nodes_total, 0
            bound = t

    def search_ida(self, path, g, bound, goal, parent):
        node = path[-1]
        f = g + self.heuristic(node, goal)
        self.visualize_step(node, parent, [], "IDA*", g, 0, f)
        if f > bound: 
            return f, 1, None
        if node == goal: 
            return "FOUND", 1, list(path)
        
        min_val = float('inf')
        nodes = 1
        for nb, w in self.get_neighbors(node):
            if nb not in path:
                path.append(nb)
                parent[nb] = node
                t, n, res = self.search_ida(path, g+w, bound, goal, parent)
                nodes += n
                if res: 
                    return "FOUND", nodes, res
                if t < min_val: 
                    min_val = t
                path.pop()
        return min_val, nodes, None

    def rbfs_search(self, start, goal):
        parent = {start: None}
        self.rbfs_nodes = 0
        res, _ = self.rbfs_rec(start, goal, float('inf'), 0, parent)
        return res, self.rbfs_nodes, 1

    def rbfs_rec(self, node, goal, f_limit, g, parent):
        self.rbfs_nodes += 1
        h = self.heuristic(node, goal)
        f = g + h
        self.visualize_step(node, parent, [], "RBFS", g, h, f)
        
        if node == goal: 
            return [node], f
        
        successors = []
        for nb, w in self.get_neighbors(node):
            parent[nb] = node
            successors.append((nb, g+w))
        
        if not successors: 
            return None, float('inf')
        
        children = []
        for nb, g_child in successors:
            h_child = self.heuristic(nb, goal)
            children.append([nb, g_child, max(g_child + h_child, f)])
        
        while True:
            children.sort(key=lambda x: x[2])
            best = children[0]
            if best[2] > f_limit: 
                self.log(f"RBFS Backtrack: node {node} updated f to {best[2]}")
                return None, best[2]
            
            alternative = children[1][2] if len(children) > 1 else float('inf')
            res, best[2] = self.rbfs_rec(best[0], goal, min(f_limit, alternative), best[1], parent)
            if res: 
                return [node] + res, best[2]

    def run_nqueens(self):
        self.reset_objects()
        n = 8
        board = [-1]*n
        sols = []
        def valid(r, c):
            for i in range(r):
                if board[i] == c or abs(board[i]-c) == abs(i-r): return False
            return True
        def solve(r):
            if r == n:
                sols.append(list(board))
                return
            for c in range(n):
                if valid(r, c):
                    board[r] = c
                    solve(r+1)
        solve(0)
        self.log(f"N-Queens (N={n}) Found {len(sols)} solutions.")
        if sols:
            self.draw_nqueens(sols[0])

    def draw_nqueens(self, sol):
        self.map_canvas.delete("all")
        sz = 40
        ox, oy = 100, 20
        for r in range(8):
            for c in range(8):
                color = "#FFF" if (r+c)%2==0 else "#000"
                self.map_canvas.create_rectangle(ox+c*sz, oy+r*sz, ox+(c+1)*sz, oy+(r+1)*sz, fill=color)
        for r, c in enumerate(sol):
            cx = ox + c*sz + sz/2
            cy = oy + r*sz + sz/2
            self.map_canvas.create_oval(cx-10, cy-10, cx+10, cy+10, fill="red")

    def run_algo(self, algo_func, name):
        if self.mode == "GRID" and not self.grid: 
            self.load_grid()
        if self.mode == "MAP" and not self.grid and not self.puzzle_start: 
            self.load_map()
        
        start = self.grid_start if self.mode == "GRID" else (self.puzzle_start if self.mode == "PUZZLE" else "Arad")
        goal = self.grid_goal if self.mode == "GRID" else (self.puzzle_goal if self.mode == "PUZZLE" else "Bucharest")
        
        self.log(f"--- Running {name} ---")
        t0 = time.time()
        try:
            path, nodes, mem = algo_func(start, goal)
        except Exception as e:
            self.log(f"Error: {e}")
            return
        dt = time.time() - t0
        
        cost = self.get_path_cost(path) if path else 0
        status = "Success" if path else "Fail"
        
        self.log(f"Status: {status}")
        self.log(f"Cost: {cost}")
        self.log(f"Nodes: {nodes}")
        self.log(f"Time: {dt:.4f}s")
        
        self.results_table.append({
            "Algo": name, "Status": status, "Cost": cost, 
            "Nodes": nodes, "Frontier": mem, "Time": f"{dt:.4f}"
        })

        if path:
            self.draw_path(path)

    def draw_path(self, path):
        if self.mode == "GRID":
            for x, y in path:
                tag = f"cell_{x}_{y}"
                self.map_canvas.itemconfig(self.map_node_objects.get(tag), fill="#FF4500")
        elif self.mode == "MAP":
            for i in range(len(path)-1):
                u, v = path[i], path[i+1]
                x1, y1 = self.city_positions[u]
                x2, y2 = self.city_positions[v]
                self.map_canvas.create_line(x1, y1, x2, y2, fill="red", width=4)
                self.map_canvas.itemconfig(self.map_node_objects[u], fill="#FF4500")
            self.map_canvas.itemconfig(self.map_node_objects[path[-1]], fill="#FF4500")
        elif self.mode == "PUZZLE":
            for state in path:
                self.draw_puzzle(state)
                self.root.update()
                time.sleep(0.4)
    
    def show_comparison_table(self):
        self.log("\n" + "="*60)
        self.log(f"{'Algorithm':<15} | {'Cost':<6} | {'Nodes':<8} | {'Mem':<6} | {'Time':<8}")
        self.log("-" * 60)
        for row in self.results_table:
            self.log(f"{row['Algo']:<15} | {row['Cost']:<6} | {row['Nodes']:<8} | {row['Frontier']:<6} | {row['Time']:<8}")
        self.log("="*60 + "\n")

    def log(self, msg):
        self.log_text.insert(tk.END, str(msg) + "\n")
        self.log_text.see(tk.END)

if __name__ == "__main__":
    root = tk.Tk()
    app = SearchGUI(root)
    root.mainloop()
    