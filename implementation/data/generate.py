import os
import networkx as nx
import numpy as np

def generate_random_graph(
        model_choice=4,        # 1: uniform, 2: binomial, 3: barabasi_albert, 4: watts_strogatz, 5: stochastic_block
        num_vertices=1000,
        # Model-specific parameters
        num_edges=15000,       # For 'uniform' (G(n, M))
        p=0.005,               # For 'binomial' (G(n, p))
        m=5,                   # For 'barabasi_albert' (edges per new node)
        k=6,                   # For 'watts_strogatz' (nearest neighbors)
        rewire_p=0.1,          # For 'watts_strogatz' (rewiring probability)
        sizes=None,            # For 'stochastic_block' (block sizes)
        probs=None,            # For 'stochastic_block' (connectivity matrix)
        min_weight=1.0, 
        max_weight=5.0, 
        directed=False, 
        weighted=False):
    
    # Map numbers to model names
    model_map = {
        1: "uniform",
        2: "binomial",
        3: "barabasi_albert",
        4: "watts_strogatz",
        5: "stochastic_block"
    }
    
    if model_choice not in model_map:
        raise ValueError(f"Invalid model choice: {model_choice}. Choose between 1 and 5.")
        
    model = model_map[model_choice]
    num_vertices = int(num_vertices)
    rng = np.random.default_rng()
    
    # 1. Generate graph using NetworkX based on the selected model
    if model == "uniform":
        num_edges = int(num_edges)
        max_possible = num_vertices * (num_vertices - 1) if directed else (num_vertices * (num_vertices - 1)) // 2
        if num_edges > max_possible:
            raise ValueError(f"EDGES ({num_edges}) > MAX_POSSIBLE_EDGES ({max_possible})")
        G = nx.gnm_random_graph(num_vertices, num_edges, directed=directed)
        
    elif model == "binomial":
        G = nx.erdos_renyi_graph(num_vertices, p, directed=directed)
        
    elif model == "barabasi_albert":
        G = nx.barabasi_albert_graph(num_vertices, m)
        if directed:
            G = G.to_directed()
            
    elif model == "watts_strogatz":
        G = nx.watts_strogatz_graph(num_vertices, k, rewire_p)
        if directed:
            G = G.to_directed()
            
    elif model == "stochastic_block":
        if sizes is None:
            sizes = [num_vertices // 3, num_vertices // 3, num_vertices - 2 * (num_vertices // 3)]
        if probs is None:
            probs = [[0.15, 0.01, 0.01], 
                     [0.01, 0.20, 0.02], 
                     [0.01, 0.02, 0.10]]
        G = nx.stochastic_block_model(sizes, probs, directed=directed)

    # 2. Extract edges and format weights (Shift 0-indexed to 1-indexed)
    final_edges = []
    for u, v, _ in G.edges(data=True):
        u_1 = u + 1
        v_1 = v + 1
        
        if u_1 == v_1:  # Skip self-loops if generated
            continue
            
        weight = round(float(rng.uniform(min_weight, max_weight)), 1) if weighted else 1.0
        final_edges.append((u_1, v_1, weight))

    actual_edges = len(final_edges)
    actual_vertices = G.number_of_nodes()

    # 3. Build descriptive string containing model details for your loader
    desc_parts = [f"model={model}", f"vertices={actual_vertices}", f"edges={actual_edges}"]
    if model == "uniform":
        desc_parts.append(f"num_edges={num_edges}")
    elif model == "binomial":
        desc_parts.append(f"p={p}")
    elif model == "barabasi_albert":
        desc_parts.append(f"m={m}")
    elif model == "watts_strogatz":
        desc_parts.append(f"k={k}")
        desc_parts.append(f"rewire_p={rewire_p}")
    elif model == "stochastic_block":
        desc_parts.append(f"sizes={sizes}")

    description_str = ", ".join(desc_parts)

    # 4. Build output file layout matching your custom format
    output = [
        f"# directed = {1 if directed else 0}",
        f"# weighted = {1 if weighted else 0}",
        f"# vertices = {actual_vertices}",
        f"# edges    = {actual_edges}",
        f"# description = {description_str}",
        "/*"
    ]
    
    for u, v, weight in sorted(final_edges):
        output.append(f"    {u};{v};{weight}")
        
    output.append("*/")
    
    return "\n".join(output), actual_vertices, actual_edges, model


# --- Configuration ---
# MODEL_CHOICE options:
#   1 = Uniform (G(n, M))
#   2 = Binomial (G(n, p))
#   3 = Barabási–Albert (Scale-Free)
#   4 = Watts–Strogatz (Small-World)
#   5 = Stochastic Block Model (Communities)

MODEL_CHOICE = 4       
VERTICES = 1000
EDGES = 15_000         
P = 0.005              
BARABASI_M = 5         
WATTS_K = 10            
REWIRE_P = 0.1         
SIZES = None           
PROBS = None           
MIN_WEIGHT = 1.0 
MAX_WEIGHT = 5.0 
DIRECTED = False 
WEIGHTED = False


# Generate graph string and metadata
g_string, v_count, e_count, model_name = generate_random_graph(
    model_choice=MODEL_CHOICE,
    num_vertices=VERTICES,
    num_edges=EDGES,       
    p=P,                   
    m=BARABASI_M,          
    k=WATTS_K,             
    rewire_p=REWIRE_P,     
    sizes=SIZES,           
    probs=PROBS,           
    min_weight=MIN_WEIGHT, 
    max_weight=MAX_WEIGHT, 
    directed=DIRECTED, 
    weighted=WEIGHTED
)
density = (2 * e_count) / (v_count * (v_count - 1))

# File and directory handling
dir_path = f"exampleGraphs/N{VERTICES}"
os.makedirs(dir_path, exist_ok=True)

filename = f"{dir_path}/N{VERTICES}_{model_name.upper()}_E{e_count}{'WG' if WEIGHTED else ''}.graph"
with open(filename, "w", encoding="utf-8") as file:
    file.write(g_string)

print(f"Graph ({model_name}) with density (D = {density}) generated and saved to: {filename}")