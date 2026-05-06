import requests
import time

# --- THE AGGRESSIVE SCANNER ---
START_BLOCK = 250000 
END_BLOCK = 480000   
MIN_LTC = 1.5        # Lowering to 1.5 to find more targets
STEP_SIZE = 100      # Check every 100th block (More thorough)
API_BASE = "https://api.blockcypher.com/v1/ltc/main"

def clean_scan():
    print(f"--- SCAN START: {START_BLOCK} TO {END_BLOCK} ---")
    
    for height in range(START_BLOCK, END_BLOCK, STEP_SIZE):
        try:
            # Print on a new line every time so Termux doesn't glitch
            print(f"[*] Scanning Block {height}...")
            
            r = requests.get(f"{API_BASE}/blocks/{height}", timeout=10)
            if r.status_code != 200: continue
            
            txids = r.json().get('txids', [])[:40] 

            for txid in txids:
                tx_r = requests.get(f"{API_BASE}/txs/{txid}", timeout=10)
                if tx_r.status_code != 200: continue
                
                for output in tx_r.json().get('outputs', []):
                    val = output.get('value', 0) / 100000000
                    addrs = output.get('addresses', [])
                    
                    if val >= MIN_LTC and addrs:
                        addr = addrs[0]
                        # Final balance check
                        addr_r = requests.get(f"{API_BASE}/addrs/{addr}/balance")
                        bal = addr_r.json().get('final_balance', 0) / 100000000
                        
                        if bal >= MIN_LTC:
                            print(f"\n[!!!] HIT: {addr} | {bal} LTC")
                            with open("speed_targets.txt", "a") as f:
                                f.write(addr + "\n")
            
            # API breathing room
            time.sleep(1.5) 
            
        except Exception as e:
            print(f"Connection lost, retrying...")
            time.sleep(5)

if __name__ == "__main__":
    clean_scan()

