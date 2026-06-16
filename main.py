"""
Voting Management System on a Simple Blockchain
================================================
Each vote is recorded as a transaction inside a Block.
The chain is linked by storing the previous block's hash.
"""

import hashlib
import json
import time
from dataclasses import dataclass, field, asdict
from typing import Optional


# ─────────────────────────────────────────────────────────────
#  Data Entities
# ─────────────────────────────────────────────────────────────

@dataclass
class Voter:
    voter_id: str
    name: str
    has_voted: bool = False


@dataclass
class Candidate:
    candidate_id: str
    name: str
    vote_count: int = 0


# ─────────────────────────────────────────────────────────────
#  Blockchain Core
# ─────────────────────────────────────────────────────────────

@dataclass
class Transaction:
    voter_id: str
    voter_name: str
    candidate_id: str
    candidate_name: str
    timestamp: float = field(default_factory=time.time)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class Block:
    index: int
    transactions: list
    previous_hash: str
    timestamp: float = field(default_factory=time.time)
    hash: str = ""

    def compute_hash(self) -> str:
        block_data = {
            "index": self.index,
            "transactions": self.transactions,
            "previous_hash": self.previous_hash,
            "timestamp": self.timestamp,
        }
        block_string = json.dumps(block_data, sort_keys=True)
        return hashlib.sha256(block_string.encode()).hexdigest()


class Blockchain:
    GENESIS_HASH = "0" * 64

    def __init__(self):
        self.chain: list[Block] = []
        self._create_genesis_block()

    # ── internal ──────────────────────────────────────────────

    def _create_genesis_block(self):
        genesis = Block(
            index=0,
            transactions=[],
            previous_hash=self.GENESIS_HASH,
        )
        genesis.hash = genesis.compute_hash()
        self.chain.append(genesis)

    @property
    def last_block(self) -> Block:
        return self.chain[-1]

    # ── public API ────────────────────────────────────────────

    def add_vote(self, transaction: Transaction) -> Block:
        """Wrap the transaction in a new block and append it."""
        block = Block(
            index=len(self.chain),
            transactions=[transaction.to_dict()],
            previous_hash=self.last_block.hash,
        )
        block.hash = block.compute_hash()
        self.chain.append(block)
        return block

    def is_valid(self) -> tuple[bool, str]:
        """
        Verify chain integrity:
          1. Each block's stored hash == its recomputed hash.
          2. Each block's previous_hash == the hash of the block before it.
        """
        for i in range(1, len(self.chain)):
            current  = self.chain[i]
            previous = self.chain[i - 1]

            if current.hash != current.compute_hash():
                return False, f"Block {i} has been tampered with (hash mismatch)."

            if current.previous_hash != previous.hash:
                return False, (
                    f"Block {i} is not linked correctly "
                    f"(previous_hash does not match Block {i - 1} hash)."
                )
        return True, "Chain is valid ✅"


# ─────────────────────────────────────────────────────────────
#  Application State
# ─────────────────────────────────────────────────────────────

blockchain  = Blockchain()
voters:     dict[str, Voter]     = {}   # voter_id  → Voter
candidates: dict[str, Candidate] = {}   # candidate_id → Candidate


# ─────────────────────────────────────────────────────────────
#  Menu Handlers
# ─────────────────────────────────────────────────────────────

def handle_add_candidate():
    print("\n── Add Candidate ──")
    cid  = input("  Candidate ID   : ").strip()
    name = input("  Candidate Name : ").strip()

    if not cid or not name:
        print("[!] ID and name cannot be empty.")
        return
    if cid in candidates:
        print(f"[!] Candidate ID '{cid}' already exists.")
        return

    candidates[cid] = Candidate(candidate_id=cid, name=name)
    print(f"[✓] Candidate '{name}' (ID: {cid}) added successfully.")


def handle_add_voter():
    print("\n── Add Voter ──")
    vid  = input("  Voter ID   : ").strip()
    name = input("  Voter Name : ").strip()

    if not vid or not name:
        print("[!] ID and name cannot be empty.")
        return
    if vid in voters:
        print(f"[!] Voter ID '{vid}' already exists.")
        return

    voters[vid] = Voter(voter_id=vid, name=name)
    print(f"[✓] Voter '{name}' (ID: {vid}) registered successfully.")


