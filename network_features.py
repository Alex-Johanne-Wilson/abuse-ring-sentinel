"""
Point-in-Time Network Feature Engineering Module.
AI-powered Abuse-Ring Sentinel — Razorpay Buildathon

Extracts 25 interpretable network, neighborhood, velocity, funnel, multi-hop,
and temporal coordination features strictly point-in-time.
CRITICAL RULE: Zero ground-truth labels (is_fraud, ring_id, archetype) used.
CRITICAL RULE: Zero future-transaction leakage (strictly streaming chronological updates).
"""

from typing import Dict, List, Set, Tuple, Any
import numpy as np
import pandas as pd


NETWORK_FEATURE_COLUMNS: List[str] = [
    # 1. Device Sharing & Velocity (5)
    "net_device_unique_users_hist",
    "net_device_txn_count_hist",
    "net_device_txn_velocity_1h",
    "net_device_txn_velocity_24h",
    "net_device_unique_users_1h",
    
    # 2. IP Sharing & Velocity (5)
    "net_ip_unique_users_hist",
    "net_ip_txn_count_hist",
    "net_ip_txn_velocity_1h",
    "net_ip_txn_velocity_24h",
    "net_ip_unique_users_1h",
    
    # 3. Beneficiary Inflow & Funnel Concentration (4)
    "net_beneficiary_unique_payers_hist",
    "net_beneficiary_txn_count_hist",
    "net_beneficiary_unique_payers_24h",
    "net_beneficiary_inflow_sum_24h",
    
    # 4. User 1-Hop Neighborhood & Peer Infrastructure Sharing (5)
    "net_user_shared_device_peers",
    "net_user_shared_ip_peers",
    "net_user_shared_beneficiary_peers",
    "net_user_total_direct_peers",
    "net_user_shared_infra_ratio",
    
    # 5. Multi-Hop Neighborhood Expansion (2)
    "net_user_2hop_reachable_users",
    "net_user_max_subgraph_degree",
    
    # 6. Prior Risk Exposure in Neighborhood (2)
    "net_neighbor_max_prior_risk",
    "net_neighbor_high_prior_risk_count",
    
    # 7. Temporal Coordination & Cluster Burst (2)
    "net_cluster_txn_velocity_15m",
    "net_cluster_txn_velocity_1h"
]


