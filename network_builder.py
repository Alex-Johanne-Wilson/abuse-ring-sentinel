"""
Network Builder Module for AI-powered Abuse-Ring Sentinel.
AI-powered Abuse-Ring Sentinel — Razorpay Buildathon

Constructs heterogeneous payment graph and projected user-user graph using NetworkX.
Provides entity relationship modeling, connected component analysis, and subgraph extraction.
"""

from typing import Dict, List, Set, Tuple, Any, Optional
import networkx as nx
import pandas as pd
import numpy as np


class PaymentNetworkBuilder:
    def __init__(self):
        # Heterogeneous graph containing User, Device, IP, Beneficiary, Merchant nodes
        self.hetero_graph: nx.Graph = nx.Graph()
        
        # Projected User-to-User graph (direct user connections via shared infrastructure)
        self.user_graph: nx.Graph = nx.Graph()
        
        # Fast lookup caches
        self.user_devices: Dict[str, Set[str]] = {}
        self.user_ips: Dict[str, Set[str]] = {}
        self.user_beneficiaries: Dict[str, Set[str]] = {}
        self.user_merchants: Dict[str, Set[str]] = {}
        
        self.device_users: Dict[str, Set[str]] = {}
        self.ip_users: Dict[str, Set[str]] = {}
        self.beneficiary_users: Dict[str, Set[str]] = {}

    def build_from_dataframe(self, df: pd.DataFrame) -> nx.Graph:
        """
        Populates the heterogeneous and projected graphs from a transaction DataFrame.
        """
        print(f"Building payment graph from {len(df):,} transactions...")
        self.hetero_graph.clear()
        self.user_graph.clear()
        
        self.user_devices.clear()
        self.user_ips.clear()
        self.user_beneficiaries.clear()
        self.user_merchants.clear()
        self.device_users.clear()
        self.ip_users.clear()
        self.beneficiary_users.clear()
        
        # Iterate over records to add nodes and edges
        for _, row in df.iterrows():
            u_id = row["user_id"]
            d_id = row["device_id"]
            ip = row["ip_address"]
            b_id = str(row["beneficiary_id"]) if pd.notna(row["beneficiary_id"]) and str(row["beneficiary_id"]).strip() else ""
            m_id = str(row["merchant_id"]) if pd.notna(row["merchant_id"]) and str(row["merchant_id"]).strip() else ""
            
            t_id = row["transaction_id"]
            amt = float(row["amount"])
            ts = str(row["timestamp"])
            prior_risk = float(row["user_risk_score_prior"]) if "user_risk_score_prior" in row else 0.0
            
            u_node = f"u:{u_id}"
            d_node = f"d:{d_id}"
            ip_node = f"ip:{ip}"
            
            # Add User Node
            if not self.hetero_graph.has_node(u_node):
                self.hetero_graph.add_node(
                    u_node, 
                    node_type="user", 
                    entity_id=u_id, 
                    prior_risk=prior_risk
                )
                self.user_graph.add_node(u_id, prior_risk=prior_risk)
                self.user_devices[u_id] = set()
                self.user_ips[u_id] = set()
                self.user_beneficiaries[u_id] = set()
                self.user_merchants[u_id] = set()
                
            # Add Device Node & Edge
            if not self.hetero_graph.has_node(d_node):
                self.hetero_graph.add_node(d_node, node_type="device", entity_id=d_id)
                self.device_users[d_id] = set()
                
            self._add_or_update_edge(u_node, d_node, "USES_DEVICE", t_id, amt, ts)
            self.user_devices[u_id].add(d_id)
            self.device_users[d_id].add(u_id)
            
            # Add IP Node & Edge
            if not self.hetero_graph.has_node(ip_node):
                self.hetero_graph.add_node(ip_node, node_type="ip", entity_id=ip)
                self.ip_users[ip] = set()
                
            self._add_or_update_edge(u_node, ip_node, "USES_IP", t_id, amt, ts)
            self.user_ips[u_id].add(ip)
            self.ip_users[ip].add(u_id)
            
            # Add Beneficiary Node & Edge (if P2P)
            if b_id:
                b_node = f"b:{b_id}"
                if not self.hetero_graph.has_node(b_node):
                    self.hetero_graph.add_node(b_node, node_type="beneficiary", entity_id=b_id)
                    self.beneficiary_users[b_id] = set()
                self._add_or_update_edge(u_node, b_node, "PAYS_BENEFICIARY", t_id, amt, ts)
                self.user_beneficiaries[u_id].add(b_id)
                self.beneficiary_users[b_id].add(u_id)
                
            # Add Merchant Node & Edge (if Merchant purchase)
            if m_id:
                m_node = f"m:{m_id}"
                if not self.hetero_graph.has_node(m_node):
                    self.hetero_graph.add_node(m_node, node_type="merchant", entity_id=m_id)
                self._add_or_update_edge(u_node, m_node, "PAYS_MERCHANT", t_id, amt, ts)
                self.user_merchants[u_id].add(m_id)
                
        # Build Projected User Graph
        self._build_projected_user_graph()
        print(f"Graph construction completed:")
        print(f"  * Heterogeneous Graph: {self.hetero_graph.number_of_nodes():,} nodes, {self.hetero_graph.number_of_edges():,} edges")
        print(f"  * Projected User Graph: {self.user_graph.number_of_nodes():,} user nodes, {self.user_graph.number_of_edges():,} peer edges")
        return self.hetero_graph

    def _add_or_update_edge(self, u: str, v: str, edge_type: str, txn_id: str, amount: float, timestamp: str):
        if self.hetero_graph.has_edge(u, v):
            edge_data = self.hetero_graph[u][v]
            edge_data["weight"] += 1
            edge_data["total_amount"] += amount
            edge_data["last_seen"] = timestamp
            edge_data["txn_count"] += 1
        else:
            self.hetero_graph.add_edge(
                u, v,
                edge_type=edge_type,
                weight=1,
                total_amount=amount,
                first_seen=timestamp,
                last_seen=timestamp,
                txn_count=1
            )

    def _build_projected_user_graph(self):
        """
        Projects shared entity linkages into weighted direct edges between users:
        - Shared Device link: weight = 3.0 (high specificity)
        - Shared IP link: weight = 1.0 (moderate specificity)
        - Shared Beneficiary link: weight = 2.5 (strong funnel link)
        """
        # Shared Device edges
        for dev, users in self.device_users.items():
            if len(users) > 1:
                user_list = list(users)
                for i in range(len(user_list)):
                    for j in range(i + 1, len(user_list)):
                        u1, u2 = user_list[i], user_list[j]
                        self._add_user_graph_edge(u1, u2, "shared_device", dev, weight=3.0)
                        
        # Shared IP edges
        for ip, users in self.ip_users.items():
            if len(users) > 1:
                user_list = list(users)
                for i in range(len(user_list)):
                    for j in range(i + 1, len(user_list)):
                        u1, u2 = user_list[i], user_list[j]
                        self._add_user_graph_edge(u1, u2, "shared_ip", ip, weight=1.0)
                        
        # Shared Beneficiary edges
        for ben, users in self.beneficiary_users.items():
            if len(users) > 1:
                user_list = list(users)
                for i in range(len(user_list)):
                    for j in range(i + 1, len(user_list)):
                        u1, u2 = user_list[i], user_list[j]
                        self._add_user_graph_edge(u1, u2, "shared_beneficiary", ben, weight=2.5)

    def _add_user_graph_edge(self, u1: str, u2: str, link_type: str, entity_val: str, weight: float):
        if self.user_graph.has_edge(u1, u2):
            edge_data = self.user_graph[u1][u2]
            edge_data["weight"] += weight
            edge_data["shared_types"].add(link_type)
            edge_data["shared_entities"].append(f"{link_type}:{entity_val}")
        else:
            self.user_graph.add_edge(
                u1, u2,
                weight=weight,
                shared_types={link_type},
                shared_entities=[f"{link_type}:{entity_val}"]
            )

    def get_network_statistics(self) -> Dict[str, Any]:
        """Calculates comprehensive graph metrics."""
        node_types = {}
        for n, d in self.hetero_graph.nodes(data=True):
            nt = d.get("node_type", "unknown")
            node_types[nt] = node_types.get(nt, 0) + 1
            
        edge_types = {}
        for u, v, d in self.hetero_graph.edges(data=True):
            et = d.get("edge_type", "unknown")
            edge_types[et] = edge_types.get(et, 0) + 1
            
        # Connected components in User-User graph
        user_components = list(nx.connected_components(self.user_graph))
        comp_sizes = [len(c) for c in user_components]
        isolated_users = sum(1 for s in comp_sizes if s == 1)
        connected_clusters = [s for s in comp_sizes if s > 1]
        
        return {
            "hetero_node_counts": node_types,
            "hetero_edge_counts": edge_types,
            "total_hetero_nodes": self.hetero_graph.number_of_nodes(),
            "total_hetero_edges": self.hetero_graph.number_of_edges(),
            "total_users_in_user_graph": self.user_graph.number_of_nodes(),
            "total_user_edges": self.user_graph.number_of_edges(),
            "num_user_components": len(user_components),
            "num_isolated_users": isolated_users,
            "num_connected_clusters": len(connected_clusters),
            "max_cluster_size": max(comp_sizes) if comp_sizes else 0,
            "mean_cluster_size": float(np.mean(connected_clusters)) if connected_clusters else 0.0
        }

    def extract_subgraph_for_user(self, user_id: str, max_hops: int = 2) -> Dict[str, Any]:
        """
        Extracts a localized ego-subgraph around a user for visualization and evidence explanation.
        """
        u_node = f"u:{user_id}"
        if not self.hetero_graph.has_node(u_node):
            return {"nodes": [], "edges": [], "error": f"User {user_id} not found in graph."}
            
        ego_nodes = nx.single_source_shortest_path_length(self.hetero_graph, u_node, cutoff=max_hops).keys()
        sub = self.hetero_graph.subgraph(ego_nodes)
        
        nodes_list = []
        for n, d in sub.nodes(data=True):
            nodes_list.append({
                "id": n,
                "type": d.get("node_type", "unknown"),
                "label": d.get("entity_id", n),
                "prior_risk": d.get("prior_risk", 0.0)
            })
            
        edges_list = []
        for u, v, d in sub.edges(data=True):
            edges_list.append({
                "source": u,
                "target": v,
                "type": d.get("edge_type", "RELATED"),
                "txn_count": d.get("txn_count", 1),
                "total_amount": d.get("total_amount", 0.0)
            })
            
        return {
            "user_id": user_id,
            "num_nodes": len(nodes_list),
            "num_edges": len(edges_list),
            "nodes": nodes_list,
            "edges": edges_list
        }