def handle_cast_vote():
    print("\n── Cast Vote ──")

    if not voters:
        print("[!] No voters registered yet.")
        return
    if not candidates:
        print("[!] No candidates registered yet.")
        return

    vid = input("  Enter your Voter ID     : ").strip()
    if vid not in voters:
        print(f"[!] Voter ID '{vid}' not found.")
        return

    voter = voters[vid]
    if voter.has_voted:
        print(f"[!] Voter '{voter.name}' has already cast a vote (double-voting not allowed).")
        return

    # Show available candidates
    print("\n  Available Candidates:")
    for c in candidates.values():
        print(f"    [{c.candidate_id}] {c.name}")

    cid = input("\n  Enter Candidate ID to vote for: ").strip()
    if cid not in candidates:
        print(f"[!] Candidate ID '{cid}' not found.")
        return

    candidate = candidates[cid]

    # Record on blockchain
    tx = Transaction(
        voter_id=voter.voter_id,
        voter_name=voter.name,
        candidate_id=candidate.candidate_id,
        candidate_name=candidate.name,
    )
    new_block = blockchain.add_vote(tx)

    # Update state
    voter.has_voted       = True
    candidate.vote_count += 1

    print(f"\n[✓] Vote cast successfully!")
    print(f"    Voter     : {voter.name}")
    print(f"    Candidate : {candidate.name}")
    print(f"    Block #   : {new_block.index}")
    print(f"    Hash      : {new_block.hash}")


def handle_print_blockchain():
    print("\n── Blockchain Contents ──")
    sep = "─" * 70

    for block in blockchain.chain:
        print(f"\n  {sep}")
        print(f"  Block #        : {block.index}")
        print(f"  Timestamp      : {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(block.timestamp))}")
        print(f"  Previous Hash  : {block.previous_hash}")
        print(f"  Hash           : {block.hash}")

        if block.index == 0:
            print(f"  Transactions   : [Genesis Block – no transactions]")
        else:
            for i, tx in enumerate(block.transactions, 1):
                print(f"  Transaction {i}  :")
                print(f"    Voter ID       : {tx['voter_id']}")
                print(f"    Voter Name     : {tx['voter_name']}")
                print(f"    Candidate ID   : {tx['candidate_id']}")
                print(f"    Candidate Name : {tx['candidate_name']}")
                print(f"    Vote Timestamp : {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(tx['timestamp']))}")

    print(f"\n  {sep}")
    print(f"  Total blocks in chain: {len(blockchain.chain)}")

    # Vote tally
    if candidates:
        print("\n  ── Vote Tally ──")
        sorted_candidates = sorted(candidates.values(), key=lambda c: c.vote_count, reverse=True)
        for c in sorted_candidates:
            bar = "█" * c.vote_count
            print(f"    {c.name:<20} {bar} ({c.vote_count} vote{'s' if c.vote_count != 1 else ''})")


def handle_validate_chain():
    print("\n── Validate Blockchain ──")
    valid, message = blockchain.is_valid()
    icon = "✅" if valid else "❌"
    print(f"\n  Result: {icon}  {message}")
    print(f"  Blocks checked: {len(blockchain.chain)}")


# ─────────────────────────────────────────────────────────────
#  Main Menu Loop
# ─────────────────────────────────────────────────────────────

MENU = """
╔══════════════════════════════════════════════════╗
║     Voting Management System on Blockchain       ║
╠══════════════════════════════════════════════════╣
║  1. Add Candidate                                ║
║  2. Add Voter                                    ║
║  3. Cast Vote                                    ║
║  4. Print Blockchain                             ║
║  5. Validate Chain                               ║
║  0. Exit                                         ║
╚══════════════════════════════════════════════════╝
"""

HANDLERS = {
    "1": handle_add_candidate,
    "2": handle_add_voter,
    "3": handle_cast_vote,
    "4": handle_print_blockchain,
    "5": handle_validate_chain,
}


def main():
    print("\nWelcome to the Blockchain Voting System!")
    while True:
        print(MENU)
        choice = input("Enter your choice: ").strip()

        if choice == "0":
            print("\nExiting… Goodbye! 👋\n")
            break
        elif choice in HANDLERS:
            HANDLERS[choice]()
        else:
            print("[!] Invalid choice. Please enter 0–5.")

        input("\nPress Enter to return to the main menu…")


if __name__ == "__main__":
    main()
