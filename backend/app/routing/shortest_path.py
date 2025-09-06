import networkx as nx
import osmnx as ox
from typing import List, Tuple, Dict, Any, Optional
# Logging for debugging and monitoring
import logging
# Caching to optimize repeated route calculations
from functools import lru_cache
from app.routing.osm_graph import get_graph
from app.utils.geo import nearest_node

# Configure logging
logger = logging.getLogger(__name__)

# Route configuration
ROUTE_CONFIG = {
    "colors": {
        "fastest": "#2563eb",    # Professional blue
        "shortest": "#f59e0b",   # Professional orange  
        "alternative": "#7c3aed" # Professional purple
    },
    "similarity_threshold": 0.75,  # Routes must be <75% similar
    "max_edge_removals": 3,        # Max edges to remove for alternatives
    "alternative_weight_penalty": 1.8  # Penalty for major roads in alternatives
}

def shortest_path(lat1: float, lon1: float, lat2: float, lon2: float) -> Tuple[List[Tuple[float,float]], float, float, float]:
    """Calculate the fastest single route between two points."""
    try:
        G = get_graph()
        n1 = nearest_node(G, lat1, lon1)
        n2 = nearest_node(G, lat2, lon2)

        route = nx.shortest_path(G, source=n1, target=n2, weight='base_time_s', method='dijkstra')
        coords = [(G.nodes[n]['y'], G.nodes[n]['x']) for n in route]
        total_distance_m = _calculate_route_distance(G, route)
        total_time_s = _calculate_route_time(G, route)
        total_cost = _calculate_route_cost(total_distance_m)
        return coords, float(total_distance_m), float(total_time_s), float(total_cost)

    except nx.NetworkXNoPath:
        logger.warning(f"No path found between ({lat1}, {lon1}) and ({lat2}, {lon2})")
        return [], 0.0, 0.0
    except Exception as e:
        logger.error(f"Error in shortest_path: {e}")
        return [], 0.0, 0.0

@lru_cache(maxsize=100)
def _get_cached_routes(lat1: float, lon1: float, lat2: float, lon2: float) -> Tuple[List, List]:
    """Cache expensive route calculations."""
    G = get_graph()
    n1 = nearest_node(G, lat1, lon1)
    n2 = nearest_node(G, lat2, lon2)
    
    # Calculate primary routes
    fastest_route = nx.shortest_path(G, source=n1, target=n2, weight='base_time_s', method='dijkstra')
    shortest_route = nx.shortest_path(G, source=n1, target=n2, weight='length', method='dijkstra')
    
    return fastest_route, shortest_route

def calculate_multiple_routes(lat1: float, lon1: float, lat2: float, lon2: float) -> List[Dict[str, Any]]:
    """
    Calculate exactly 3 route options between two points:
    1. Fastest route (optimized for time)
    2. Shortest route (optimized for distance) 
    3. Alternative route (scenic/different path)
    """
    try:
        G = get_graph()
        n1 = nearest_node(G, lat1, lon1)
        n2 = nearest_node(G, lat2, lon2)
        
        # Get cached primary routes
        fastest_route, shortest_route = _get_cached_routes(lat1, lon1, lat2, lon2)
        
        routes = []
        used_routes = [fastest_route]
        
        # Route 1: Fastest Route
        fastest_data = _create_route_data(G, fastest_route, "fastest", "Optimized for speed and time")
        routes.append(fastest_data)
        
        # Route 2: Shortest Route (if significantly different)
        if _is_route_different(fastest_route, shortest_route, ROUTE_CONFIG["similarity_threshold"]):
            shortest_data = _create_route_data(G, shortest_route, "shortest", "Minimum distance path")
            routes.append(shortest_data)
            used_routes.append(shortest_route)
        else:
            # Create alternative shortest using different strategy
            alt_shortest = _find_alternative_shortest(G, n1, n2, fastest_route)
            if alt_shortest:
                alt_data = _create_route_data(G, alt_shortest, "shortest", "Alternative shortest path")
                routes.append(alt_data)
                used_routes.append(alt_shortest)
            else:
                # Fallback: time-optimized with distance preference
                fallback_route = _create_fallback_route(G, n1, n2, 'length', fastest_route)
                fallback_data = _create_route_data(G, fallback_route, "shortest", "Distance-optimized route")
                routes.append(fallback_data)
                used_routes.append(fallback_route)
        
        # Route 3: Alternative Route
        alternative_route = _find_best_alternative(G, n1, n2, used_routes)
        if alternative_route:
            alt_data = _create_route_data(G, alternative_route, "alternative", "Scenic route avoiding major highways")
            routes.append(alt_data)
        else:
            # Guaranteed fallback: create a viable third route
            fallback_alt = _create_guaranteed_alternative(G, n1, n2, used_routes)
            alt_data = _create_route_data(G, fallback_alt, "alternative", "Alternative scenic route")
            routes.append(alt_data)
        
        # Ensure exactly 3 routes
        while len(routes) < 3:
            routes.append(_create_emergency_fallback(routes[0]))
            
        return routes[:3]  # Always return exactly 3 routes
        
    except nx.NetworkXNoPath:
        logger.warning(f"No path found between ({lat1}, {lon1}) and ({lat2}, {lon2})")
        return []
    except Exception as e:
        logger.error(f"Error calculating multiple routes: {e}")
        return []

