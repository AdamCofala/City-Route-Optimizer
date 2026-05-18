import csv
import heapq
from datetime import datetime, time, timedelta

from Graph import Graph


class CityRouteOptimizer:
    def __init__(self, data_file):
        self.city = Graph()
        self.build_city(data_file)

    def build_city(self, data_file):
        with open(data_file, "r") as file:
            file_reader = csv.reader(file)
            next(file_reader)

            for row in file_reader:
                u, v = int(row[0]), int(row[1])
                length, morning, midday, evening = map(float, row[2:])
                night = midday * 0.75

                self.city.add_edge(
                    u,
                    v,
                    {
                        "length": length,
                        "time_morning": morning,
                        "time_midday": midday,
                        "time_evening": evening,
                        "time_night": night,
                    },
                )

        return self.city

    def shortest_length(self, start):

        # Dict to store shortest distances: {node: distance}
        dist = {node: float("inf") for node in self.city.nodes()}

        # Dict to store previous nodes: {node: previous_node}
        prev = {node: None for node in self.city.nodes()}

        # Initialize the starting node's distance to 0 and add it to the priority queue
        dist[start] = 0
        heap = [(0, start)]

        while heap:
            # Get the node with the smallest distance
            curr_dist, u = heapq.heappop(heap)

            if curr_dist > dist[u]:  # Skip if we have already found a shorter path to u
                continue

            for v, weights in self.city.neighbors(u):
                # Distance to neighbor v through u
                new_dist = dist[u] + weights["length"]

                if new_dist < dist[v]:  # Check if the new distance is shorter
                    dist[v] = new_dist
                    prev[v] = u

                    # Add neighbor v to the priority queue
                    heapq.heappush(heap, (new_dist, v))

        return dist, prev

    @staticmethod
    def reconstruct_path(prev, start, end):
        path = []
        current = end

        while current is not None:
            path.append(current)
            current = prev[current]
        path.reverse()

        if path[0] == start:
            return path
        return []

    def get_shortest_route(self, start, end):
        distance, prev_vec = self.shortest_length(start)
        return self.reconstruct_path(prev_vec, start, end), distance[end]

    def shortest_time(self, start, t: time):

        # Dict to store shortest durations: {node: duration}
        duration = {node: float("inf") for node in self.city.nodes()}

        # Dict to store arrival times: {node: arrival_time}
        arrival = {node: t for node in self.city.nodes()}

        # Dict to store previous nodes: {node: previous_node}
        prev = {node: None for node in self.city.nodes()}

        duration[start] = 0
        arrival[start] = t
        heap = [(0, start)]

        while heap:
            curr_duration, u = heapq.heappop(heap)

            if curr_duration > duration[u]:
                continue

            for v, weights in self.city.neighbors(u):
                # Check current time zone
                curr_time_label = self.map_time(arrival[u])

                # Calculate new duration to neighbor v through u
                new_dur = duration[u] + weights[curr_time_label]

                if new_dur < duration[v]:
                    duration[v] = new_dur
                    prev[v] = u
                    arrival[v] = self.add_minutes(arrival[u], weights[curr_time_label])
                    heapq.heappush(heap, (new_dur, v))

        return duration, prev

    def get_shortest_time_route(self, start, end, t: time):
        arrival, prev_vec = self.shortest_time(start, t)
        return (
            self.reconstruct_path(prev_vec, start, end),
            arrival[end],
            self.add_minutes(t, arrival[end]),
        )

    @staticmethod
    def add_minutes(t: time, duration: float):

        minutes = int(duration)
        seconds = (duration - minutes) * 60

        dt = datetime.combine(datetime.min, t)
        dt += timedelta(minutes=minutes, seconds=seconds)
        return dt.time()

    @staticmethod
    def map_time(t: time):
        hour = t.hour

        if 7 <= hour < 10:
            return "time_morning"
        elif 10 <= hour < 16:
            return "time_midday"
        elif 16 <= hour < 20:
            return "time_evening"
        else:
            return "time_night"

    def is_connected(self):
        nodes = list(self.city.nodes())
        if not nodes:
            return True

        visited = set()
        stack = [nodes[0]]

        while stack:
            u = stack.pop()
            if u not in visited:
                visited.add(u)
                stack.extend(v for v, _ in self.city.neighbors(u))

        return len(visited) == len(nodes)

    def all_nodes_route(self):
        if not self.is_connected():
            return []

        nodes = list(self.city.nodes())

        dist = {}
        prev = {}
        for n in nodes:
            dist[n], prev[n] = self.shortest_length(n)

        best_path = None
        best_dist = float("inf")

        for start in nodes:
            print(f"Starting from {start}, best route: {best_dist}")
            path = [start]
            unvisited = set(nodes)
            unvisited.remove(start)

            # Go to nearest unvisited neighbor until all nodes are visited
            while unvisited:
                curr = path[-1]

                next = min(unvisited, key=lambda n: dist[curr][n])

                path.append(next)
                unvisited.remove(next)

            path = self.two_opt(path, dist)

            total = sum(dist[a][b] for a, b in zip(path, path[1:]))

            if total < best_dist:
                best_dist = total
                best_path = path

        full_path = []
        total_dist = 0

        for a, b in zip(best_path, best_path[1:]):
            segment = self.reconstruct_path(prev[a], a, b)
            full_path += segment[:-1]
            total_dist += dist[a][b]

        full_path.append(best_path[-1])

        return full_path, total_dist

    def two_opt(self, path, dist):
        improved = True
        n = len(path)

        while improved:
            improved = False
            for i in range(1, n - 1):
                for j in range(i + 1, n):
                    a, b = path[i - 1], path[i]
                    c, d = path[j - 1], path[j % n]

                    if dist[a][c] + dist[b][d] < dist[a][b] + dist[c][d]:
                        path[i:j] = reversed(path[i:j])
                        improved = True
        return path


def main():
    optimizer = CityRouteOptimizer("./data/city_mid.csv")

    start, end = 28, 49
    t = time(23, 37)
    length_path, length_val = optimizer.get_shortest_route(start, end)
    time_path, time_value, arrival_time = optimizer.get_shortest_time_route(
        start, end, t
    )

    print(f" [- Start: {start}, {t} ---> End: {end} -]")
    print(f"Shortest length: {length_val:.2f} | Path: {length_path}")
    print(
        f"Shortest time: {time_value:.2f} | Arrival: {arrival_time} | Path: {time_path}"
    )

    print("--- TSP path --- \n")
    path, dist = optimizer.all_nodes_route()
    print(f"Path: {path} | Total distance: {dist:.2f}")


if __name__ == "__main__":
    main()
