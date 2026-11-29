# ROUTEX – Smart Courier & Logistics Optimization Platform
### Design and Analysis of Algorithms (DAA) Capstone Project • 100 Marks Evaluation
**Tagline:** *"Smarter Packing. Shorter Routes. Faster Deliveries."*  
**Technology Stack:** Python 3, Streamlit, Pandas, Plotly, NetworkX (visualization only), Matplotlib, ReportLab, Pytest  

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://daa-capstone-sem-3-ixef9u4sukar7dgsqgdhcv.streamlit.app/)

> 🚀 **Live Demo:** [https://daa-capstone-sem-3-ixef9u4sukar7dgsqgdhcv.streamlit.app/](https://daa-capstone-sem-3-ixef9u4sukar7dgsqgdhcv.streamlit.app/)

---

## 📌 1. Project Overview & Architecture
**ROUTEX** is a fully functional, enterprise-grade logistics optimization platform built to resolve the two classic computational bottlenecks of urban courier dispatch:
1. **The Box Filling / Payload Optimization Problem**: Selecting the optimal subset of customer parcels under vehicle weight capacity constraints ($W$) to maximize priority utility using discrete 0/1 selection.
2. **The Vehicle Routing Problem**: Constructing an ordered, closed delivery tour starting at the central logistics warehouse depot, servicing all selected delivery stops, and returning to the depot with minimum total kilometers traveled.

### Pure First-Principles Algorithmic Implementations:
All algorithms are implemented **manually from first principles** in dedicated modular Python files without using library shortcuts:
- **Divide and Conquer**: Manual Merge Sort with intermediate merge-tree trace logging.
- **Dynamic Programming**: Manual 0/1 Knapsack with complete 2D bottom-up tabulation and backtracking.
- **Greedy Graph Traversal**: Manual Dijkstra's Algorithm using a min-heap priority queue for road shortest paths.
- **Approximation Technique**: Manual Nearest Neighbour heuristic for metric Traveling Salesperson Problem (TSP).

---

## 🏛️ 2. Platform Modules Breakdown

### Module 1: Overview Dashboard
- High-level enterprise SaaS workspace featuring 10 live operational KPIs: Incoming Parcels, High-Priority Count, Loaded Parcels, Postponed Parcels, Vehicle Capacity, Utilized Weight, Remaining Space, Delivery Stops, Tour Distance, and Algorithm Runtime.
- Four interactive Plotly charts: Priority Distribution, Package Weight Histogram, 0/1 Packing Allocation, and Algorithm Execution Times.

### Module 2: Parcel Management
- Full CRUD operations:
  - Add new parcels with field validation (unique ID, customer name, zone node, positive weight, positive deadline, priority rank, priority value).
  - Edit existing parcels with live recalculation.
  - Delete parcels with danger-zone protection.
  - Multi-attribute search and filtering (keyword query, priority filter, network zone node filter).
  - Batch CSV import with automated column mapping, missing value handling, and data cleaning.
  - Instant CSV export of current inventory.

### Module 3: Sorting & Prioritization
- Pure manual Merge Sort with multi-criteria support:
  - Delivery deadline urgency (earliest deadline first).
  - Priority rank (Critical > High > Medium > Low).
  - Priority utility score (highest value first).
  - Value-to-weight density ratio.
- Side-by-side comparison of original incoming order vs. sorted order.
- Divide-and-conquer walkthrough explaining recurrence $T(n) = 2T(n/2) + \Theta(n)$.
- Step-by-step intermediate recursion tree viewer showing split and merge stages.
- Empirical runtime measurement with `time.perf_counter()` and comparison counters.

### Module 4: Package Optimization (0/1 Knapsack DP)
- Solves payload capacity optimization via bottom-up dynamic programming:
  $$DP[i][w] = \max(DP[i-1][w], \ DP[i-1][w - w_i] + v_i)$$
- Interactive vehicle capacity slider ($W = 10 \dots 250$ kg) triggering immediate live recalculation.
- Segregated tables for Loaded Parcels vs. Capacity-Gated Postponed Parcels.
- Complete 2D Dynamic Programming Tabulation Table inspector with dimension stats.
- Robust handling of edge cases (empty dataset, zero capacity, overweight items, equal values).

### Module 5: Delivery Graph & Routing
- Weighted city road network with Warehouse Depot and 12 distinct metropolitan delivery zones.
- Interactive Plotly route map with coordinates, physical road edges, depot marker, and TSP trajectory overlay.
- Graph Customization Suite:
  - Modify road distances in real time (automatically updates adjacency matrix, Dijkstra paths, and TSP route).
  - Add new delivery location nodes with coordinates and road connections.
  - Point-to-Point Dijkstra path finder between any two network vertices.
- Nearest Neighbour TSP Approximation:
  - Starts at Warehouse Depot, hops to nearest unvisited location, visits all selected locations, returns to depot.
  - Deduplicates multiple parcels addressed to the same location (visited exactly once).
  - Full turn-by-turn road manifest with junction sequences.

### Module 6: Performance Analytics
- Multi-dataset empirical benchmarks measured with `time.perf_counter()` across sizes $N = 10, 100, 500, 1000, 2000$.
- Interactive Plotly line charts and academic multi-panel Matplotlib figures.
- Asymptotic Big-O vs. Empirical Runtime analysis.
- Detailed optimization discussion:
  - 1D space compression for Knapsack DP ($O(W)$ memory).
  - A* search with Euclidean heuristic for large-scale road graphs.
  - 2-Opt local search post-processing to untangle TSP route intersections.

### Module 7: Testing Centre (10 Automated Test Suites)
Comprehensive automated testing verifying algorithmic correctness against independent expected results and brute-force power set evaluations:
1. Normal Parcel Input & Brute-Force Knapsack ($2^N$ subset check)
2. Empty Parcel Dataset handling
3. Zero Vehicle Capacity boundary condition
4. Parcel Heavier than Vehicle Capacity
5. Duplicate Delivery Locations deduplication
6. Disconnected Graph & unreachable nodes handling
7. Single Delivery Location minimal cycle
8. Multiple Delivery Locations TSP completeness
9. Equal Parcel Priorities & Merge Sort stability
10. Scalability across varying input sizes

### Module 8: Reports & Documentation
- **Formal PDF Report**: Multi-page publication-quality document built with ReportLab, complete with executive KPI table, complexity breakdown, optimal packing plan, TSP route manifest, test verification results, limitations, and future scope.
- **CSV Data Export**: Multi-section operational manifest with parcel records and leg distances.

---

## 🧮 3. Algorithmic Specifications & Complexity Matrix

| Algorithm | File | Paradigm | Time (Best) | Time (Avg) | Time (Worst) | Space | Key Role in ROUTEX |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **Merge Sort** | `algorithms/merge_sort.py` | Divide & Conquer | $\Omega(N \log N)$ | $\Theta(N \log N)$ | $O(N \log N)$ | $O(N)$ | Multi-criteria parcel prioritization |
| **0/1 Knapsack** | `algorithms/knapsack.py` | Dynamic Programming | $\Theta(N \cdot W)$ | $\Theta(N \cdot W)$ | $\Theta(N \cdot W)$ | $O(N \cdot W)$ | Discrete vehicle payload selection |
| **Dijkstra's** | `algorithms/dijkstra.py` | Greedy Graph | $O(V \log V)$ | $O((V+E)\log V)$ | $O((V+E)\log V)$ | $O(V+E)$ | All-pairs road network shortest paths |
| **Nearest Neighbour** | `algorithms/nearest_neighbour.py` | Greedy Approximation | $\Theta(K^2)$ | $\Theta(K^2)$ | $\Theta(K^2)$ | $O(K)$ | Metric TSP delivery cycle tour |

---

## 📂 4. Project Directory Structure

```text
ROUTEX/
├── app.py                           # Central Streamlit Application (8 Modules)
├── requirements.txt                 # Project Dependencies
├── README.md                        # Academic Documentation & Evaluation Guide
│
├── algorithms/                      # Pure First-Principles Algorithmic Engine
│   ├── __init__.py                  # Package exports
│   ├── merge_sort.py                # Manual Merge Sort with merge-tree tracing
│   ├── knapsack.py                  # Manual 0/1 Knapsack DP with 2D table backtracking
│   ├── dijkstra.py                  # Manual Dijkstra with priority queue min-heap
│   └── nearest_neighbour.py         # Manual Nearest Neighbour TSP approximation
│
├── core/                            # Enterprise Domain Logic
│   ├── __init__.py
│   ├── parcel_manager.py            # Parcel CRUD, validation, search, filter, CSV I/O
│   ├── graph_manager.py             # Road network graph, node/edge editing, NetworkX
│   └── courier_engine.py            # End-to-end 4-stage optimization pipeline
│
├── analytics/                       # Performance & Benchmarking
│   ├── __init__.py
│   ├── benchmarking.py              # Scalability testing (N = 10..2000) with time.perf_counter
│   └── performance_charts.py        # Plotly comparison curves & Matplotlib figures
│
├── testing/                         # Automated Testing Centre
│   ├── __init__.py
│   └── test_algorithms.py           # 10 test suites with brute-force ground truth
│
├── tests/                           # Pytest Test Directory
│   ├── test_merge_sort.py           # Merge sort unit tests
│   ├── test_knapsack.py             # Knapsack DP unit tests
│   ├── test_dijkstra.py             # Dijkstra unit tests
│   └── test_tsp.py                  # TSP unit tests
│
├── reports/                         # PDF and CSV Generation Engine
│   ├── __init__.py
│   └── report_generator.py          # ReportLab PDF generator & CSV exporter
│
├── components/                      # Streamlit SaaS UI Components
│   ├── __init__.py
│   ├── sidebar.py                   # Dark enterprise navigation sidebar
│   └── charts.py                    # Plotly overview charts & interactive route map
│
└── data/                            # Sample Datasets & City Graph
    ├── city_graph.json              # Road network adjacency & coordinates
    ├── sample_parcels.csv           # 25-parcel standard sample
    └── sample_large_parcels.csv     # 100-parcel stress test sample
```

---

## 🚀 5. Installation & Execution Guide

### Step 1: Clone or Navigate to Directory
```bash
cd "DAA-archita capstone"
```

### Step 2: Install Required Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Run the Automated Unit Test Suite
To verify that all 22 algorithm and integration unit tests pass:
```bash
python3 -m pytest tests testing -v
```

### Step 4: Launch the ROUTEX Platform
```bash
streamlit run app.py
```
Open **`http://localhost:8501`** in any web browser to access the full enterprise dashboard.

---

## 🏆 6. Capstone Rubric Alignment (100 Marks)

| Phase | Marks | Deliverable Requirement | Implementation in ROUTEX |
| :---: | :---: | :--- | :--- |
| **Phase 1** | **20** | **Courier Problem Design & Planning** | Mathematical formulation of box packing & TSP routing, modular component separation, formal Big-O complexity tables. |
| **Phase 2** | **20** | **Package Prioritization and Box Filling** | Manual Merge Sort with recursion trace; Manual 0/1 Knapsack DP with full 2D table viewer and item backtracking. |
| **Phase 3** | **20** | **Route Maker and Graph Processing** | Manual Dijkstra with min-heap; Manual Nearest Neighbour TSP; interactive Plotly route map; road editing suite. |
| **Phase 4** | **20** | **Performance Testing & Optimization** | High-precision timers (`time.perf_counter()`); benchmarks across $N = 10 \dots 2000$; Plotly curves and Matplotlib figures; optimization analysis. |
| **Phase 5** | **20** | **Final Report and Demonstration** | Enterprise SaaS dashboard; 8 dedicated modules; PDF and CSV downloadable reports; 22 passing unit tests; complete documentation. |