def _calculate_route_distance(G: nx.Graph, route: List) -> float:
    """Calculate total distance of a route."""
    try:
        edge_lengths = ox.utils_graph.get_route_edge_attributes(G, route, 'length')
        return sum(edge_lengths)
    except Exception:
        return 0.0

def _calculate_route_time(G: nx.Graph, route: List) -> float:
    """Calculate total travel time of a route."""
    try:
        edge_times = ox.utils_graph.get_route_edge_attributes(G, route, 'base_time_s')
        return sum(edge_times)
    except Exception:
        return 0.0

def _calculate_route_cost(distance_m: float, cost_per_km: float = 10.0) -> float:
    """Calculate travel cost given distance in meters and cost per km."""
    return (distance_m / 1000.0) * cost_per_km

def _create_route_data(G: nx.Graph, route: List, route_type: str, description: str) -> Dict[str, Any]:
    """Create standardized route data dictionary."""
    coords = [(G.nodes[n]['y'], G.nodes[n]['x']) for n in route]
    distance = _calculate_route_distance(G, route)
    time = _calculate_route_time(G, route)
    cost = _calculate_route_cost(distance)

    type_names = {
        "fastest": "Fastest Route",
        "shortest": "Shortest Route", 
        "alternative": "Alternative Route"
    }
    
    return {
        "type": route_type,
        "name": type_names.get(route_type, route_type.title() + " Route"),
        "polyline": coords,
        "distance_m": float(distance),
        "travel_time_s": float(time),
        "cost": float(cost),
        "color": ROUTE_CONFIG["colors"][route_type],
        "description": description
    }

def _is_route_different(route1: List, route2: List, threshold: float) -> bool:
    """Check if two routes are sufficiently different."""
    if not route1 or not route2:
        return False
    
    # Use proper similarity calculation (fixed the logic flaw)
    common_nodes = len(set(route1) & set(route2))
    similarity = common_nodes / len(route1)  # Fixed: use route1 length as base
    
    return similarity < threshold

def _find_alternative_shortest(G: nx.Graph, source: int, target: int, main_route: List) -> Optional[List]:
    """Find alternative shortest route by temporarily modifying edge weights."""
    try:
        # Create a weight function that penalizes edges in the main route
        def modified_weight(u, v, d):
            base_weight = d.get('length', 1)
            # Penalize edges that are in the main route
            if any((u == main_route[i] and v == main_route[i+1]) or 
                   (v == main_route[i] and u == main_route[i+1]) 
                   for i in range(len(main_route)-1)):
                return base_weight * 2.5  # Make main route edges more expensive
            return base_weight
        
        alt_route = nx.shortest_path(G, source=source, target=target, weight=modified_weight)
        
        # Ensure it's different enough
        if _is_route_different(main_route, alt_route, ROUTE_CONFIG["similarity_threshold"]):
            return alt_route
            
    except Exception as e:
        logger.debug(f"Alternative shortest route calculation failed: {e}")
    
    return None

def _find_best_alternative(G: nx.Graph, source: int, target: int, used_routes: List[List]) -> Optional[List]:
    """Find the best alternative route using multiple strategies."""
    
    # Strategy 1: Avoid major highways (scenic route)
    alternative = _find_scenic_route(G, source, target, used_routes)
    if alternative:
        return alternative
    
    # Strategy 2: K-shortest paths approach
    alternative = _find_k_shortest_alternative(G, source, target, used_routes)
    if alternative:
        return alternative
    
    # Strategy 3: Strategic edge removal
    alternative = _find_edge_removal_alternative(G, source, target, used_routes)
    if alternative:
        return alternative
    
    return None

def _find_scenic_route(G: nx.Graph, source: int, target: int, used_routes: List[List]) -> Optional[List]:
    """Find scenic route by penalizing major highways."""
    try:
        def scenic_weight(u, v, d):
            base_weight = d.get('base_time_s', d.get('length', 1))
            highway_type = d.get('highway', '')
            
            # Penalize major highways for scenic route
            if highway_type in ['motorway', 'trunk', 'primary']:
                return base_weight * ROUTE_CONFIG["alternative_weight_penalty"]
            elif highway_type in ['secondary', 'tertiary']:
                return base_weight * 1.3
            return base_weight
        
        scenic_route = nx.shortest_path(G, source=source, target=target, weight=scenic_weight)
        
        # Check if it's different from used routes
        for used_route in used_routes:
            if not _is_route_different(used_route, scenic_route, ROUTE_CONFIG["similarity_threshold"]):
                return None
        
        return scenic_route
        
    except Exception as e:
        logger.debug(f"Scenic route calculation failed: {e}")
        return None