def extract_network_features_streaming(df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Extracts 25 network features strictly point-in-time in streaming order.
    Ensures zero future leakage and zero label usage.
    """
    print(f"Extracting point-in-time network features for {len(df):,} transactions...")
    df = df.copy()
    
    # Ensure strict chronological sorting
    if "dt" not in df.columns:
        df["dt"] = pd.to_datetime(df["timestamp"])
    df = df.sort_values("dt").reset_index(drop=True)
    
    timestamps_sec = (df["dt"].astype("int64") // 10**9).values
    
    # State Trackers (Point-in-Time Streaming State)
    # device -> list of (timestamp_sec, user_id, amount)
    device_history: Dict[str, List[Tuple[int, str, float]]] = {}
    device_users_all: Dict[str, Set[str]] = {}
    
    # ip -> list of (timestamp_sec, user_id, amount)
    ip_history: Dict[str, List[Tuple[int, str, float]]] = {}
    ip_users_all: Dict[str, Set[str]] = {}
    
    # beneficiary -> list of (timestamp_sec, payer_user_id, amount)
    beneficiary_history: Dict[str, List[Tuple[int, str, float]]] = {}
    beneficiary_payers_all: Dict[str, Set[str]] = {}
    
    # user -> sets of used devices, ips, beneficiaries
    user_devices: Dict[str, Set[str]] = {}
    user_ips: Dict[str, Set[str]] = {}
    user_beneficiaries: Dict[str, Set[str]] = {}
    
    # user baseline prior risk lookup (known at registration / history)
    user_prior_risk: Dict[str, float] = {}
    
    # Storage for computed features
    feature_rows = []
    
    # Pre-populate user prior risks from historical metadata
    for _, row in df[["user_id", "user_risk_score_prior"]].drop_duplicates("user_id").iterrows():
        user_prior_risk[row["user_id"]] = float(row["user_risk_score_prior"])
        
    # Process transactions in strict temporal sequence
    for i in range(len(df)):
        t_now = timestamps_sec[i]
        u_id = df.at[i, "user_id"]
        d_id = df.at[i, "device_id"]
        ip = df.at[i, "ip_address"]
        b_id = str(df.at[i, "beneficiary_id"]) if pd.notna(df.at[i, "beneficiary_id"]) and str(df.at[i, "beneficiary_id"]).strip() else ""
        amt = float(df.at[i, "amount"])
        
        # -------------------------------------------------------------
        # 1. Device Features (Point-in-time)
        # -------------------------------------------------------------
        d_hist = device_history.get(d_id, [])
        d_users = device_users_all.get(d_id, set())
        
        # Historical users who previously used this device (plus current user)
        dev_users_hist = len(d_users | {u_id})
        dev_txn_hist = len(d_hist)
        
        # 1h and 24h windows on this device
        d_txns_1h = [(t, u, a) for (t, u, a) in d_hist if t_now - t <= 3600]
        d_txns_24h = [(t, u, a) for (t, u, a) in d_hist if t_now - t <= 86400]
        
        dev_vel_1h = len(d_txns_1h)
        dev_vel_24h = len(d_txns_24h)
        dev_unique_users_1h = len(set(u for (t, u, a) in d_txns_1h) | {u_id})
        
        # -------------------------------------------------------------
        # 2. IP Features (Point-in-time)
        # -------------------------------------------------------------
        ip_hist = ip_history.get(ip, [])
        ip_users = ip_users_all.get(ip, set())
        
        ip_users_hist = len(ip_users | {u_id})
        ip_txn_hist = len(ip_hist)
        
        ip_txns_1h = [(t, u, a) for (t, u, a) in ip_hist if t_now - t <= 3600]
        ip_txns_24h = [(t, u, a) for (t, u, a) in ip_hist if t_now - t <= 86400]
        
        ip_vel_1h = len(ip_txns_1h)
        ip_vel_24h = len(ip_txns_24h)
        ip_unique_users_1h = len(set(u for (t, u, a) in ip_txns_1h) | {u_id})
        
        # -------------------------------------------------------------
        # 3. Beneficiary Inflow & Funnel Features (Point-in-time)
        # -------------------------------------------------------------
        if b_id:
            b_hist = beneficiary_history.get(b_id, [])
            b_payers = beneficiary_payers_all.get(b_id, set())
            
            ben_payers_hist = len(b_payers | {u_id})
            ben_txn_hist = len(b_hist)
            
            b_txns_24h = [(t, u, a) for (t, u, a) in b_hist if t_now - t <= 86400]
            ben_payers_24h = len(set(u for (t, u, a) in b_txns_24h) | {u_id})
            ben_inflow_24h = sum(a for (t, u, a) in b_txns_24h) + amt
        else:
            ben_payers_hist = 0
            ben_txn_hist = 0
            ben_payers_24h = 0
            ben_inflow_24h = 0.0
            
        # -------------------------------------------------------------
        # 4. User 1-Hop Neighborhood & Peer Infrastructure Sharing
        # -------------------------------------------------------------
        u_devs = user_devices.get(u_id, set()) | {d_id}
        u_ips = user_ips.get(u_id, set()) | {ip}
        u_bens = user_beneficiaries.get(u_id, set()) | ({b_id} if b_id else set())
        
        # Find all peers sharing any device with u_id
        shared_dev_peers: Set[str] = set()
        for dev in u_devs:
            shared_dev_peers.update(device_users_all.get(dev, set()))
        shared_dev_peers.discard(u_id)
        
        # Find all peers sharing any IP with u_id
        shared_ip_peers: Set[str] = set()
        for i_addr in u_ips:
            shared_ip_peers.update(ip_users_all.get(i_addr, set()))
        shared_ip_peers.discard(u_id)
        
        # Find all peers who paid the same beneficiary
        shared_ben_peers: Set[str] = set()
        for ben in u_bens:
            shared_ben_peers.update(beneficiary_payers_all.get(ben, set()))
        shared_ben_peers.discard(u_id)
        
        all_direct_peers = shared_dev_peers | shared_ip_peers | shared_ben_peers
        
        total_entities_used = len(u_devs) + len(u_ips) + len(u_bens)
        shared_entities_count = (
            sum(1 for dev in u_devs if len(device_users_all.get(dev, set())) > 1) +
            sum(1 for i_addr in u_ips if len(ip_users_all.get(i_addr, set())) > 1) +
            sum(1 for ben in u_bens if len(beneficiary_payers_all.get(ben, set())) > 1)
        )
        shared_infra_ratio = (shared_entities_count / total_entities_used) if total_entities_used > 0 else 0.0
        
        # -------------------------------------------------------------
        # 5. Multi-Hop Neighborhood Expansion (2-Hop reachable users)
        # -------------------------------------------------------------
        two_hop_users: Set[str] = set()
        for peer in all_direct_peers:
            for p_dev in user_devices.get(peer, set()):
                two_hop_users.update(device_users_all.get(p_dev, set()))
            for p_ip in user_ips.get(peer, set()):
                two_hop_users.update(ip_users_all.get(p_ip, set()))
            for p_ben in user_beneficiaries.get(peer, set()):
                two_hop_users.update(beneficiary_payers_all.get(p_ben, set()))
        two_hop_users.discard(u_id)
        
        max_entity_degree = max([dev_users_hist, ip_users_hist, ben_payers_hist])
        
        # -------------------------------------------------------------
        # 6. Prior Risk Exposure in Neighborhood (Historical Baselines Only)
        # -------------------------------------------------------------
        if all_direct_peers:
            peer_risks = [user_prior_risk.get(p, 0.0) for p in all_direct_peers]
            max_neighbor_prior_risk = float(max(peer_risks))
            high_risk_neighbors_count = sum(1 for r in peer_risks if r >= 50.0)
        else:
            max_neighbor_prior_risk = 0.0
            high_risk_neighbors_count = 0
            
        # -------------------------------------------------------------
        # 7. Temporal Coordination & Cluster Bursts (Past 15m & 1h)
        # -------------------------------------------------------------
        # Count all transactions across any user on this device or IP
        cluster_txns_15m = sum(1 for (t, u, a) in d_hist if t_now - t <= 900) + \
                           sum(1 for (t, u, a) in ip_hist if t_now - t <= 900 and u != u_id)
        cluster_txns_1h = dev_vel_1h + sum(1 for (t, u, a) in ip_txns_1h if u != u_id)
        
        # Compile record
        feature_rows.append({
            # 1. Device Features
            "net_device_unique_users_hist": dev_users_hist,
            "net_device_txn_count_hist": dev_txn_hist,
            "net_device_txn_velocity_1h": dev_vel_1h,
            "net_device_txn_velocity_24h": dev_vel_24h,
            "net_device_unique_users_1h": dev_unique_users_1h,
            
            # 2. IP Features
            "net_ip_unique_users_hist": ip_users_hist,
            "net_ip_txn_count_hist": ip_txn_hist,
            "net_ip_txn_velocity_1h": ip_vel_1h,
            "net_ip_txn_velocity_24h": ip_vel_24h,
            "net_ip_unique_users_1h": ip_unique_users_1h,
            
            # 3. Beneficiary Inflow Features
            "net_beneficiary_unique_payers_hist": ben_payers_hist,
            "net_beneficiary_txn_count_hist": ben_txn_hist,
            "net_beneficiary_unique_payers_24h": ben_payers_24h,
            "net_beneficiary_inflow_sum_24h": ben_inflow_24h,
            
            # 4. User 1-Hop Neighborhood
            "net_user_shared_device_peers": len(shared_dev_peers),
            "net_user_shared_ip_peers": len(shared_ip_peers),
            "net_user_shared_beneficiary_peers": len(shared_ben_peers),
            "net_user_total_direct_peers": len(all_direct_peers),
            "net_user_shared_infra_ratio": shared_infra_ratio,
            
            # 5. Multi-Hop Neighborhood
            "net_user_2hop_reachable_users": len(two_hop_users),
            "net_user_max_subgraph_degree": max_entity_degree,
            
            # 6. Prior Risk Exposure
            "net_neighbor_max_prior_risk": max_neighbor_prior_risk,
            "net_neighbor_high_prior_risk_count": high_risk_neighbors_count,
            
            # 7. Cluster Coordination & Burst
            "net_cluster_txn_velocity_15m": cluster_txns_15m,
            "net_cluster_txn_velocity_1h": cluster_txns_1h
        })
        
        # -------------------------------------------------------------
        # Post-scoring State Update (Stream advancement)
        # -------------------------------------------------------------
        if d_id not in device_history:
            device_history[d_id] = []
            device_users_all[d_id] = set()
        device_history[d_id].append((t_now, u_id, amt))
        device_users_all[d_id].add(u_id)
        
        if ip not in ip_history:
            ip_history[ip] = []
            ip_users_all[ip] = set()
        ip_history[ip].append((t_now, u_id, amt))
        ip_users_all[ip].add(u_id)
        
        if b_id:
            if b_id not in beneficiary_history:
                beneficiary_history[b_id] = []
                beneficiary_payers_all[b_id] = set()
            beneficiary_history[b_id].append((t_now, u_id, amt))
            beneficiary_payers_all[b_id].add(u_id)
            
        if u_id not in user_devices:
            user_devices[u_id] = set()
            user_ips[u_id] = set()
            user_beneficiaries[u_id] = set()
            
        user_devices[u_id].add(d_id)
        user_ips[u_id].add(ip)
        if b_id:
            user_beneficiaries[u_id].add(b_id)
            
    net_feature_df = pd.DataFrame(feature_rows)[NETWORK_FEATURE_COLUMNS]
    enriched_df = pd.concat([df, net_feature_df], axis=1)
    print(f"Extracted {len(NETWORK_FEATURE_COLUMNS)} network features successfully.")
    return net_feature_df, enriched_df
