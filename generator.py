"""
Synthetic Payment Data Generator for AI-powered Abuse-Ring Sentinel.
Generates realistic transactional payment data with ground truth labels
for legitimate baseline behavior, benign look-alike networks, individual fraud,
and 6 coordinated fraud ring archetypes.
"""

import math
import random
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any
import numpy as np
import pandas as pd

import config


class SyntheticDataGenerator:
    def __init__(self, seed: int = config.DEFAULT_RANDOM_SEED):
        self.seed = seed
        self.rng = np.random.default_rng(seed)
        random.seed(seed)
        
        # Entity pools
        self.users: Dict[str, Dict[str, Any]] = {}
        self.devices: List[str] = []
        self.ips: List[str] = []
        self.beneficiaries: List[str] = []
        self.merchants: List[str] = []
        
        # Global counter state (for non-leaking IDs)
        self._user_counter = 0
        self._device_counter = 0
        self._ip_counter = 0
        self._beneficiary_counter = 0
        self._merchant_counter = 0
        self._ring_counter = 0
        self._lookalike_counter = 0
        
        # Start date
        self.start_dt = datetime.strptime(config.START_DATE, "%Y-%m-%d %H:%M:%S")
        self.total_days = config.DEFAULT_NUM_DAYS
        
        # Output storage
        self.transactions: List[Dict[str, Any]] = []

    # -------------------------------------------------------------------------
    # ID Generation Helpers (Strictly Uniform & Non-Leaking)
    # -------------------------------------------------------------------------
    def _get_next_user_id(self) -> str:
        self._user_counter += 1
        return f"USR_{self._user_counter:06d}"

    def _get_next_device_id(self) -> str:
        self._device_counter += 1
        return f"DEV_{self._device_counter:06d}"

    def _get_next_beneficiary_id(self) -> str:
        self._beneficiary_counter += 1
        return f"BEN_{self._beneficiary_counter:06d}"

    def _get_next_merchant_id(self) -> str:
        self._merchant_counter += 1
        return f"MERCH_{self._merchant_counter:05d}"

    def _generate_ip_address(self) -> str:
        prefix = random.choice(config.ISP_IP_PREFIXES)
        octet3 = random.randint(1, 254)
        octet4 = random.randint(1, 254)
        return f"{prefix}{octet3}.{octet4}"

    def _get_next_ring_id(self) -> str:
        self._ring_counter += 1
        return f"ring_{self._ring_counter:04d}"

    def _get_next_network_group_id(self) -> str:
        self._lookalike_counter += 1
        return f"net_group_{self._lookalike_counter:04d}"

    # -------------------------------------------------------------------------
    # Entity Pool Initialization
    # -------------------------------------------------------------------------
    def initialize_pools(self, num_users: int = config.DEFAULT_NUM_USERS, 
                         num_merchants: int = config.DEFAULT_NUM_MERCHANTS):
        """Initializes global pool of devices, IPs, beneficiaries, and merchants."""
        num_devices = int(num_users * 1.25)
        num_beneficiaries = int(num_users * 0.7)
        
        for _ in range(num_devices):
            self.devices.append(self._get_next_device_id())
            
        for _ in range(num_beneficiaries):
            self.beneficiaries.append(self._get_next_beneficiary_id())
            
        for _ in range(num_merchants):
            self.merchants.append(self._get_next_merchant_id())

    def _create_user(self, 
                     is_mule: bool = False, 
                     account_age_days: Optional[int] = None,
                     prior_risk: Optional[float] = None,
                     primary_device: Optional[str] = None,
                     home_ip: Optional[str] = None,
                     home_location: Optional[str] = None) -> str:
        """Creates a single user profile with baseline behavioral features."""
        user_id = self._get_next_user_id()
        
        if home_location is None:
            home_location = self.rng.choice(config.LOCATIONS, p=config.LOCATION_WEIGHTS)
            
        if primary_device is None:
            primary_device = random.choice(self.devices)
            
        if home_ip is None:
            home_ip = self._generate_ip_address()
            
        # Realistic secondary device for 25% of users (e.g. laptop or tablet)
        secondary_device = random.choice(self.devices) if self.rng.random() < 0.25 else None
        
        # Account age (days): Both legitimate users and mules span fresh signups to aged accounts
        if account_age_days is None:
            if is_mule:
                # Mules: 40% fresh (3-60 days), 60% seasoned/sleeper/compromised (60-800 days)
                account_age_days = int(self.rng.choice([
                    self.rng.integers(3, 60),
                    self.rng.integers(60, 800)
                ], p=[0.40, 0.60]))
            else:
                # Legitimate: 25% new users (3-60 days), 75% established (60-900 days)
                account_age_days = int(self.rng.choice([
                    self.rng.integers(3, 60),
                    self.rng.integers(60, 900)
                ], p=[0.25, 0.75]))
                
        # Historical average amount (log-normal distribution)
        avg_amount = float(np.round(self.rng.lognormal(mean=7.2, sigma=0.9), 2)) # median ~₹1300, range ₹100 - ₹35000
        avg_amount = max(100.0, min(avg_amount, 60000.0))
        
        # Historical transaction count baseline
        txn_count_baseline = int(max(1, (account_age_days / 8.0) * self.rng.uniform(0.6, 2.0)))
        
        # Prior risk score (0-100)
        if prior_risk is None:
            if is_mule:
                # Most mules appear clean until activated; some have prior dispute flags
                prior_risk = float(np.round(self.rng.choice([
                    self.rng.uniform(0, 15),      # Clean/sleeper mule
                    self.rng.uniform(15, 40),     # Moderate history
                    self.rng.uniform(50, 80)      # Known risky seed
                ], p=[0.75, 0.18, 0.07]), 1))
            else:
                # Legitimate users have low prior risk with occasional false-alarm chargebacks
                prior_risk = float(np.round(self.rng.choice([
                    self.rng.uniform(0, 12),
                    self.rng.uniform(12, 30),
                    self.rng.uniform(30, 50)
                ], p=[0.85, 0.12, 0.03]), 1))
                
        self.users[user_id] = {
            "user_id": user_id,
            "home_location": home_location,
            "primary_device": primary_device,
            "secondary_device": secondary_device,
            "home_ip": home_ip,
            "account_age_days": account_age_days,
            "user_avg_amount": avg_amount,
            "user_txn_count": txn_count_baseline,
            "user_risk_score_prior": prior_risk,
            "preferred_payment_methods": self.rng.choice(
                config.PAYMENT_METHODS, 
                size=2, 
                replace=False, 
                p=config.PAYMENT_METHOD_WEIGHTS
            ).tolist()
        }
        return user_id

    # -------------------------------------------------------------------------
    # Timestamp Sampling Utilities
    # -------------------------------------------------------------------------
    def _sample_timestamp(self, day_range: Optional[Tuple[int, int]] = None, 
                          hour_distribution: str = "diurnal") -> datetime:
        """Samples a realistic timestamp across the simulation period."""
        if day_range is None:
            day_offset = int(self.rng.integers(0, self.total_days))
        else:
            day_offset = int(self.rng.integers(day_range[0], max(day_range[0] + 1, day_range[1])))
            
        base_day = self.start_dt + timedelta(days=day_offset)
        
        if hour_distribution == "diurnal":
            # Normal human spending hours peak in afternoon/evening (10:00 to 22:00)
            hour_weights = np.array([
                0.005, 0.003, 0.002, 0.002, 0.003, 0.008,  # 00:00 - 05:59 (night)
                0.020, 0.035, 0.055, 0.065, 0.075, 0.075,  # 06:00 - 11:59 (morning)
                0.070, 0.065, 0.060, 0.065, 0.070, 0.080,  # 12:00 - 17:59 (afternoon)
                0.085, 0.090, 0.085, 0.060, 0.040, 0.020   # 18:00 - 23:59 (evening)
            ])
            hour_weights = hour_weights / hour_weights.sum()
            hour = int(self.rng.choice(range(24), p=hour_weights))
        elif hour_distribution == "night_heavy":
            # Night heavy pattern (e.g. for individual account takeover fraud)
            hour_weights = np.array([
                0.12, 0.15, 0.18, 0.15, 0.10, 0.05,
                0.02, 0.01, 0.01, 0.01, 0.01, 0.01,
                0.01, 0.01, 0.01, 0.01, 0.02, 0.02,
                0.02, 0.02, 0.02, 0.02, 0.03, 0.04
            ])
            hour_weights = hour_weights / hour_weights.sum()
            hour = int(self.rng.choice(range(24), p=hour_weights))
        elif hour_distribution == "business_hours":
            # Office / corporate hours (09:00 to 18:00)
            hour = int(self.rng.integers(9, 18))
        else:
            hour = int(self.rng.integers(0, 24))
            
        minute = int(self.rng.integers(0, 60))
        second = int(self.rng.integers(0, 60))
        
        return base_day.replace(hour=hour, minute=minute, second=second)

    # -------------------------------------------------------------------------
    # Scenario 1: Standard Legitimate Transactions
    # -------------------------------------------------------------------------
    def generate_standard_legitimate(self, num_transactions: int):
        """Generates standard legitimate transactions for independent users."""
        standard_user_ids = [
            self._create_user(is_mule=False) 
            for _ in range(int(config.DEFAULT_NUM_USERS * 0.70))
        ]
        
        for _ in range(num_transactions):
            u_id = random.choice(standard_user_ids)
            user = self.users[u_id]
            
            # Normal amount variation around user's historical average
            multiplier = self.rng.lognormal(mean=0.0, sigma=0.45)
            amount = float(np.round(max(15.0, user["user_avg_amount"] * multiplier), 2))
            
            # Occasional large legitimate purchase (e.g. flight, appliance, rent)
            if self.rng.random() < 0.03:
                amount = float(np.round(amount * self.rng.uniform(3.0, 8.0), 2))
                amount = min(amount, 95000.0)
                
            # Device & IP selection
            if user["secondary_device"] and self.rng.random() < 0.20:
                dev = user["secondary_device"]
            else:
                dev = user["primary_device"]
                
            if self.rng.random() < 0.15:
                ip = self._generate_ip_address()  # Mobile cellular network
            else:
                ip = user["home_ip"]
                
            # Location
            if self.rng.random() < 0.08:
                loc = self.rng.choice(config.LOCATIONS)  # Domestic travel
            else:
                loc = user["home_location"]
                
            # Payment method
            if self.rng.random() < 0.80:
                pm = random.choice(user["preferred_payment_methods"])
            else:
                pm = self.rng.choice(config.PAYMENT_METHODS, p=config.PAYMENT_METHOD_WEIGHTS)
                
            # Timestamp
            ts = self._sample_timestamp(hour_distribution="diurnal")
            
            # Target entity (either a merchant purchase or P2P transfer to beneficiary)
            if self.rng.random() < 0.75:
                merch = random.choice(self.merchants)
                ben = ""
            else:
                merch = ""
                ben = random.choice(self.beneficiaries)
                
            self.transactions.append({
                "transaction_id": "", # populated at final sort
                "timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
                "user_id": u_id,
                "merchant_id": merch,
                "amount": amount,
                "payment_method": pm,
                "device_id": dev,
                "ip_address": ip,
                "beneficiary_id": ben,
                "location": loc,
                "account_age_days": user["account_age_days"],
                "user_avg_amount": user["user_avg_amount"],
                "user_txn_count": user["user_txn_count"],
                "user_risk_score_prior": user["user_risk_score_prior"],
                "is_fraud": 0,
                "ring_id": "",
                "network_group_id": "",
                "network_group_type": "none",
                "archetype": config.ARCHETYPE_LEGIT_STANDARD
            })

    # -------------------------------------------------------------------------
    # Scenario 2: Legitimate Look-Alike Networks (Benign Clusters)
    # -------------------------------------------------------------------------
    def generate_legitimate_lookalikes(self):
        """
        Generates legitimate clusters sharing devices, IPs, or beneficiaries
        for innocent reasons (e.g., families, corporate offices, cyber cafes, utilities).
        """
        # 1. Family Sharing Device & IP
        for _ in range(config.NUM_LEGITIMATE_FAMILIES):
            group_id = self._get_next_network_group_id()
            shared_dev = random.choice(self.devices)
            shared_ip = self._generate_ip_address()
            family_loc = self.rng.choice(config.LOCATIONS, p=config.LOCATION_WEIGHTS)
            
            family_size = int(self.rng.integers(2, 5))
            family_users = [
                self._create_user(
                    is_mule=False,
                    primary_device=shared_dev,
                    home_ip=shared_ip,
                    home_location=family_loc
                )
                for _ in range(family_size)
            ]
            
            # Generate 8-20 transactions spread naturally across the 45 days
            num_txns = int(self.rng.integers(8, 22))
            for _ in range(num_txns):
                u_id = random.choice(family_users)
                user = self.users[u_id]
                ts = self._sample_timestamp(hour_distribution="diurnal")
                amount = float(np.round(user["user_avg_amount"] * self.rng.lognormal(0, 0.4), 2))
                
                # Normal household transactions: groceries, utilities, school fees
                is_p2p = self.rng.random() < 0.3
                merch = "" if is_p2p else random.choice(self.merchants)
                ben = random.choice(self.beneficiaries) if is_p2p else ""
                
                self.transactions.append({
                    "transaction_id": "",
                    "timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
                    "user_id": u_id,
                    "merchant_id": merch,
                    "amount": max(20.0, amount),
                    "payment_method": random.choice(user["preferred_payment_methods"]),
                    "device_id": shared_dev,
                    "ip_address": shared_ip,
                    "beneficiary_id": ben,
                    "location": family_loc,
                    "account_age_days": user["account_age_days"],
                    "user_avg_amount": user["user_avg_amount"],
                    "user_txn_count": user["user_txn_count"],
                    "user_risk_score_prior": user["user_risk_score_prior"],
                    "is_fraud": 0,
                    "ring_id": "",
                    "network_group_id": group_id,
                    "network_group_type": config.LOOKALIKE_FAMILY,
                    "archetype": config.ARCHETYPE_LEGIT_LOOKALIKE
                })
                
        # 2. Corporate Office Shared IP
        for _ in range(config.NUM_LEGITIMATE_OFFICES):
            group_id = self._get_next_network_group_id()
            shared_office_ip = self._generate_ip_address()
            office_loc = self.rng.choice(["Bengaluru", "Mumbai", "Delhi NCR", "Hyderabad", "Pune"])
            
            office_size = int(self.rng.integers(12, 28))
            office_users = [
                self._create_user(
                    is_mule=False,
                    home_ip=shared_office_ip,
                    home_location=office_loc
                )
                for _ in range(office_size)
            ]
            
            # Each employee transacts during weekday working hours (e.g. food delivery, cab booking)
            for u_id in office_users:
                user = self.users[u_id]
                for _ in range(int(self.rng.integers(2, 6))):
                    ts = self._sample_timestamp(hour_distribution="business_hours")
                    # ensure weekday Monday-Friday
                    if ts.weekday() >= 5:
                        ts = ts - timedelta(days=2)
                        
                    amount = float(np.round(self.rng.uniform(120.0, 1800.0), 2))
                    self.transactions.append({
                        "transaction_id": "",
                        "timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
                        "user_id": u_id,
                        "merchant_id": random.choice(self.merchants),
                        "amount": amount,
                        "payment_method": self.rng.choice(["UPI", "CREDIT_CARD"], p=[0.7, 0.3]),
                        "device_id": user["primary_device"],  # Distinct individual phones/laptops
                        "ip_address": shared_office_ip,      # Shared corporate IP
                        "beneficiary_id": "",
                        "location": office_loc,
                        "account_age_days": user["account_age_days"],
                        "user_avg_amount": user["user_avg_amount"],
                        "user_txn_count": user["user_txn_count"],
                        "user_risk_score_prior": user["user_risk_score_prior"],
                        "is_fraud": 0,
                        "ring_id": "",
                        "network_group_id": group_id,
                        "network_group_type": config.LOOKALIKE_OFFICE,
                        "archetype": config.ARCHETYPE_LEGIT_LOOKALIKE
                    })

        # 3. Cyber Café / Public Terminals
        for _ in range(config.NUM_LEGITIMATE_CAFES):
            group_id = self._get_next_network_group_id()
            shared_cafe_ip = self._generate_ip_address()
            terminal_devices = [random.choice(self.devices) for _ in range(3)]
            cafe_loc = self.rng.choice(config.LOCATIONS)
            
            cafe_size = int(self.rng.integers(8, 16))
            cafe_users = [
                self._create_user(is_mule=False, home_location=cafe_loc)
                for _ in range(cafe_size)
            ]
            
            for u_id in cafe_users:
                user = self.users[u_id]
                for _ in range(int(self.rng.integers(1, 4))):
                    ts = self._sample_timestamp(hour_distribution="diurnal")
                    dev = random.choice(terminal_devices)
                    amount = float(np.round(self.rng.uniform(80.0, 3500.0), 2))
                    self.transactions.append({
                        "transaction_id": "",
                        "timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
                        "user_id": u_id,
                        "merchant_id": random.choice(self.merchants),
                        "amount": amount,
                        "payment_method": "NET_BANKING" if self.rng.random() < 0.4 else "UPI",
                        "device_id": dev,
                        "ip_address": shared_cafe_ip,
                        "beneficiary_id": "",
                        "location": cafe_loc,
                        "account_age_days": user["account_age_days"],
                        "user_avg_amount": user["user_avg_amount"],
                        "user_txn_count": user["user_txn_count"],
                        "user_risk_score_prior": user["user_risk_score_prior"],
                        "is_fraud": 0,
                        "ring_id": "",
                        "network_group_id": group_id,
                        "network_group_type": config.LOOKALIKE_CAFE,
                        "archetype": config.ARCHETYPE_LEGIT_LOOKALIKE
                    })

        # 4. Trusted Shared Beneficiary (e.g. Society Maintenance / School)
        for _ in range(config.NUM_LEGITIMATE_HIGH_VOL_MERCHANTS):
            group_id = self._get_next_network_group_id()
            trusted_ben = random.choice(self.beneficiaries)
            ben_loc = self.rng.choice(config.LOCATIONS)
            
            payer_count = int(self.rng.integers(10, 25))
            payers = [self._create_user(is_mule=False, home_location=ben_loc) for _ in range(payer_count)]
            
            for u_id in payers:
                user = self.users[u_id]
                # Regular recurring payment (e.g. monthly dues)
                for month_idx in range(int(max(1, self.total_days // 30))):
                    day_offset = month_idx * 30 + int(self.rng.integers(1, 5))
                    ts = self.start_dt + timedelta(
                        days=min(self.total_days - 1, day_offset),
                        hours=int(self.rng.integers(10, 18)),
                        minutes=int(self.rng.integers(0, 59))
                    )
                    amount = float(np.round(self.rng.uniform(2500.0, 7500.0), 2))
                    self.transactions.append({
                        "transaction_id": "",
                        "timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
                        "user_id": u_id,
                        "merchant_id": "",
                        "amount": amount,
                        "payment_method": "UPI" if self.rng.random() < 0.6 else "NET_BANKING",
                        "device_id": user["primary_device"],
                        "ip_address": user["home_ip"],
                        "beneficiary_id": trusted_ben,
                        "location": ben_loc,
                        "account_age_days": user["account_age_days"],
                        "user_avg_amount": user["user_avg_amount"],
                        "user_txn_count": user["user_txn_count"],
                        "user_risk_score_prior": user["user_risk_score_prior"],
                        "is_fraud": 0,
                        "ring_id": "",
                        "network_group_id": group_id,
                        "network_group_type": config.LOOKALIKE_MERCHANT,
                        "archetype": config.ARCHETYPE_LEGIT_LOOKALIKE
                    })

    # -------------------------------------------------------------------------
    # Scenario 3: Fraud Rings (6 Archetypes)
    # -------------------------------------------------------------------------
    def generate_shared_device_rings(self):
        """
        Archetype 1: Shared-device ring.
        A fraudster uses 1-2 rooted/emulator devices to control multiple mule accounts.
        """
        for _ in range(config.NUM_SHARED_DEVICE_RINGS):
            ring_id = self._get_next_ring_id()
            ring_device = random.choice(self.devices)
            backup_device = random.choice(self.devices) if self.rng.random() < 0.3 else ring_device
            loc = self.rng.choice(config.LOCATIONS, p=config.LOCATION_WEIGHTS)
            
            ring_size = int(self.rng.integers(4, 9))
            mule_users = [
                self._create_user(
                    is_mule=True, 
                    primary_device=ring_device, 
                    home_location=loc
                )
                for _ in range(ring_size)
            ]
            
            # Active window of 2 to 6 days
            start_day = int(self.rng.integers(2, self.total_days - 7))
            window_days = int(self.rng.integers(2, 6))
            
            # Shared target beneficiaries or merchants
            target_bens = [random.choice(self.beneficiaries) for _ in range(2)]
            
            for u_id in mule_users:
                user = self.users[u_id]
                # 2 to 5 transactions per mule
                for _ in range(int(self.rng.integers(2, 6))):
                    day = start_day + int(self.rng.integers(0, window_days))
                    ts = self.start_dt + timedelta(
                        days=day,
                        hours=int(self.rng.integers(9, 23)),
                        minutes=int(self.rng.integers(0, 59)),
                        seconds=int(self.rng.integers(0, 59))
                    )
                    # Amount designed to look plausible and blend naturally with legitimate transactions
                    amount = float(np.round(user["user_avg_amount"] * self.rng.lognormal(0.1, 0.45), 2))
                    dev = backup_device if self.rng.random() < 0.25 else ring_device
                    ip = self._generate_ip_address()
                    ben = random.choice(target_bens)
                    
                    self.transactions.append({
                        "transaction_id": "",
                        "timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
                        "user_id": u_id,
                        "merchant_id": "",
                        "amount": max(50.0, amount),
                        "payment_method": self.rng.choice(["UPI", "NET_BANKING", "DEBIT_CARD"], p=[0.7, 0.2, 0.1]),
                        "device_id": dev,
                        "ip_address": ip,
                        "beneficiary_id": ben,
                        "location": loc,
                        "account_age_days": user["account_age_days"],
                        "user_avg_amount": user["user_avg_amount"],
                        "user_txn_count": user["user_txn_count"],
                        "user_risk_score_prior": user["user_risk_score_prior"],
                        "is_fraud": 1,
                        "ring_id": ring_id,
                        "network_group_id": "",
                        "network_group_type": "none",
                        "archetype": config.ARCHETYPE_SHARED_DEVICE
                    })

    def generate_shared_ip_rings(self):
        """
        Archetype 2: Shared-IP ring.
        Coordinated syndicate routing transactions through a shared VPN/proxy IP.
        """
        for _ in range(config.NUM_SHARED_IP_RINGS):
            ring_id = self._get_next_ring_id()
            shared_proxy_ip = self._generate_ip_address()
            loc = self.rng.choice(config.LOCATIONS, p=config.LOCATION_WEIGHTS)
            
            ring_size = int(self.rng.integers(5, 11))
            mule_users = [
                self._create_user(is_mule=True, home_ip=shared_proxy_ip, home_location=loc)
                for _ in range(ring_size)
            ]
            
            start_day = int(self.rng.integers(2, self.total_days - 6))
            window_days = int(self.rng.integers(2, 5))
            
            for u_id in mule_users:
                user = self.users[u_id]
                for _ in range(int(self.rng.integers(2, 5))):
                    day = start_day + int(self.rng.integers(0, window_days))
                    ts = self.start_dt + timedelta(
                        days=day,
                        hours=int(self.rng.integers(11, 23)),
                        minutes=int(self.rng.integers(0, 59)),
                        seconds=int(self.rng.integers(0, 59))
                    )
                    amount = float(np.round(user["user_avg_amount"] * self.rng.lognormal(0.1, 0.45), 2))
                    is_merch = self.rng.random() < 0.35
                    
                    self.transactions.append({
                        "transaction_id": "",
                        "timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
                        "user_id": u_id,
                        "merchant_id": random.choice(self.merchants) if is_merch else "",
                        "amount": max(50.0, amount),
                        "payment_method": self.rng.choice(config.PAYMENT_METHODS, p=config.PAYMENT_METHOD_WEIGHTS),
                        "device_id": user["primary_device"],  # Distinct device fingerprints
                        "ip_address": shared_proxy_ip,        # Shared network nexus
                        "beneficiary_id": "" if is_merch else random.choice(self.beneficiaries),
                        "location": loc,
                        "account_age_days": user["account_age_days"],
                        "user_avg_amount": user["user_avg_amount"],
                        "user_txn_count": user["user_txn_count"],
                        "user_risk_score_prior": user["user_risk_score_prior"],
                        "is_fraud": 1,
                        "ring_id": ring_id,
                        "network_group_id": "",
                        "network_group_type": "none",
                        "archetype": config.ARCHETYPE_SHARED_IP
                    })

    def generate_beneficiary_centered_rings(self):
        """
        Archetype 3: Beneficiary-centered ring (Money mule funnel).
        Multiple disparate accounts funnelling funds into a single collector beneficiary.
        """
        for _ in range(config.NUM_BENEFICIARY_RINGS):
            ring_id = self._get_next_ring_id()
            collector_ben = random.choice(self.beneficiaries)
            
            ring_size = int(self.rng.integers(6, 14))
            mule_users = [
                self._create_user(is_mule=True)
                for _ in range(ring_size)
            ]
            
            start_day = int(self.rng.integers(3, self.total_days - 8))
            window_days = int(self.rng.integers(3, 7))
            
            for u_id in mule_users:
                user = self.users[u_id]
                for _ in range(int(self.rng.integers(1, 4))):
                    day = start_day + int(self.rng.integers(0, window_days))
                    ts = self.start_dt + timedelta(
                        days=day,
                        hours=int(self.rng.integers(8, 22)),
                        minutes=int(self.rng.integers(0, 59)),
                        seconds=int(self.rng.integers(0, 59))
                    )
                    # Structured amounts just below round numbers
                    struct_base = self.rng.choice([490, 990, 1490, 1980, 2450, 4900, 9800])
                    amount = float(np.round(struct_base + self.rng.uniform(-30, 30), 2))
                    
                    self.transactions.append({
                        "transaction_id": "",
                        "timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
                        "user_id": u_id,
                        "merchant_id": "",
                        "amount": max(50.0, amount),
                        "payment_method": self.rng.choice(["UPI", "NET_BANKING"], p=[0.75, 0.25]),
                        "device_id": user["primary_device"],
                        "ip_address": user["home_ip"],
                        "beneficiary_id": collector_ben,   # Single funnel endpoint
                        "location": user["home_location"],
                        "account_age_days": user["account_age_days"],
                        "user_avg_amount": user["user_avg_amount"],
                        "user_txn_count": user["user_txn_count"],
                        "user_risk_score_prior": user["user_risk_score_prior"],
                        "is_fraud": 1,
                        "ring_id": ring_id,
                        "network_group_id": "",
                        "network_group_type": "none",
                        "archetype": config.ARCHETYPE_BENEFICIARY_RING
                    })

    def generate_coordinated_burst_rings(self):
        """
        Archetype 4: Coordinated transaction burst.
        A cluster of accounts executing synchronized transactions in a narrow 15-45 minute window.
        """
        for _ in range(config.NUM_COORDINATED_BURST_RINGS):
            ring_id = self._get_next_ring_id()
            ring_size = int(self.rng.integers(5, 9))
            mule_users = [self._create_user(is_mule=True) for _ in range(ring_size)]
            
            # Specific burst day and start time
            burst_day = int(self.rng.integers(1, self.total_days - 1))
            burst_hour = int(self.rng.integers(10, 21))
            burst_min = int(self.rng.integers(0, 30))
            burst_start = self.start_dt + timedelta(days=burst_day, hours=burst_hour, minutes=burst_min)
            
            # Common target or small group of targets
            target_merchants = [random.choice(self.merchants) for _ in range(2)]
            
            for u_id in mule_users:
                user = self.users[u_id]
                # High velocity: 3-5 txns in a 25-minute window
                for seq in range(int(self.rng.integers(3, 6))):
                    ts_offset_sec = int(self.rng.integers(seq * 200, (seq + 1) * 350))
                    ts = burst_start + timedelta(seconds=ts_offset_sec)
                    amount = float(np.round(user["user_avg_amount"] * self.rng.lognormal(0.0, 0.4), 2))
                    
                    self.transactions.append({
                        "transaction_id": "",
                        "timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
                        "user_id": u_id,
                        "merchant_id": random.choice(target_merchants),
                        "amount": max(50.0, amount),
                        "payment_method": self.rng.choice(["UPI", "CREDIT_CARD", "WALLET"], p=[0.6, 0.25, 0.15]),
                        "device_id": user["primary_device"],
                        "ip_address": user["home_ip"],
                        "beneficiary_id": "",
                        "location": user["home_location"],
                        "account_age_days": user["account_age_days"],
                        "user_avg_amount": user["user_avg_amount"],
                        "user_txn_count": user["user_txn_count"],
                        "user_risk_score_prior": user["user_risk_score_prior"],
                        "is_fraud": 1,
                        "ring_id": ring_id,
                        "network_group_id": "",
                        "network_group_type": "none",
                        "archetype": config.ARCHETYPE_COORDINATED_BURST
                    })

    def generate_multi_hop_rings(self):
        """
        Archetype 5: Multi-hop connected ring.
        Users linked via overlapping pairs of entities (e.g. U1-DevA-U2-IPB-U3-BenC-U4-DevD-U5).
        No single entity connects all members, but they form a connected component in the entity graph.
        """
        for _ in range(config.NUM_MULTI_HOP_RINGS):
            ring_id = self._get_next_ring_id()
            ring_size = int(self.rng.integers(6, 11))
            
            # Create user chain
            ring_users = [self._create_user(is_mule=True) for _ in range(ring_size)]
            
            start_day = int(self.rng.integers(3, self.total_days - 7))
            window_days = int(self.rng.integers(3, 6))
            
            # Create intermediate shared bridge entities between consecutive users
            bridges = []
            for i in range(ring_size - 1):
                bridge_type = i % 3
                if bridge_type == 0:
                    # Shared device between user i and user i+1
                    shared_entity = ("device", random.choice(self.devices))
                elif bridge_type == 1:
                    # Shared IP between user i and user i+1
                    shared_entity = ("ip", self._generate_ip_address())
                else:
                    # Shared Beneficiary between user i and user i+1
                    shared_entity = ("beneficiary", random.choice(self.beneficiaries))
                bridges.append(shared_entity)
                
            for idx, u_id in enumerate(ring_users):
                user = self.users[u_id]
                
                # Determine which shared entities apply to this user
                user_dev = user["primary_device"]
                user_ip = user["home_ip"]
                user_ben = ""
                
                # Check preceding bridge (idx-1)
                if idx > 0:
                    b_type, b_val = bridges[idx - 1]
                    if b_type == "device":
                        user_dev = b_val
                    elif b_type == "ip":
                        user_ip = b_val
                    elif b_type == "beneficiary":
                        user_ben = b_val
                        
                # Check succeeding bridge (idx)
                if idx < len(bridges):
                    b_type, b_val = bridges[idx]
                    if b_type == "device":
                        user_dev = b_val
                    elif b_type == "ip":
                        user_ip = b_val
                    elif b_type == "beneficiary":
                        user_ben = b_val
                        
                for _ in range(int(self.rng.integers(2, 5))):
                    day = start_day + int(self.rng.integers(0, window_days))
                    ts = self.start_dt + timedelta(
                        days=day,
                        hours=int(self.rng.integers(10, 22)),
                        minutes=int(self.rng.integers(0, 59)),
                        seconds=int(self.rng.integers(0, 59))
                    )
                    amount = float(np.round(user["user_avg_amount"] * self.rng.lognormal(0.05, 0.45), 2))
                    
                    self.transactions.append({
                        "transaction_id": "",
                        "timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
                        "user_id": u_id,
                        "merchant_id": "" if user_ben else random.choice(self.merchants),
                        "amount": max(50.0, amount),
                        "payment_method": self.rng.choice(["UPI", "NET_BANKING", "CREDIT_CARD"], p=[0.6, 0.25, 0.15]),
                        "device_id": user_dev,
                        "ip_address": user_ip,
                        "beneficiary_id": user_ben if user_ben else (random.choice(self.beneficiaries) if self.rng.random() < 0.5 else ""),
                        "location": user["home_location"],
                        "account_age_days": user["account_age_days"],
                        "user_avg_amount": user["user_avg_amount"],
                        "user_txn_count": user["user_txn_count"],
                        "user_risk_score_prior": user["user_risk_score_prior"],
                        "is_fraud": 1,
                        "ring_id": ring_id,
                        "network_group_id": "",
                        "network_group_type": "none",
                        "archetype": config.ARCHETYPE_MULTI_HOP
                    })

    def generate_risky_expansion_rings(self):
        """
        Archetype 6: Expansion around previously risky entities.
        A flagged anchor entity with high prior risk connects to newly onboarded mule accounts.
        """
        for _ in range(config.NUM_RISKY_EXPANSION_RINGS):
            ring_id = self._get_next_ring_id()
            
            # Anchor user with high prior risk
            anchor_user_id = self._create_user(
                is_mule=True, 
                account_age_days=int(self.rng.integers(180, 500)),
                prior_risk=float(np.round(self.rng.uniform(65.0, 92.0), 1))
            )
            anchor_user = self.users[anchor_user_id]
            
            # 3-6 fresh mule accounts sharing anchor's device, IP, or paying anchor's beneficiary
            shared_entity_type = self.rng.choice(["device", "ip", "beneficiary"])
            anchor_dev = anchor_user["primary_device"]
            anchor_ip = anchor_user["home_ip"]
            anchor_ben = random.choice(self.beneficiaries)
            
            mules = [
                self._create_user(
                    is_mule=True,
                    account_age_days=int(self.rng.integers(15, 90)),
                    prior_risk=float(np.round(self.rng.uniform(0.0, 10.0), 1)), # Look clean in isolation!
                    primary_device=anchor_dev if shared_entity_type == "device" else None,
                    home_ip=anchor_ip if shared_entity_type == "ip" else None
                )
                for _ in range(int(self.rng.integers(3, 7)))
            ]
            
            all_members = [anchor_user_id] + mules
            start_day = int(self.rng.integers(5, self.total_days - 6))
            window_days = int(self.rng.integers(2, 5))
            
            for u_id in all_members:
                user = self.users[u_id]
                for _ in range(int(self.rng.integers(2, 4))):
                    day = start_day + int(self.rng.integers(0, window_days))
                    ts = self.start_dt + timedelta(
                        days=day,
                        hours=int(self.rng.integers(9, 23)),
                        minutes=int(self.rng.integers(0, 59)),
                        seconds=int(self.rng.integers(0, 59))
                    )
                    amount = float(np.round(user["user_avg_amount"] * self.rng.lognormal(0.1, 0.45), 2))
                    ben = anchor_ben if shared_entity_type == "beneficiary" else random.choice(self.beneficiaries)
                    
                    self.transactions.append({
                        "transaction_id": "",
                        "timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
                        "user_id": u_id,
                        "merchant_id": "",
                        "amount": max(50.0, amount),
                        "payment_method": self.rng.choice(["UPI", "NET_BANKING"], p=[0.7, 0.3]),
                        "device_id": user["primary_device"],
                        "ip_address": user["home_ip"],
                        "beneficiary_id": ben,
                        "location": user["home_location"],
                        "account_age_days": user["account_age_days"],
                        "user_avg_amount": user["user_avg_amount"],
                        "user_txn_count": user["user_txn_count"],
                        "user_risk_score_prior": user["user_risk_score_prior"],
                        "is_fraud": 1,
                        "ring_id": ring_id,
                        "network_group_id": "",
                        "network_group_type": "none",
                        "archetype": config.ARCHETYPE_RISKY_EXPANSION
                    })

    # -------------------------------------------------------------------------
    # Scenario 4: Individual Fraud (Account takeover, stolen credentials)
    # -------------------------------------------------------------------------
    def generate_individual_fraud(self):
        """
        Generates non-ring individual fraud (e.g. Account Takeover, sudden uncharacteristic velocity).
        """
        for _ in range(config.NUM_INDIVIDUAL_FRAUD_USERS):
            # Victim user who normally has low risk
            u_id = self._create_user(is_mule=False, prior_risk=float(np.round(self.rng.uniform(0.0, 10.0), 1)))
            user = self.users[u_id]
            
            # Fraud event: Sudden uncharacteristic spike at late night from a new device/IP
            fraud_dev = random.choice(self.devices)
            fraud_ip = self._generate_ip_address()
            fraud_loc = self.rng.choice([loc for loc in config.LOCATIONS if loc != user["home_location"]])
            
            ts = self._sample_timestamp(hour_distribution="night_heavy")
            # Unusually large amount compared to baseline average
            amount = float(np.round(user["user_avg_amount"] * self.rng.uniform(6.0, 15.0), 2))
            amount = min(amount, 85000.0)
            
            self.transactions.append({
                "transaction_id": "",
                "timestamp": ts.strftime("%Y-%m-%d %H:%M:%S"),
                "user_id": u_id,
                "merchant_id": random.choice(self.merchants) if self.rng.random() < 0.5 else "",
                "amount": amount,
                "payment_method": self.rng.choice(["CREDIT_CARD", "NET_BANKING", "UPI"], p=[0.5, 0.3, 0.2]),
                "device_id": fraud_dev,
                "ip_address": fraud_ip,
                "beneficiary_id": random.choice(self.beneficiaries) if self.rng.random() < 0.5 else "",
                "location": fraud_loc,
                "account_age_days": user["account_age_days"],
                "user_avg_amount": user["user_avg_amount"],
                "user_txn_count": user["user_txn_count"],
                "user_risk_score_prior": user["user_risk_score_prior"],
                "is_fraud": 1,
                "ring_id": "",
                "network_group_id": "",
                "network_group_type": "none",
                "archetype": config.ARCHETYPE_INDIVIDUAL_FRAUD
            })

    # -------------------------------------------------------------------------
    # Pipeline Orchestration
    # -------------------------------------------------------------------------
    def generate_all(self, target_total: int = config.TARGET_TOTAL_TRANSACTIONS) -> pd.DataFrame:
        """Runs full generation pipeline, sorts chronologically, and assigns clean IDs."""
        print("Initializing entity pools...")
        self.initialize_pools()
        
        print("Generating fraud rings (6 archetypes)...")
        self.generate_shared_device_rings()
        self.generate_shared_ip_rings()
        self.generate_beneficiary_centered_rings()
        self.generate_coordinated_burst_rings()
        self.generate_multi_hop_rings()
        self.generate_risky_expansion_rings()
        
        print("Generating individual fraud cases...")
        self.generate_individual_fraud()
        
        current_fraud_txns = len(self.transactions)
        print(f"Generated {current_fraud_txns} fraud transactions.")
        
        print("Generating legitimate look-alike clusters...")
        self.generate_legitimate_lookalikes()
        current_txns = len(self.transactions)
        lookalike_txns = current_txns - current_fraud_txns
        print(f"Generated {lookalike_txns} look-alike transactions.")
        
        # Calculate remaining standard legitimate transactions to reach target
        remaining_legit = max(1000, target_total - len(self.transactions))
        print(f"Generating {remaining_legit} standard legitimate transactions...")
        self.generate_standard_legitimate(num_transactions=remaining_legit)
        
        # Convert to DataFrame
        df = pd.DataFrame(self.transactions)
        
        # Sort chronologically by timestamp
        print("Sorting transactions chronologically...")
        df["dt"] = pd.to_datetime(df["timestamp"])
        df = df.sort_values("dt").reset_index(drop=True)
        df = df.drop(columns=["dt"])
        
        # Assign strictly sequential, non-leaking transaction IDs
        df["transaction_id"] = [f"TXN_{i+1:08d}" for i in range(len(df))]
        
        # Reorder columns cleanly
        col_order = [
            "transaction_id",
            "timestamp",
            "user_id",
            "merchant_id",
            "amount",
            "payment_method",
            "device_id",
            "ip_address",
            "beneficiary_id",
            "location",
            "account_age_days",
            "user_avg_amount",
            "user_txn_count",
            "user_risk_score_prior",
            "is_fraud",
            "ring_id",
            "network_group_id",
            "network_group_type",
            "archetype"
        ]
        df = df[col_order]
        print(f"Dataset generation complete. Total records: {len(df):,}")
        return df


def generate_and_save_data(output_path: Optional[str] = None, seed: int = config.DEFAULT_RANDOM_SEED) -> pd.DataFrame:
    """Convenience function to generate and save synthetic payment dataset."""
    save_path = output_path or str(config.OUTPUT_FILE)
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    
    generator = SyntheticDataGenerator(seed=seed)
    df = generator.generate_all()
    df.to_csv(save_path, index=False)
    print(f"Saved dataset to {save_path}")
    return df


if __name__ == "__main__":
    generate_and_save_data()