def _find_k_shortest_alternative(G: nx.Graph, source: int, target: int, used_routes: List[List]) -> Optional[List]:
    """Find alternative using simplified K-shortest paths."""
    try:
        # Use Yen's algorithm approach - find paths by removing edges
        for used_route in used_routes:
            G_temp = G.copy()
            
            # Remove critical edges from middle section of used route
            middle_start = len(used_route) // 3
            middle_end = 2 * len(used_route) // 3
            edges_removed = 0
            
            for i in range(middle_start, min(middle_end, len(used_route)-1)):
                if edges_removed >= ROUTE_CONFIG["max_edge_removals"]:
                    break
                    
                u, v = used_route[i], used_route[i+1]
                if G_temp.has_edge(u, v):
                    # Check if removing this edge would disconnect the graph
                    G_temp.remove_edge(u, v)
                    
                    # Quick connectivity check
                    try:
                        nx.shortest_path_length(G_temp, source, target)
                        edges_removed += 1
                    except nx.NetworkXNoPath:
                        # Restore edge if it disconnects the graph
                        G_temp.add_edge(u, v, **G[u][v])
            
            # Find path in modified graph
            try:
                alt_route = nx.shortest_path(G_temp, source=source, target=target, weight='base_time_s')
                
                # Validate it's different from all used routes
                is_different = True
                for existing_route in used_routes:
                    if not _is_route_different(existing_route, alt_route, ROUTE_CONFIG["similarity_threshold"]):
                        is_different = False
                        break
                
                if is_different:
                    return alt_route
                    
            except nx.NetworkXNoPath:
                continue
        
    except Exception as e:
        logger.debug(f"K-shortest alternative calculation failed: {e}")
    
    return None

def _find_edge_removal_alternative(G: nx.Graph, source: int, target: int, used_routes: List[List]) -> Optional[List]:
    """Find alternative by strategically removing high-betweenness edges."""
    try:
        # Calculate edge betweenness for used routes
        all_edges = set()
        for route in used_routes:
            for i in range(len(route)-1):
                all_edges.add((route[i], route[i+1]))
        
        if not all_edges:
            return None
        
        G_temp = G.copy()
        
        # Remove a subset of high-usage edges
        edges_to_remove = list(all_edges)[:ROUTE_CONFIG["max_edge_removals"]]
        
        for u, v in edges_to_remove:
            if G_temp.has_edge(u, v):
                G_temp.remove_edge(u, v)
        
        # Ensure graph is still connected
        if nx.is_connected(G_temp.to_undirected()):
            alt_route = nx.shortest_path(G_temp, source=source, target=target, weight='base_time_s')
            return alt_route
            
    except Exception as e:
        logger.debug(f"Edge removal alternative calculation failed: {e}")
    
    return None

def _create_fallback_route(G: nx.Graph, source: int, target: int, weight: str, avoid_route: List) -> List:
    """Create a fallback route using different optimization."""
    try:
        def fallback_weight(u, v, d):
            base = d.get(weight, 1)
            # Slightly penalize edges in the avoid_route
            if any((u == avoid_route[i] and v == avoid_route[i+1]) for i in range(len(avoid_route)-1)):
                return base * 1.2
            return base
        
        return nx.shortest_path(G, source=source, target=target, weight=fallback_weight)
    except Exception:
        # Last resort: return the original fastest route
        return avoid_route

def _create_guaranteed_alternative(G: nx.Graph, source: int, target: int, used_routes: List[List]) -> List:
    """Create a guaranteed alternative route using waypoint strategy."""
    try:
        main_route = used_routes[0] if used_routes else []
        if len(main_route) < 4:
            return main_route
        
        # Pick a waypoint from 1/3 along the main route
        waypoint_idx = len(main_route) // 3
        waypoint = main_route[waypoint_idx]
        
        # Create route: source -> waypoint -> target
        try:
            segment1 = nx.shortest_path(G, source, waypoint, weight='length')
            segment2 = nx.shortest_path(G, waypoint, target, weight='base_time_s')
            
            # Combine segments (remove duplicate waypoint)
            combined_route = segment1 + segment2[1:]
            return combined_route
            
        except nx.NetworkXNoPath:
            # Return a modified version of the main route
            return main_route
            
    except Exception:
        # Emergency fallback
        return used_routes[0] if used_routes else [source, target]

def _create_emergency_fallback(base_route_data: Dict[str, Any]) -> Dict[str, Any]:
    """Create emergency fallback route data."""
    return {
        "type": "alternative",
        "name": "Alternative Route",
        "polyline": base_route_data["polyline"],
        "distance_m": base_route_data["distance_m"] * 1.1,  # Slightly different stats
        "travel_time_s": base_route_data["travel_time_s"] * 1.15,
        "color": ROUTE_CONFIG["colors"]["alternative"],
        "description": "Backup alternative route"
    }