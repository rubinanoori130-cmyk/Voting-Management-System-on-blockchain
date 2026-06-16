# Voting Management System on a Simple Blockchain

A menu-driven Python console app where every vote is recorded as a **Block** on an immutable linked chain.

---

## Features

| Menu | Action |
|------|--------|
| 1 | Add Candidate *(admin)* |
| 2 | Add Voter *(admin)* |
| 3 | Cast Vote |
| 4 | Print Blockchain *(all blocks + live vote tally)* |
| 5 | Validate Chain *(integrity check)* |
| 0 | Exit |

### Validation & Rules
- **No duplicate** Voter IDs or Candidate IDs.
- **No double-voting** — each voter can cast exactly one vote.
- **Chain integrity** — every block stores its own SHA-256 hash and the hash of the previous block.

---

## How the Blockchain Works

```
Genesis Block (index 0)
  previous_hash = "000…000"
  hash = SHA-256(block data)

Block 1 (first vote)
  previous_hash = Genesis.hash
  transactions  = [ { voter, candidate, timestamp } ]
  hash = SHA-256(block data)

Block 2 (second vote)
  previous_hash = Block1.hash
  …
```

Tampering with any block invalidates its hash **and** breaks the link to every subsequent block, which **Validate Chain** detects immediately.

---

## Requirements

- Python **3.10+**  
- No third-party packages — only the standard library (`hashlib`, `json`, `time`, `dataclasses`).

---

## Setup & Run

```bash
# Clone the repo
git clone https://github.com/<your-username>/voting-blockchain.git
cd voting-blockchain

# Run directly — no pip install needed
python main.py
```

---

## Project Structure

```
voting-blockchain/
├── main.py           # Entire application
├── requirements.txt  # (empty – stdlib only)
└── README.md
```

---

## Sample Session

```
  1 → Add Candidate  →  ID: C1, Name: Alice
  1 → Add Candidate  →  ID: C2, Name: Bob
  2 → Add Voter      →  ID: V1, Name: Charlie
  2 → Add Voter      →  ID: V2, Name: Diana
  3 → Cast Vote      →  Voter: V1 → Candidate: C1
  3 → Cast Vote      →  Voter: V2 → Candidate: C2
  4 → Print Blockchain → shows 3 blocks (genesis + 2 votes) + tally
  5 → Validate Chain → ✅ Chain is valid
```

---

## License

MIT
