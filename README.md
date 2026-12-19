# BlockPot

A fake server that lets hackers in, on purpose.

Most security tools try to keep attackers out. BlockPot gives them a pretend SSH server, writes down everything they type, works out how dangerous it looks, and stores the record on a blockchain so the evidence can't be quietly edited later.

## How it works

1. **The trap.** [Cowrie](https://github.com/cowrie/cowrie), an SSH honeypot, plays the fake server and logs every session.
2. **The reading.** A small TensorFlow model labels each command safe, suspicious or malicious. spaCy and a set of rules guess the intent and give a risk score.
3. **The evidence.** A smart contract stores each record on Ethereum's Sepolia test network.
4. **The live view.** Logs stream to a dashboard as they happen.

| Folder | What is inside |
|---|---|
| `backend/` | Node.js server: follows the Cowrie log, writes to the contract, streams to the dashboard |
| `backend/blockchain/` | Solidity contract and Hardhat deploy script |
| `retro-honeypot/` | React dashboard and the fake "old admin" pages |
| `ai_model/`, `command_monitor.py` | Command classifier and intent rules |
| `run_blockpot.py`, `web_interface.py` | Python monitor with its own web page |
| `data/` | 362 labelled shell commands used for training |

## Run it

You need Node.js, Python 3, a running Cowrie, and Linux or macOS (the backend uses `tail`).

```bash
# 1. Contract
cd backend
cp .env.example .env            # fill in your own values
cd blockchain && npm install
cp ../.env .env
npx hardhat run scripts/deploy.js --network sepolia
# put the printed address in backend/.env as CONTRACT_ADDRESS

# 2. Backend
cd .. && npm install && node index.js

# 3. Dashboard, in another terminal
cd ../retro-honeypot && npm install && npm run dev
```

Python monitor:

```bash
pip install flask flask-socketio watchdog tensorflow scikit-learn pandas spacy
python -m spacy download en_core_web_sm
python run_blockpot.py --log-file /path/to/cowrie.json
```

## Read this before you run it

- **This is a student project, not a finished security product.**
- **Run the honeypot on a separate machine or VM.** You are inviting strangers in. Don't do that at home, so to speak.
- **The dashboards have no real login.** They listen on `127.0.0.1` only. Keep it that way, or put them behind something that checks who is visiting. The "adminaccess" password in the React app is part of the bait.
- **Use a throwaway wallet** that only holds test ETH, and never commit `.env`.
- **A blockchain never forgets.** Attacker IPs and the passwords they try are written to a public network and can't be removed.
- **The model is small.** It learned from 362 commands, so treat its labels as a hint.

## Team

Built by [Anand Bobba](https://github.com/anandbobba) and [Guna Teja](https://github.com/GunaTeja777).
