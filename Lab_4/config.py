SEED = 2137
BASE_EXPERIMENTS = 10
MAX_ROUNDS = 100
PAYOFF_TOLERANCE = 1e-9

ATTACK_STRATEGIES = {
    "A1": "Brute force",
    "A2": "ARP spoofing / MITM",
    "A3": "Denial of Service (DoS)",
    "A4": "Wykorzystanie podatności oprogramowania (Exploit)",
    "A5": "Ransomware",
}
DEFENSE_STRATEGIES = {
    "D1": "Firewall i filtrowanie ruchu",
    "D2": "Segmentacja sieci VLAN + ACL",
    "D3": "Hardening i aktualizacje systemu",
    "D4": "Suricata w trybie IPS",
    "D5": "Uwierzytelnianie wieloskładnikowe (MFA)",
}
ATTACK_IDS = tuple(ATTACK_STRATEGIES)
DEFENSE_IDS = tuple(DEFENSE_STRATEGIES)

ATTACK_COST_RANGES = (
    (5, 15),
    (10, 25),
    (15, 30),
    (25, 45),
    (35, 60),
)
DEFENSE_COST_RANGES = (
    (10, 20),
    (20, 35),
    (15, 30),
    (30, 50),
    (15, 25),
)
VALUE_RANGE = (100, 200)
GAIN_RANGE = (80, 150)

PROBABILITY_LEVELS = {
    1: (0.05, 0.20),
    2: (0.20, 0.40),
    3: (0.40, 0.60),
    4: (0.60, 0.80),
    5: (0.80, 0.95),
}
PROBABILITY_LEVEL_MATRIX = (
    (2, 2, 2, 2, 1),
    (4, 1, 4, 3, 5),
    (2, 3, 4, 2, 5),
    (3, 3, 1, 2, 4),
    (3, 2, 2, 3, 3),
)
