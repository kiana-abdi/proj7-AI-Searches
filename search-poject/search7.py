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
        self.root.title("AI Search Visualizer - Complete Edition")
        self.root.configure(bg="#F7EBFC")
        self.delay = 0.03
        self.tree_config = {"X_STEP": 40, "Y_STEP": 70}
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TButton", padding=6, relief="flat", background="#DDB7F6", foreground="black", font=("Segoe UI", 9, "bold"))
        style.map("TButton", background=[("active", "#C59AF2")])
        left_frame = tk.Frame(root, width=260, bg="#F5D7FF")
        left_frame.pack(side="left", fill="y")
        center_frame = tk.Frame(root, bg="#F7EBFC")
        center_frame.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        log_frame = tk.Frame(root, bg="#F7EBFC")
        log_frame.pack(side="right", fill="y")
        tk.Label(center_frame, text="Map / Grid View", bg="#F7EBFC", font=("Segoe UI", 10, "bold"), fg="#7A3EA1").pack(pady=(0, 5))
        self.map_canvas = tk.Canvas(center_frame, bg="#FFF9FF", width=700, height=420, highlightthickness=2, highlightbackground="#CFA7E8")
        self.map_canvas.pack(padx=5, pady=5)
        tk.Label(center_frame, text="Search Tree Visualization", bg="#F7EBFC", font=("Segoe UI", 10, "bold"), fg="#7A3EA1").pack(pady=(5, 5))
        self.tree_canvas = tk.Canvas(center_frame, bg="#FFF9FF", width=700, height=420, scrollregion=(0, 0, 2000, 2000), highlightthickness=2, highlightbackground="#CFA7E8")
        self.tree_canvas.pack(padx=5, pady=5, fill="both", expand=True)
        vbar = tk.Scrollbar(self.tree_canvas, orient=tk.VERTICAL)
        vbar.pack(side=tk.RIGHT, fill=tk.Y)
        vbar.config(command=self.tree_canvas.yview)
        hbar = tk.Scrollbar(self.tree_canvas, orient=tk.HORIZONTAL)
        hbar.pack(side=tk.BOTTOM, fill=tk.X)
        hbar.config(command=self.tree_canvas.xview)
        self.tree_canvas.config(yscrollcommand=vbar.set, xscrollcommand=hbar.set)
        buttons = [
            ("Load Romania Map", self.load_map),
            ("Load Grid Example", self.load_grid),
            ("Run BFS", lambda: self.run_algo(self.bfs_search, "BFS")),
            ("Run DFS", lambda: self.run_algo(self.dfs_search, "DFS")),
            ("Run UCS", lambda: self.run_algo(self.ucs_search, "UCS")),
            ("Run IDS (Tree-style)", lambda: self.run_algo(self.ids_search, "IDS")),
            ("Run Bidirectional BFS", lambda: self.run_algo(self.bidirectional_search, "Bi-Dir")),
            ("Run Greedy", lambda: self.run_algo(self.greedy_search, "Greedy")),
            ("Run A*", lambda: self.run_algo(self.astar_search, "A*")),
            ("Run IDA*", lambda: self.run_algo(self.ida_star_search, "IDA*")),
            ("Run RBFS", lambda: self.run_algo(self.rbfs_search, "RBFS")),
            ("Run Backtracking N-Queens", self.run_nqueens),
        ]
        tk.Label(left_frame, text="Control Panel", bg="#F5D7FF", font=("Segoe UI", 11, "bold"), fg="#5C2E7E").pack(pady=8)
        for text, cmd in buttons:
            ttk.Button(left_frame, text=text, command=cmd).pack(pady=3, padx=10, fill="x")
        tk.Label(left_frame, text="Animation Speed", bg="#F5D7FF", font=("Segoe UI", 9)).pack(pady=(12,0))
        self.speed_scale = tk.Scale(left_frame, from_=0.0, to=0.5, resolution=0.01, orient="horizontal", bg="#F5D7FF", command=self.update_speed, length=200)
        self.speed_scale.set(self.delay)
        self.speed_scale.pack(padx=10)
        tk.Label(log_frame, text="Execution Metrics & Logs", bg="#F7EBFC", fg="#7A3EA1", font=("Segoe UI", 11, "bold")).pack(pady=5)
        self.log_text = tk.Text(log_frame, height=40, width=46, bg="#FFF3FF", fg="#4B2E59", font=("Consolas", 9), highlightbackground="#D4B3E9", highlightthickness=1, state='normal')
        self.log_text.pack(fill="both", expand=True, padx=5, pady=5)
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
        self.h = {
            "Arad": 366, "Bucharest": 0, "Craiova": 160, "Dobreta": 242, "Eforie": 161,
            "Fagaras": 176, "Giurgiu": 77, "Hirsova": 151, "Iasi": 226, "Lugoj": 244,
            "Mehadia": 241, "Neamt": 234, "Oradea": 380, "Pitesti": 100, "Rimnicu Vilcea": 193,
            "Sibiu": 253, "Timisoara": 329, "Urziceni": 80, "Vaslui": 199, "Zerind": 374
        }
        self.map_node_objects = {}
        self.map_metric_label_objects = {}
        self.tree_node_objects = {}
        self.tree_metric_label_objects = {}
        self.grid = None
        self.grid_origin = (50,50)
        self.cell_size = 40

    def update_speed(self, val):
        self.delay = float(val)

    def highlight_node(self, node, color="#FFD700", canvas_type="map"):
        canvas = self.map_canvas if canvas_type == "map" else self.tree_canvas
        node_objects = self.map_node_objects if canvas_type == "map" else self.tree_node_objects
        if node in node_objects and self.delay > 0:
            canvas.itemconfig(node_objects[node], fill=color)
            self.root.update()
            time.sleep(self.delay)

    def reset_node_colors(self):
        for city, item_id in list(self.map_node_objects.items()):
            self.map_canvas.itemconfig(item_id, fill="#FAD7FF", outline="#9B59B6")
        for city, item_id in list(self.tree_node_objects.items()):
            self.tree_canvas.itemconfig(item_id, fill="#FAD7FF", outline="#9B59B6")

    def update_node_metrics(self, node, g, h, f, algo_name):
        if node in self.map_metric_label_objects:
            self._set_metric_text(self.map_canvas, self.map_metric_label_objects[node], g, h, f, algo_name)
        if node in self.tree_metric_label_objects:
            self._set_metric_text(self.tree_canvas, self.tree_metric_label_objects[node], g, h, f, algo_name)
        self.root.update()

    def _set_metric_text(self, canvas, item_id, g, h, f, algo_name):
        try:
            g, h, f = int(g), int(h), int(f)
        except:
            g, h, f = 0, 0, 0
        if algo_name == "UCS":
            text = f"g:{g}"
        elif algo_name == "Greedy":
            text = f"h:{h}"
        elif algo_name in ["A*", "IDA*", "RBFS"]:
            text = f"g:{g}\nh:{h}\nf:{f}"
        else:
            text = ""
        canvas.itemconfig(item_id, text=text)

    def draw_search_tree(self, parent_map, current_node, frontier, algo_name):
        self.tree_canvas.delete("all")
        self.tree_node_objects = {}
        self.tree_metric_label_objects = {}
        if not parent_map:
            return
        root_nodes = [n for n,p in parent_map.items() if p is None]
        root_node = root_nodes[0] if root_nodes else next(iter(parent_map.keys()))
        tree_structure = {root_node: (0, 0)}
        level_counts = {0: 1}
        nodes_to_process = deque([root_node])
        while nodes_to_process:
            p = nodes_to_process.popleft()
            p_depth = tree_structure[p][0]
            children = [child for child, parent in parent_map.items() if parent == p and child not in tree_structure]
            children.sort()
            for child in children:
                new_depth = p_depth + 1
                level_counts[new_depth] = level_counts.get(new_depth, 0) + 1
                tree_structure[child] = (new_depth, level_counts[new_depth] - 1)
                nodes_to_process.append(child)
        max_order = {d: c - 1 for d, c in level_counts.items()}
        ROOT_X = 350
        for node, (depth, order) in tree_structure.items():
            X_STEP_LEVEL = self.tree_config["X_STEP"] + (8 * depth)
            level_width = max_order[depth] * X_STEP_LEVEL if max_order.get(depth,0)>0 else 0
            x = ROOT_X + (order * X_STEP_LEVEL) - (level_width / 2)
            y = 30 + (depth * self.tree_config["Y_STEP"])
            r = 16
            oval_id = self.tree_canvas.create_oval(x-r, y-r, x+r, y+r, fill="#FAD7FF", outline="#9B59B6", width=2, tags=node)
            self.tree_node_objects[node] = oval_id
            self.tree_canvas.create_text(x, y, text=str(node), font=("Segoe UI", 8, "bold"), fill="#5C2E7E")
            metric_label_id = self.tree_canvas.create_text(x, y + r + 24, text="", font=("Consolas", 7, "bold"), fill="#34495E")
            self.tree_metric_label_objects[node] = metric_label_id
            p = parent_map.get(node)
            if p and p in tree_structure:
                p_depth, p_order = tree_structure[p]
                P_X_STEP_LEVEL = self.tree_config["X_STEP"] + (8 * p_depth)
                P_level_width = max_order[p_depth] * P_X_STEP_LEVEL if max_order.get(p_depth,0)>0 else 0
                px = ROOT_X + (p_order * P_X_STEP_LEVEL) - (P_level_width / 2)
                py = 30 + (p_depth * self.tree_config["Y_STEP"])
                self.tree_canvas.create_line(x, y-r, px, py+r, fill="#A97FFB", width=2)
                if node == current_node:
                    color = "#FF007F"
                elif node in frontier:
                    color = "#B0E0E6"
                else:
                    color = "#FAD7FF"
                self.tree_canvas.itemconfig(oval_id, fill=color)
        self.tree_canvas.configure(scrollregion=self.tree_canvas.bbox("all"))

    def visualize_step(self, current_node, parent_map, frontier, algo_name, g=0, h=0, f=0):
        if isinstance(current_node, tuple):
            tag = f"cell_{current_node[0]}_{current_node[1]}"
            if tag in self.map_node_objects:
                self.map_canvas.itemconfig(self.map_node_objects[tag], fill="#F0E68C")
        else:
            self.highlight_node(current_node, "#F0E68C", "map")
        self.update_node_metrics(current_node, g, h, f, algo_name)
        self.draw_search_tree(parent_map, current_node, frontier, algo_name)
        if isinstance(current_node, str) and current_node in self.tree_node_objects:
            self.tree_canvas.itemconfig(self.tree_node_objects[current_node], fill="#F0E68C")
            self.update_node_metrics(current_node, g, h, f, algo_name)
        for node in frontier:
            if isinstance(node, str) and node in self.tree_node_objects:
                self.tree_canvas.itemconfig(self.tree_node_objects[node], fill="#B0E0E6")
        self.root.update()
        if self.delay > 0:
            time.sleep(self.delay)

    def bfs_search(self, start, goal):
        queue = deque([start])
        visited = set([start])
        parent = {start: None}
        nodes_expanded = 0
        max_frontier = 1
        while queue:
            max_frontier = max(max_frontier, len(queue))
            current = queue.popleft()
            nodes_expanded += 1
            self.visualize_step(current, parent, list(queue), "BFS")
            if current == goal:
                return self.reconstruct_path(parent, goal), nodes_expanded, max_frontier, self.calculate_cost_from_path(self.reconstruct_path(parent, goal))
            neighbors = self.get_neighbors(current)
            for nb, _ in neighbors:
                if nb not in visited:
                    visited.add(nb)
                    parent[nb] = current
                    queue.append(nb)
        return None, nodes_expanded, max_frontier, 0

    def dfs_search(self, start, goal):
        stack = [start]
        visited = set()
        parent = {start: None}
        nodes_expanded = 0
        max_frontier = 1
        while stack:
            max_frontier = max(max_frontier, len(stack))
            current = stack.pop()
            if current in visited:
                continue
            visited.add(current)
            nodes_expanded += 1
            self.visualize_step(current, parent, list(stack), "DFS")
            if current == goal:
                return self.reconstruct_path(parent, goal), nodes_expanded, max_frontier, self.calculate_cost_from_path(self.reconstruct_path(parent, goal))
            neighbors = list(reversed(self.get_neighbors(current)))
            for nb, _ in neighbors:
                if nb not in visited:
                    parent[nb] = current
                    stack.append(nb)
        return None, nodes_expanded, max_frontier, 0

    def ucs_search(self, start, goal):
        pq = [(0, start)]
        parent = {start: None}
        cost_so_far = {start: 0}
        nodes_expanded = 0
        max_frontier = 1
        while pq:
            max_frontier = max(max_frontier, len(pq))
            current_cost, current = heapq.heappop(pq)
            nodes_expanded += 1
            self.visualize_step(current, parent, [item[1] for item in pq], "UCS", current_cost, 0, current_cost)
            if current == goal:
                return self.reconstruct_path(parent, goal), nodes_expanded, max_frontier, current_cost
            for nb, w in self.get_neighbors(current):
                new_cost = current_cost + w
                if nb not in cost_so_far or new_cost < cost_so_far[nb]:
                    cost_so_far[nb] = new_cost
                    parent[nb] = current
                    heapq.heappush(pq, (new_cost, nb))
        return None, nodes_expanded, max_frontier, 0

    def greedy_search(self, start, goal):
        pq = [(self.heuristic(start, goal), start)]
        parent = {start: None}
        visited = set()
        nodes_expanded = 0
        max_frontier = 1
        while pq:
            max_frontier = max(max_frontier, len(pq))
            _, current = heapq.heappop(pq)
            if current in visited:
                continue
            visited.add(current)
            nodes_expanded += 1
            self.visualize_step(current, parent, [item[1] for item in pq], "Greedy", 0, self.heuristic(current, goal), self.heuristic(current, goal))
            if current == goal:
                return self.reconstruct_path(parent, goal), nodes_expanded, max_frontier, self.calculate_cost_from_path(self.reconstruct_path(parent, goal))
            for nb, _ in self.get_neighbors(current):
                if nb not in visited:
                    parent[nb] = current
                    heapq.heappush(pq, (self.heuristic(nb, goal), nb))
        return None, nodes_expanded, max_frontier, 0

    def astar_search(self, start, goal):
        pq = [(self.heuristic(start, goal), 0, start)]
        parent = {start: None}
        g_cost = {start: 0}
        nodes_expanded = 0
        max_frontier = 1
        while pq:
            max_frontier = max(max_frontier, len(pq))
            f, g, current = heapq.heappop(pq)
            nodes_expanded += 1
            self.visualize_step(current, parent, [item[2] for item in pq], "A*", g, self.heuristic(current, goal), f)
            if current == goal:
                return self.reconstruct_path(parent, goal), nodes_expanded, max_frontier, g
            for nb, w in self.get_neighbors(current):
                new_g = g + w
                new_f = new_g + self.heuristic(nb, goal)
                if nb not in g_cost or new_g < g_cost[nb]:
                    g_cost[nb] = new_g
                    parent[nb] = current
                    heapq.heappush(pq, (new_f, new_g, nb))
        return None, nodes_expanded, max_frontier, 0

    def ids_search(self, start, goal):
        max_depth_limit = 50
        total_nodes = 0
        max_mem = 0
        for depth in range(max_depth_limit + 1):
            self.log(f">> IDS: depth={depth}")
            parent = {start: None}
            nodes, mem, found = self.dls_tree(start, goal, depth, parent)
            total_nodes += nodes
            max_mem = max(max_mem, mem)
            self.log(f">> IDS depth={depth} nodes={nodes} frontier={mem}")
            if found:
                path = self.reconstruct_path(parent, goal)
                return path, total_nodes, max_mem, self.calculate_cost_from_path(path)
        return None, total_nodes, max_mem, 0

    def dls_tree(self, start, goal, limit, parent):
        nodes_count = 0
        max_frontier = 0
        found = False
        frontier = [(start, 0)]
        def dfs(node, depth):
            nonlocal nodes_count, max_frontier, found
            nodes_count += 1
            max_frontier = max(max_frontier, len(frontier))
            self.visualize_step(node, parent, [n for n,d in frontier], "IDS")
            if node == goal:
                found = True
                return True
            if depth >= limit:
                return False
            nbrs = self.get_neighbors(node)
            for nb, _ in nbrs:
                if nb not in parent:
                    parent[nb] = node
                    frontier.append((nb, depth+1))
                    res = dfs(nb, depth+1)
                    frontier.pop()
                    if res:
                        return True
            return False
        dfs(start, 0)
        return nodes_count, max_frontier, found

    def bidirectional_search(self, start, goal):
        if start == goal:
            return [start], 0, 1, 0
        q_start = deque([start])
        q_goal = deque([goal])
        parent_start = {start: None}
        parent_goal = {goal: None}
        visited_start = {start}
        visited_goal = {goal}
        nodes_expanded = 0
        max_frontier = 1
        while q_start and q_goal:
            max_frontier = max(max_frontier, len(q_start) + len(q_goal))
            curr_s = q_start.popleft()
            nodes_expanded += 1
            self.visualize_step(curr_s, parent_start, list(q_start)+list(q_goal), "Bi-Dir")
            for nb,_ in self.get_neighbors(curr_s):
                if nb not in visited_start:
                    parent_start[nb] = curr_s
                    visited_start.add(nb)
                    q_start.append(nb)
                    if nb in visited_goal:
                        meet = nb
                        path = self.merge_bidirectional(meet, parent_start, parent_goal)
                        return path, nodes_expanded, max_frontier, self.calculate_cost_from_path(path)
            curr_g = q_goal.popleft()
            nodes_expanded += 1
            self.visualize_step(curr_g, parent_goal, list(q_start)+list(q_goal), "Bi-Dir")
            for nb,_ in self.get_neighbors(curr_g):
                if nb not in visited_goal:
                    parent_goal[nb] = curr_g
                    visited_goal.add(nb)
                    q_goal.append(nb)
                    if nb in visited_start:
                        meet = nb
                        path = self.merge_bidirectional(meet, parent_start, parent_goal)
                        return path, nodes_expanded, max_frontier, self.calculate_cost_from_path(path)
        return None, nodes_expanded, max_frontier, 0

    def merge_bidirectional(self, meet, parent_start, parent_goal):
        path_s = []
        curr = meet
        while curr is not None:
            path_s.append(curr)
            curr = parent_start.get(curr)
        path_s.reverse()
        path_g = []
        curr = parent_goal.get(meet)
        while curr is not None:
            path_g.append(curr)
            curr = parent_goal.get(curr)
        return path_s + path_g

    def ida_star_search(self, start, goal):
        bound = self.heuristic(start, goal)
        path = [start]
        nodes_expanded = 0
        parent_map = {start: None}
        while True:
            t, nodes, found = self.search_ida(path, 0, bound, goal, parent_map)
            nodes_expanded += nodes
            if isinstance(found, list):
                cost = self.calculate_cost_from_path(found)
                return found, nodes_expanded, len(found), cost
            if t == float("inf"):
                return None, nodes_expanded, 0, 0
            bound = t
            self.reset_node_colors()
            self.clear_all_metrics()

    def search_ida(self, path, g, bound, goal, parent_map):
        node = path[-1]
        h = self.heuristic(node, goal)
        f = g + h
        self.visualize_step(node, parent_map, [], "IDA*", g, h, f)
        if f > bound:
            return f,1,None
        if node == goal:
            return "FOUND",1,list(path)
        min_val = float("inf")
        total_nodes = 1
        for nb, w in self.get_neighbors(node):
            if nb not in path:
                parent_map[nb] = node
                path.append(nb)
                t,nodes,found = self.search_ida(path, g+w, bound, goal, parent_map)
                total_nodes += nodes
                if isinstance(found, list):
                    return "FOUND", total_nodes, found
                if t < min_val:
                    min_val = t
                path.pop()
                if nb in parent_map:
                    del parent_map[nb]
        return min_val, total_nodes, None

    def rbfs_search(self, start, goal):
        nodes_expanded = 0
        final_cost = 0
        parent_map = {start: None}
        log_entries = []
        def rbfs(node, f_limit, g):
            nonlocal nodes_expanded, final_cost
            nodes_expanded += 1
            h = self.heuristic(node, goal)
            f = g + h
            self.visualize_step(node, parent_map, [], "RBFS", g, h, f)
            log_entries.append(f"RBFS Node={node} g={g} h={h} f={f} f_limit={f_limit}")
            if node == goal:
                final_cost = g
                log_entries.append(f"RBFS FOUND {node} cost {g}")
                return [node], 0
            successors = []
            for nb, w in self.get_neighbors(node):
                successors.append([nb, g+w, g+w+self.heuristic(nb, goal)])
            if not successors:
                return None, float("inf")
            while True:
                successors.sort(key=lambda x: x[2])
                best = successors[0]
                if best[2] > f_limit:
                    return None, best[2]
                alternative = successors[1][2] if len(successors)>1 else float("inf")
                parent_map[best[0]] = node
                result, best_f = rbfs(best[0], min(f_limit, alternative), best[1])
                successors[0][2] = best_f
                if result is not None:
                    return [node]+result, best_f
        result,_ = rbfs(start, float("inf"), 0)
        for entry in log_entries:
            self.log(entry)
        return result, nodes_expanded, "Linear", final_cost

    def get_neighbors(self, node):
        if isinstance(node, tuple):
            x,y = node
            res = []
            dirs = [(-1,0),(1,0),(0,-1),(0,1)]
            for dx,dy in dirs:
                nx,ny = x+dx,y+dy
                if 0<=nx< self.grid_cols and 0<=ny< self.grid_rows and not self.grid[ny][nx]:
                    res.append(((nx,ny),1))
            return res
        else:
            return list(self.romania_edges.get(node,[]))

    def heuristic(self, a, b):
        if isinstance(a, tuple) and isinstance(b, tuple):
            return abs(a[0]-b[0])+abs(a[1]-b[1])
        if isinstance(a, str) and isinstance(b, str):
            return self.h.get(a,0)
        return 0

    def calculate_cost_from_path(self, path):
        cost = 0
        if not path:
            return 0
        for i in range(len(path)-1):
            u,v = path[i], path[i+1]
            if isinstance(u, tuple):
                cost += 1
            else:
                for nb,w in self.romania_edges[u]:
                    if nb==v:
                        cost+=w
                        break
        return cost

    def reconstruct_path(self, parent, goal):
        path=[]
        node=goal
        while node is not None:
            path.append(node)
            node = parent.get(node)
        return list(reversed(path))

    def run_algo(self, algo_func, name):
        self.reset()
        self.draw_map_or_grid()
        self.log(f"--- Running {name} ---")
        self.root.update()
        start_time = time.time()
        try:
            if self.grid:
                start = self.grid_start
                goal = self.grid_goal
            else:
                start = "Arad"
                goal = "Bucharest"
            path, nodes, mem, cost = algo_func(start, goal)
        except Exception as e:
            self.log(f"Error: {e}")
            return
        end_time = time.time()
        duration = end_time - start_time
        if path:
            self.draw_path(path)
            self.draw_tree_path(path)
            self.log("Status: SUCCESS")
            self.log("Path: " + " -> ".join([str(p) for p in path]))
            self.log(f"Total Cost: {cost}")
        else:
            self.log("Status: FAILED (No Path Found)")
        self.log(f"Nodes Expanded: {nodes}")
        self.log(f"Space (Frontier): {mem}")
        self.log(f"Time Taken: {duration:.4f} sec")
        self.log("-"*36)

    def draw_path(self, path):
        if self.grid:
            for i in range(len(path)-1):
                x1,y1 = path[i]
                x2,y2 = path[i+1]
                cx1 = self.grid_origin[0] + x1*self.cell_size + self.cell_size/2
                cy1 = self.grid_origin[1] + y1*self.cell_size + self.cell_size/2
                cx2 = self.grid_origin[0] + x2*self.cell_size + self.cell_size/2
                cy2 = self.grid_origin[1] + y2*self.cell_size + self.cell_size/2
                self.map_canvas.create_line(cx1,cy1,cx2,cy2,fill="#FF007F",width=4,tags="path")
                self.root.update()
                time.sleep(0.05)
            for x,y in path:
                tag = f"cell_{x}_{y}"
                if tag in self.map_node_objects:
                    self.map_canvas.itemconfig(self.map_node_objects[tag], fill="#FF007F")
        else:
            for i in range(len(path)-1):
                x1,y1 = self.city_positions[path[i]]
                x2,y2 = self.city_positions[path[i+1]]
                self.map_canvas.create_line(x1,y1,x2,y2,fill="#FF007F",width=5,tags="path")
                self.root.update()
                time.sleep(0.05)

    def draw_tree_path(self, path):
        for u in path:
            if isinstance(u, str) and u in self.tree_node_objects:
                self.tree_canvas.itemconfig(self.tree_node_objects[u], fill="#FF007F")

    def clear_all_metrics(self):
        for node in list(self.map_metric_label_objects.keys()):
            self.map_canvas.itemconfig(self.map_metric_label_objects[node], text="")

    def reset(self):
        self.map_canvas.delete("all")
        self.tree_canvas.delete("all")
        self.log_text.delete(1.0, tk.END)
        self.map_node_objects = {}
        self.map_metric_label_objects = {}
        self.tree_node_objects = {}
        self.tree_metric_label_objects = {}

    def load_map(self):
        self.reset()
        self.grid = None
        self.draw_romania_map()
        self.log("Romania Map Loaded.")
        self.log("Ready to search.")

    def load_grid(self):
        self.reset()
        self.grid_cols = 10
        self.grid_rows = 8
        self.grid = [
            [0,0,0,0,0,0,1,0,0,0],
            [1,1,0,1,0,0,1,0,1,0],
            [0,0,0,1,0,0,0,0,1,0],
            [0,1,1,1,0,1,1,0,0,0],
            [0,0,0,0,0,0,1,0,1,1],
            [0,1,0,1,1,0,0,0,0,0],
            [0,0,0,0,1,0,1,1,1,0],
            [0,0,1,0,0,0,0,0,0,0],
        ]
        self.grid_start = (0,0)
        self.grid_goal = (9,7)
        self.draw_grid()
        self.log("Grid Loaded. Start and goal set.")

    def draw_map_or_grid(self):
        if self.grid:
            self.draw_grid()
        else:
            self.draw_romania_map()

    def draw_romania_map(self):
        self.map_canvas.delete("all")
        self.map_node_objects = {}
        self.map_metric_label_objects = {}
        all_edges = set()
        for city, neighbors in self.romania_edges.items():
            x1,y1 = self.city_positions[city]
            for nb, dist in neighbors:
                edge = tuple(sorted((city,nb)))
                if edge in all_edges:
                    continue
                all_edges.add(edge)
                x2,y2 = self.city_positions[nb]
                self.map_canvas.create_line(x1,y1,x2,y2,fill="#A97FFB",width=2)
                mx,my = (x1+x2)/2,(y1+y2)/2
                self.map_canvas.create_text(mx,my-8,text=str(dist),font=("Consolas",7,"bold"),fill="#3498DB",tags="edge_cost")
        for city,(x,y) in self.city_positions.items():
            r=16
            oval_id = self.map_canvas.create_oval(x-r,y-r,x+r,y+r,fill="#FAD7FF",outline="#9B59B6",width=2)
            self.map_node_objects[city]=oval_id
            self.map_canvas.create_text(x,y,text=city,font=("Segoe UI",9,"bold"),fill="#5C2E7E")
            metric_label_id = self.map_canvas.create_text(x,y+r+24,text="",font=("Consolas",8,"bold"),fill="#34495E")
            self.map_metric_label_objects[city]=metric_label_id

    def draw_grid(self):
        self.map_canvas.delete("all")
        self.map_node_objects = {}
        self.map_metric_label_objects = {}
        ox,oy = self.grid_origin
        for y in range(self.grid_rows):
            for x in range(self.grid_cols):
                x1 = ox + x*self.cell_size
                y1 = oy + y*self.cell_size
                x2 = x1 + self.cell_size
                y2 = y1 + self.cell_size
                tag = f"cell_{x}_{y}"
                fill = "#FFFFFF" if self.grid[y][x]==0 else "#333333"
                rect = self.map_canvas.create_rectangle(x1,y1,x2,y2,fill=fill,outline="#CFCFCF",tags=tag)
                self.map_node_objects[tag]=rect
                if (x,y)==self.grid_start:
                    self.map_canvas.create_text(x1+10,y1+10,text="S",anchor="nw",font=("Segoe UI",9,"bold"))
                if (x,y)==self.grid_goal:
                    self.map_canvas.create_text(x2-10,y2-10,text="G",anchor="se",font=("Segoe UI",9,"bold"))
        self.map_canvas.configure(scrollregion=self.map_canvas.bbox("all"))

    def run_nqueens(self):
        self.reset()
        n = 8
        solutions = []
        board = [-1]*n
        nodes = 0
        max_stack = 0
        def valid(pos,row):
            for c in range(row):
                if board[c]==pos or abs(board[c]-pos)==row-c:
                    return False
            return True
        def backtrack(row):
            nonlocal nodes, max_stack
            nodes+=1
            max_stack = max(max_stack, row)
            if row==n:
                solutions.append(board.copy())
                return
            for col in range(n):
                if valid(col,row):
                    board[row]=col
                    backtrack(row+1)
                    board[row]=-1
        backtrack(0)
        self.log(f"N-Queens n={n} solutions={len(solutions)} nodes={nodes} maxdepth={max_stack}")
        if solutions:
            sol = solutions[0]
            self.draw_nqueens(sol)
        self.log("-"*30)

    def draw_nqueens(self, sol):
        self.map_canvas.delete("all")
        n = len(sol)
        size = min(500, n*50)
        ox = 50
        oy = 50
        cell = size / n
        for r in range(n):
            for c in range(n):
                x1 = ox + c*cell
                y1 = oy + r*cell
                x2 = x1+cell
                y2 = y1+cell
                fill="#FFFFFF" if (r+c)%2==0 else "#EDE7F6"
                self.map_canvas.create_rectangle(x1,y1,x2,y2,fill=fill,outline="#A59FD8")
        for r,c in enumerate(sol):
            cx = ox + c*cell + cell/2
            cy = oy + r*cell + cell/2
            self.map_canvas.create_oval(cx-12,cy-12,cx+12,cy+12,fill="#FF007F")
        self.map_canvas.configure(scrollregion=self.map_canvas.bbox("all"))
        self.map_canvas.update()

    def log(self,message):
        self.log_text.insert(tk.END,str(message)+"\n")
        self.log_text.see(tk.END)

if __name__=="__main__":
    root=tk.Tk()
    gui=SearchGUI(root)
    root.mainloop()
