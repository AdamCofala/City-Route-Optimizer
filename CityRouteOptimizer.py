import csv
import heapq
from datetime import datetime, time, timedelta
import random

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

    def get_shortest_route(self, start, end):
        distance, prev_vec = self.shortest_length(start)
        return self.reconstruct_path(prev_vec, start, end), distance[end]

    def shortest_length(self, start):
        dist = {node: float("inf") for node in self.city.nodes()}
        prev = {node: None for node in self.city.nodes()}
        dist[start] = 0
        heap = [(0, start)]

        while heap:
            curr_dist, u = heapq.heappop(heap)
            if curr_dist > dist[u]:
                continue
            for v, weights in self.city.neighbors(u):
                new_dist = dist[u] + weights["length"]
                if new_dist < dist[v]:
                    dist[v] = new_dist
                    prev[v] = u
                    heapq.heappush(heap, (new_dist, v))

        return dist, prev

    def get_shortest_time_route(self, start, end, t: time):
        arrival, prev_vec = self.shortest_time(start, t)
        return (
            self.reconstruct_path(prev_vec, start, end),
            arrival[end],
            self.add_minutes(t, arrival[end]),
        )

    def shortest_time(self, start, t: time):
        duration = {node: float("inf") for node in self.city.nodes()}
        arrival = {node: t for node in self.city.nodes()}
        prev = {node: None for node in self.city.nodes()}

        duration[start] = 0
        arrival[start] = t
        heap = [(0, start)]

        while heap:
            curr_duration, u = heapq.heappop(heap)
            if curr_duration > duration[u]:
                continue
            for v, weights in self.city.neighbors(u):
                curr_time_label = self.map_time(arrival[u])
                new_dur = duration[u] + weights[curr_time_label]
                if new_dur < duration[v]:
                    duration[v] = new_dur
                    prev[v] = u
                    arrival[v] = self.add_minutes(arrival[u], weights[curr_time_label])
                    heapq.heappush(heap, (new_dur, v))

        return duration, prev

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

            # nearest
            while unvisited:
                curr = path[-1]

                nxt = min(unvisited, key=lambda n: dist[curr][n])

                path.append(nxt)
                unvisited.remove(nxt)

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

    print(f"--- TSP path --- \n {optimizer.all_nodes_route()}")


if __name__ == "__main__":
    main()
