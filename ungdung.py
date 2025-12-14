import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
import networkx as nx
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
import random
import numpy as np

# Cấu hình giao diện Matplotlib
plt.style.use('ggplot')

# --- CLASS TÙY CHỈNH THANH CÔNG CỤ (MỚI) ---
class CustomToolbar(NavigationToolbar2Tk):
    # Chỉ giữ lại các nút cần thiết, loại bỏ nút 'Subplots' (nơi chứa wspace/hspace vô dụng)
    toolitems = [t for t in NavigationToolbar2Tk.toolitems if t[0] != 'Subplots']

class UngDungDoThi:
    def __init__(self, root):
        self.root = root
        self.root.title("MÔ PHỎNG THUẬT TOÁN ĐỒ THỊ (FINAL)")
        self.root.geometry("1400x850")
        
        # --- TRẠNG THÁI DỮ LIỆU ---
        self.is_directed = False 
        self.G = nx.Graph()
        self.pos = None 
        
        # Biến trạng thái chuột
        self.mouse_mode = tk.StringVar(value="view") 
        self.selected_node = None 

        # --- CHIA KHUNG GIAO DIỆN ---
        self.left_frame = tk.Frame(root, width=380, bg="#f0f0f0")
        self.left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)
        
        self.right_frame = tk.Frame(root, bg="white")
        self.right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # --- SETUP CÁC THÀNH PHẦN ---
        self.setup_header()          # 1. Cấu hình
        self.setup_mouse_control()   # 2. Chuột
        self.setup_input_manual()    # 3. Dữ liệu & Mẫu thử
        self.setup_algorithms()      # 4. Thuật toán
        self.setup_convert_data()    # 5. Biểu diễn dữ liệu
        self.setup_log_area()        # Nhật ký
        self.setup_footer()          # Nút đóng
        
        self.setup_canvas()          # Màn hình vẽ + Zoom/Pan (Đã sửa)
        
        # Khởi tạo mặc định một đồ thị ngẫu nhiên
        self.tao_ngau_nhien()

    # ================= 1. GIAO DIỆN ĐIỀU KHIỂN =================

    def setup_header(self):
        frame = tk.LabelFrame(self.left_frame, text="1. Cấu hình Đồ thị", font=("Arial", 10, "bold"), bg="#e3f2fd")
        frame.pack(fill=tk.X, pady=5, padx=5)
        
        self.var_graph_type = tk.IntVar(value=1) 
        tk.Radiobutton(frame, text="Vô hướng (MST, Euler...)", variable=self.var_graph_type, value=1, command=self.doi_loai_do_thi, bg="#e3f2fd").pack(anchor="w")
        tk.Radiobutton(frame, text="Có hướng (Max Flow...)", variable=self.var_graph_type, value=2, command=self.doi_loai_do_thi, bg="#e3f2fd").pack(anchor="w")

    def setup_mouse_control(self):
        frame = tk.LabelFrame(self.left_frame, text="2. Tương tác Chuột", font=("Arial", 10, "bold"), bg="#fff9c4", fg="red")
        frame.pack(fill=tk.X, pady=5, padx=5)

        tk.Radiobutton(frame, text="👁️ Xem / Di chuyển nút", variable=self.mouse_mode, value="view", bg="#fff9c4").pack(anchor="w")
        tk.Radiobutton(frame, text="❌ Xóa Đỉnh (Click là xóa)", variable=self.mouse_mode, value="delete_node", bg="#fff9c4").pack(anchor="w")
        tk.Radiobutton(frame, text="🔗 Nối Cạnh (Click A -> Click B)", variable=self.mouse_mode, value="add_edge", bg="#fff9c4").pack(anchor="w")
        
        tk.Label(frame, text="⚠️ CHÚ Ý: Phải tắt nút 'Pan/Zoom' trên thanh công cụ trước khi thao tác!", font=("Arial", 9, "bold"), fg="red", bg="#fff9c4", wraplength=350).pack(anchor="w", pady=5)

    def setup_input_manual(self):
        frame = tk.LabelFrame(self.left_frame, text="3. Dữ liệu & Công cụ", font=("Arial", 10, "bold"), bg="#f5f5f5")
        frame.pack(fill=tk.X, pady=5, padx=5)

        # Nhập đỉnh thủ công
        f_node = tk.Frame(frame, bg="#f5f5f5")
        f_node.pack(fill=tk.X, pady=2)
        tk.Label(f_node, text="Thêm Đỉnh:", bg="#f5f5f5", width=10, anchor="w").pack(side=tk.LEFT)
        self.ent_node_id = tk.Entry(f_node, width=8)
        self.ent_node_id.pack(side=tk.LEFT, padx=5)
        tk.Button(f_node, text="Thêm", bg="#81C784", command=self.them_dinh_thu_cong).pack(side=tk.LEFT, padx=5)

        # Nhập trọng số
        f_weight = tk.Frame(frame, bg="#f5f5f5")
        f_weight.pack(fill=tk.X, pady=2)
        tk.Label(f_weight, text="Trọng số (w):", bg="#f5f5f5", width=10, anchor="w").pack(side=tk.LEFT)
        self.ent_weight = tk.Entry(f_weight, width=8)
        self.ent_weight.insert(0, "1")
        self.ent_weight.pack(side=tk.LEFT, padx=5)

        ttk.Separator(frame, orient='horizontal').pack(fill='x', pady=5)

        # Các nút tạo mẫu
        btn_frame = tk.Frame(frame, bg="#f5f5f5")
        btn_frame.pack(fill=tk.X, pady=2)
        tk.Button(btn_frame, text="🎲 Ngẫu nhiên", bg="#2196F3", fg="white", width=15, command=self.tao_ngau_nhien).grid(row=0, column=0, padx=2)
        tk.Button(btn_frame, text="🗑️ Reset", bg="#FF9800", fg="white", width=15, command=self.reset_graph).grid(row=0, column=1, padx=2)
        
        tk.Button(frame, text="✨ Tạo mẫu Euler (Test câu 7.4/7.5)", bg="#9C27B0", fg="white", command=self.tao_mau_euler).pack(fill=tk.X, pady=2)
        tk.Button(frame, text="✨ Tạo mẫu 2 Phía (Test câu 5)", bg="#673AB7", fg="white", command=self.tao_mau_2_phia).pack(fill=tk.X, pady=2)

    def setup_algorithms(self):
        frame = tk.LabelFrame(self.left_frame, text="4. Thuật toán", font=("Arial", 10, "bold"), bg="#e0f2f1")
        frame.pack(fill=tk.X, pady=5, padx=5)

        # Ô nhập Start/End
        f_uv = tk.Frame(frame, bg="#e0f2f1")
        f_uv.pack(fill=tk.X)
        tk.Label(f_uv, text="Start:", bg="#e0f2f1").pack(side=tk.LEFT)
        self.ent_start = tk.Entry(f_uv, width=5)
        self.ent_start.pack(side=tk.LEFT, padx=2)
        tk.Label(f_uv, text="End:", bg="#e0f2f1").pack(side=tk.LEFT)
        self.ent_end = tk.Entry(f_uv, width=5)
        self.ent_end.pack(side=tk.LEFT, padx=2)

        # Các nút thuật toán
        tk.Button(frame, text="Dijkstra (Ngắn nhất)", command=self.run_dijkstra).pack(fill=tk.X, pady=1)
        
        f_bfs = tk.Frame(frame, bg="#e0f2f1")
        f_bfs.pack(fill=tk.X)
        tk.Button(f_bfs, text="BFS", width=18, command=lambda: self.run_traversal('BFS')).pack(side=tk.LEFT)
        tk.Button(f_bfs, text="DFS", width=18, command=lambda: self.run_traversal('DFS')).pack(side=tk.RIGHT)

        tk.Button(frame, text="Kiểm tra 2 phía", command=self.check_bipartite).pack(fill=tk.X, pady=1)
        
        # Nâng cao
        tk.Label(frame, text="--- Nâng cao ---", bg="#e0f2f1", fg="gray").pack()
        tk.Button(frame, text="MST (Prim/Kruskal)", command=self.run_mst).pack(fill=tk.X, pady=1)
        tk.Button(frame, text="Ford-Fulkerson (Max Flow)", command=self.run_max_flow).pack(fill=tk.X, pady=1)
        
        # Tách riêng Fleury và Hierholzer
        f_euler = tk.Frame(frame, bg="#e0f2f1")
        f_euler.pack(fill=tk.X)
        tk.Button(f_euler, text="Fleury (Vét cạn)", width=18, command=self.run_fleury).pack(side=tk.LEFT)
        tk.Button(f_euler, text="Hierholzer (Tối ưu)", width=18, command=self.run_hierholzer).pack(side=tk.RIGHT)

    def setup_convert_data(self):
        # Yêu cầu số 6
        tk.Button(self.left_frame, text="📋 Xem Ma trận / DS Kề / DS Cạnh", command=self.show_representations).pack(fill=tk.X, padx=5, pady=5)

    def setup_log_area(self):
        tk.Label(self.left_frame, text="Nhật ký hoạt động:", anchor="w").pack(fill=tk.X, padx=5)
        self.txt_log = scrolledtext.ScrolledText(self.left_frame, height=8, font=("Consolas", 9))
        self.txt_log.pack(fill=tk.BOTH, expand=True, padx=5)

    def setup_footer(self):
        tk.Button(self.left_frame, text="❌ ĐÓNG CHƯƠNG TRÌNH", bg="#b71c1c", fg="white", font=("Arial", 11, "bold"), command=self.root.destroy).pack(side=tk.BOTTOM, fill=tk.X, padx=5, pady=10)

    def setup_canvas(self):
        self.fig = plt.Figure(figsize=(6, 6), dpi=100)
        self.ax = self.fig.add_subplot(111)
        self.ax.axis('off')
        
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.right_frame)
        self.canvas.draw()
        
        # SỬ DỤNG CUSTOM TOOLBAR ĐỂ ẨN NÚT SUBPLOTS
        self.toolbar = CustomToolbar(self.canvas, self.right_frame)
        self.toolbar.update()
        
        self.canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        self.canvas.mpl_connect('button_press_event', self.on_canvas_click)

    # ================= 2. XỬ LÝ SỰ KIỆN CHUỘT =================

    def on_canvas_click(self, event):
        # Nếu đang Zoom/Pan thì bỏ qua
        if self.toolbar.mode != "": return

        if event.inaxes != self.ax: return
        if self.pos is None: return

        clicked_node = None
        x_click, y_click = event.xdata, event.ydata
        
        # Tìm nút gần nhất
        for node, (nx_coord, ny_coord) in self.pos.items():
            dist = np.sqrt((x_click - nx_coord)**2 + (y_click - ny_coord)**2)
            if dist < 0.1: 
                clicked_node = node
                break

        mode = self.mouse_mode.get()

        if mode == "view":
            if clicked_node is not None:
                self.log(f"Đang xem đỉnh: {clicked_node}")
                # Tự điền vào ô Start/End
                if not self.ent_start.get(): self.ent_start.insert(0, str(clicked_node))
                elif not self.ent_end.get(): self.ent_end.insert(0, str(clicked_node))

        elif mode == "delete_node":
            if clicked_node is not None:
                self.G.remove_node(clicked_node)
                if clicked_node in self.pos: del self.pos[clicked_node]
                self.log(f"Đã xóa đỉnh {clicked_node}")
                self.draw_graph()

        elif mode == "add_edge":
            if clicked_node is None:
                self.selected_node = None
                self.draw_graph()
                return

            if self.selected_node is None:
                self.selected_node = clicked_node
                self.log(f"Chọn nguồn: {clicked_node}. Hãy click vào đỉnh đích...")
                self.draw_graph(highlight_nodes=[clicked_node])
            else:
                u, v = self.selected_node, clicked_node
                if u == v:
                    self.log("Không thể tự nối chính mình.")
                else:
                    try: w = int(self.ent_weight.get())
                    except: w = 1
                    self.G.add_edge(u, v, weight=w, capacity=w)
                    self.log(f"Đã nối: {u} -> {v} (w={w})")
                
                self.selected_node = None
                self.draw_graph()

    # ================= 3. LOGIC HỆ THỐNG & HELPER =================

    def them_dinh_thu_cong(self):
        try:
            node_id = int(self.ent_node_id.get())
            if self.G.has_node(node_id):
                messagebox.showwarning("Trùng lặp", f"Đỉnh {node_id} đã tồn tại!")
                return
            self.G.add_node(node_id)
            self.log(f"Đã thêm đỉnh lẻ: {node_id}")
            self.pos = None # Reset pos để vẽ lại layout
            self.draw_graph()
            self.ent_node_id.delete(0, tk.END)
        except ValueError:
            messagebox.showerror("Lỗi", "Vui lòng nhập ID đỉnh là số nguyên!")

    def log(self, msg):
        self.txt_log.insert(tk.END, f"> {msg}\n")
        self.txt_log.see(tk.END)

    def draw_graph(self, highlight_nodes=None, highlight_edges=None, custom_edge_labels=None, title="Đồ thị hiện tại"):
        self.ax.clear()
        self.ax.set_title(title)
        self.ax.axis('off')

        if len(self.G.nodes) == 0:
            self.canvas.draw()
            return

        # Tính toán layout nếu chưa có hoặc số lượng nút thay đổi
        if self.pos is None:
             self.pos = nx.spring_layout(self.G, seed=42)
        else:
            new_nodes = [n for n in self.G.nodes if n not in self.pos]
            if new_nodes:
                self.pos = nx.spring_layout(self.G, seed=42) 

        # Vẽ Nút
        node_colors = []
        for n in self.G.nodes():
            if highlight_nodes and n in highlight_nodes:
                node_colors.append('orange')
            else:
                node_colors.append('lightblue')

        nx.draw_networkx_nodes(self.G, self.pos, ax=self.ax, node_color=node_colors, node_size=600)
        nx.draw_networkx_labels(self.G, self.pos, ax=self.ax, font_size=10, font_weight='bold')

        # Vẽ Cạnh
        if self.is_directed:
            nx.draw_networkx_edges(self.G, self.pos, ax=self.ax, arrowstyle='->', arrowsize=20, edge_color='gray', alpha=0.6)
        else:
            nx.draw_networkx_edges(self.G, self.pos, ax=self.ax, edge_color='gray', alpha=0.6)

        # Vẽ Nhãn
        if custom_edge_labels: labels = custom_edge_labels
        else: labels = nx.get_edge_attributes(self.G, 'weight')
        nx.draw_networkx_edge_labels(self.G, self.pos, edge_labels=labels, ax=self.ax)

        # Highlight
        if highlight_edges:
            if self.is_directed:
                nx.draw_networkx_edges(self.G, self.pos, edgelist=highlight_edges, ax=self.ax, width=2.5, edge_color='red', arrowstyle='->', arrowsize=20)
            else:
                nx.draw_networkx_edges(self.G, self.pos, edgelist=highlight_edges, ax=self.ax, width=2.5, edge_color='red')

        self.canvas.draw()

    # --- TẠO MẪU ĐỒ THỊ ---
    def tao_ngau_nhien(self):
        self.G.clear()
        self.pos = None
        self.selected_node = None
        n = random.randint(6, 10)
        temp_G = nx.gnm_random_graph(n, int(n * 1.5), directed=self.is_directed)
        if self.is_directed: self.G = nx.DiGraph()
        else: self.G = nx.Graph()
        self.G.add_nodes_from(temp_G.nodes())
        for u, v in temp_G.edges():
            w = random.randint(1, 15)
            self.G.add_edge(u, v, weight=w, capacity=w+5)
        self.log(f"Đã tạo ngẫu nhiên {n} đỉnh.")
        self.draw_graph()

    def tao_mau_2_phia(self):
        self.G.clear()
        self.pos = None
        # Tạo đồ thị 2 phía 5-5
        G_bi = nx.bipartite.random_graph(5, 5, 0.5, directed=self.is_directed)
        if self.is_directed: self.G = nx.DiGraph()
        else: self.G = nx.Graph()
        self.G.add_nodes_from(G_bi.nodes())
        for u, v in G_bi.edges():
            self.G.add_edge(u, v, weight=random.randint(1,10), capacity=10)
        
        # Layout 2 phía đẹp mắt
        top = {n for n, d in G_bi.nodes(data=True) if d["bipartite"] == 0}
        self.pos = nx.bipartite_layout(self.G, top)
        self.log("Đã tạo mẫu Đồ thị 2 Phía.")
        self.draw_graph(title="Mẫu 2 Phía")

    def tao_mau_euler(self):
        self.G.clear()
        self.pos = None
        if self.is_directed:
            # Tạo vòng tròn có hướng
            self.G = nx.DiGraph()
            nx.add_cycle(self.G, range(6))
            for u, v in self.G.edges():
                self.G[u][v]['weight'] = 5
                self.G[u][v]['capacity'] = 10
            self.log("Đã tạo mẫu Euler Có hướng (Vòng tròn).")
        else:
            # Tạo đồ thị bậc chẵn (Regular graph bậc 4)
            self.G = nx.Graph()
            G_reg = nx.random_regular_graph(4, 7) # 7 đỉnh, bậc 4
            self.G.add_nodes_from(G_reg.nodes())
            for u, v in G_reg.edges():
                self.G.add_edge(u, v, weight=random.randint(1,5), capacity=10)
            self.log("Đã tạo mẫu Euler Vô hướng (Bậc 4).")
        self.draw_graph(title="Mẫu Euler")

    def reset_graph(self):
        self.G.clear()
        self.pos = None
        self.log("Đã xóa trắng.")
        self.draw_graph()

    def doi_loai_do_thi(self):
        if self.var_graph_type.get() == 1:
            self.is_directed = False
            self.G = nx.Graph()
            self.log("Đổi sang: VÔ HƯỚNG (Reset).")
        else:
            self.is_directed = True
            self.G = nx.DiGraph()
            self.log("Đổi sang: CÓ HƯỚNG (Reset).")
        self.pos = None
        self.draw_graph()

    def get_uv(self):
        try: return int(self.ent_start.get()), int(self.ent_end.get())
        except: return None, None

    # ================= 4. CÁC THUẬT TOÁN =================

    def run_dijkstra(self):
        u, v = self.get_uv()
        if u is None: return
        try:
            path = nx.dijkstra_path(self.G, u, v, weight='weight')
            cost = nx.dijkstra_path_length(self.G, u, v, weight='weight')
            self.log(f"Dijkstra {u}->{v}: Cost={cost}, Path={path}")
            self.draw_graph(highlight_nodes=path, highlight_edges=list(zip(path, path[1:])), title=f"Dijkstra: Cost {cost}")
        except:
            messagebox.showinfo("KQ", "Không có đường đi!")

    def run_traversal(self, method):
        try: s = int(self.ent_start.get())
        except: 
            if len(self.G)>0: s=list(self.G.nodes)[0]
            else: return
        
        if method == 'BFS':
            edges = list(nx.bfs_edges(self.G, s))
            nodes = list(nx.bfs_tree(self.G, s))
        else:
            edges = list(nx.dfs_edges(self.G, s))
            nodes = list(nx.dfs_tree(self.G, s))
        self.log(f"{method}: {nodes}")
        self.draw_graph(highlight_nodes=nodes, highlight_edges=edges, title=f"{method} từ {s}")

    def check_bipartite(self):
        if nx.is_bipartite(self.G):
            self.log("LÀ ĐỒ THỊ 2 PHÍA.")
            colors = nx.bipartite.color(self.G)
            node_colors = ['#90EE90' if colors[n]==0 else '#FFB6C1' for n in self.G.nodes()]
            self.ax.clear()
            nx.draw(self.G, self.pos, node_color=node_colors, with_labels=True, ax=self.ax)
            self.canvas.draw()
        else:
            self.log("KHÔNG phải 2 phía.")
            messagebox.showinfo("KQ", "Không phải đồ thị 2 phía.")

    # YÊU CẦU 6: BIỂU DIỄN
    def show_representations(self):
        self.log("=== MA TRẬN KỀ ===")
        try: self.log(str(nx.to_numpy_array(self.G)))
        except: pass
        self.log("=== DANH SÁCH KỀ ===")
        for line in nx.generate_adjlist(self.G): self.log(line)
        self.log("=== DANH SÁCH CẠNH ===")
        for u,v,d in self.G.edges(data=True):
            self.log(f"({u}, {v}, w={d.get('weight', 1)})")

    # YÊU CẦU 7.1 & 7.2: PRIM / KRUSKAL
    def run_mst(self):
        if self.is_directed:
            messagebox.showerror("Lỗi", "MST chỉ cho Vô hướng!")
            return
        T = nx.minimum_spanning_tree(self.G, algorithm='prim')
        edges = list(T.edges(data=True))
        total = sum(d['weight'] for u,v,d in edges)
        self.log(f"MST Total: {total}")
        self.draw_graph(highlight_edges=[(u,v) for u,v,d in edges], title=f"MST Total: {total}")

    # YÊU CẦU 7.3: FORD-FULKERSON
    def run_max_flow(self):
        if not self.is_directed:
            messagebox.showerror("Lỗi", "Max Flow cần Có hướng!")
            return
        u, v = self.get_uv()
        if u is None: return
        try:
            val, flow_dict = nx.maximum_flow(self.G, u, v, capacity='capacity')
            self.log(f"Max Flow {u}->{v} = {val}")
            lbls = {}
            hl_edges = []
            for su, neighbors in flow_dict.items():
                for sv, f in neighbors.items():
                    cap = self.G[su][sv]['capacity']
                    lbls[(su, sv)] = f"{f}/{cap}"
                    if f > 0: hl_edges.append((su, sv))
            self.draw_graph(highlight_edges=hl_edges, custom_edge_labels=lbls, title=f"Max Flow: {val}")
        except Exception as e: self.log(str(e))

    # YÊU CẦU 7.5: HIERHOLZER
    def run_hierholzer(self):
        if nx.is_eulerian(self.G):
            circuit = list(nx.eulerian_circuit(self.G))
            self.log(f"[Hierholzer] Circuit: {circuit}")
            self.draw_graph(highlight_edges=circuit, title="Hierholzer")
        else:
            messagebox.showwarning("Lỗi", "Không có chu trình Euler.")

    # YÊU CẦU 7.4: FLEURY
    def run_fleury(self):
        if not nx.is_eulerian(self.G):
            messagebox.showwarning("Lỗi", "Không có chu trình Euler.")
            return

        self.log("Chạy Fleury (Mô phỏng)...")
        G_temp = self.G.copy()
        if len(G_temp.nodes()) == 0: return
        u = list(G_temp.nodes())[0] # Chọn đỉnh bất kỳ
        
        path = []
        path_edges = []
        
        while G_temp.number_of_edges() > 0:
            neighbors = list(G_temp.neighbors(u))
            for v in neighbors:
                # Chọn cạnh nếu: Chỉ còn 1 đường đi HOẶC không phải là cầu
                if len(neighbors) == 1 or not self.is_bridge(G_temp, u, v):
                    path.append(u)
                    path_edges.append((u, v))
                    G_temp.remove_edge(u, v)
                    u = v
                    break
        path.append(u)
        
        self.log(f"[Fleury] Path: {path}")
        self.draw_graph(highlight_edges=path_edges, title="Fleury Algorithm")

    def is_bridge(self, G, u, v):
        G.remove_edge(u, v)
        is_bridge = not nx.has_path(G, u, v)
        G.add_edge(u, v)
        return is_bridge

if __name__ == "__main__":
    root = tk.Tk()
    app = UngDungDoThi(root)
    root.mainloop()