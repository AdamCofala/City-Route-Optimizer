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

    def get_neighbours(self, node):
        return self.adj[node].items()

    def get_nodes(self):
        return self.adj.keys()

    def build(self, labels, data):
        self.adj.clear()
        weights_labels = labels[2:]

        for edge in data:
            weights = {}

            u = edge[0]
            v = edge[1]
            weights_values = edge[2:]

            for label, value in zip(weights_labels, weights_values):
                weights[label] = value

            self.add_edge(u, v, weights)
