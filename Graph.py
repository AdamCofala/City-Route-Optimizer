
class Graph:
    def __init__(self):
        self.adj = {}  # Node -> Neighbours with weights

    def add_node(self, node):
        if node not in self.adj:
            self.adj[node] = {}

    def add_edge(self, u, v, weights: dict):

        self.add_node(u)
        self.add_node(v)

        self.adj[u][v] = weights
        self.adj[v][u] = weights

    def neighbors(self, node):
        return self.adj[node].items()

    def nodes(self):
        return self.adj.keys()





