import json
import sys
import heapq

def load_graph(filepath):
    with open(filepath, 'r') as f:
        return json.load(f)

def shortest_time(edges, from_edge, from_pos, to_edge, to_pos):
    if from_edge == to_edge:
        edge = edges[from_edge]
        return abs(to_pos - from_pos) / edge['edge_max_speed']

    pq = [(0.0, from_edge, from_pos)]
    visited = set()

    while pq:
        time, eid, pos = heapq.heappop(pq)

        key = (eid, round(pos * 1000))
        if key in visited:
            continue
        visited.add(key)

        if eid == to_edge:
            edge = edges[eid]
            return time + abs(to_pos - pos) / edge['edge_max_speed']

        edge = edges[eid]
        speed = edge['edge_max_speed']
        length = edge['edge_len']

        if pos < length:
            t = (length - pos) / speed
            for nxt in edge['incident_edges']:
                heapq.heappush(pq, (time + t, nxt, 0.0))

        if pos > 0:
            t = pos / speed
            for other in edges.values():
                if eid in other['incident_edges']:
                    heapq.heappush(pq, (time + t, other['edge_id'], float(other['edge_len'])))

    return float('inf')

def reachable_positions(edges, from_edge, from_pos, time_limit):
    pq = [(0.0, from_edge, from_pos)]
    visited = set()
    positions = []

    while pq:
        time, eid, pos = heapq.heappop(pq)

        if time > time_limit:
            continue

        key = (eid, round(pos * 1000))
        if key in visited:
            continue
        visited.add(key)

        positions.append((eid, pos))

        edge = edges[eid]
        speed = edge['edge_max_speed']
        length = edge['edge_len']

        if pos < length:
            t = (length - pos) / speed
            if time + t <= time_limit:
                heapq.heappush(pq, (time + t, eid, float(length)))
                for nxt in edge['incident_edges']:
                    heapq.heappush(pq, (time + t, nxt, 0.0))

        if pos > 0:
            t = pos / speed
            if time + t <= time_limit:
                heapq.heappush(pq, (time + t, eid, 0.0))
                for other in edges.values():
                    if eid in other['incident_edges']:
                        heapq.heappush(pq, (time + t, other['edge_id'], float(other['edge_len'])))

    return positions

def main():
    graph_path = sys.argv[1]
    graph_data = load_graph(graph_path)
    edges = {e['edge_id']: e for e in graph_data['edges']}
    doctors = {}

    print("START", flush=True)

    for line in sys.stdin:
        parts = line.strip().split()
        cmd = parts[0]

        if cmd == "CONTRACTOR":
            ts, did, eid, epos = int(parts[1]), int(parts[2]), int(parts[3]), float(parts[4])
            doctors[did] = (ts, eid, epos * edges[eid]['edge_len'])
            print("NEXT", flush=True)

        elif cmd == "ORDER":
            ts, oid, eid, epos = int(parts[1]), int(parts[2]), int(parts[3]), float(parts[4])
            target_pos = epos * edges[eid]['edge_len']
            result = []

            for did, (last_ts, last_eid, last_pos) in doctors.items():
                elapsed = ts - last_ts
                reachable = reachable_positions(edges, last_eid, last_pos, elapsed)

                max_time = 0.0
                for r_eid, r_pos in reachable:
                    t = shortest_time(edges, r_eid, r_pos, eid, target_pos)
                    max_time = max(max_time, t)

                if max_time <= 300:
                    result.append(did)

            if result:
                print(' '.join(map(str, result[:5])), flush=True)
            else:
                print("-1", flush=True)

        elif cmd == "SHUTDOWN":
            break

if __name__ == "__main__":
    main()
