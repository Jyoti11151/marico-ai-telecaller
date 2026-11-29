"""Interactive demo.  python run_demo.py R005            -> type retailer replies in the terminal
                    python run_demo.py R005 --sample    -> replay the brief's Part D dialogue
                    python run_demo.py --calllist       -> ranked outbound call list (who to call first)
Use the web voice UI (python server.py) for microphone/speaker mode."""
import sys
from marico_agent.data import Data
from marico_agent.agent import CallSession
from marico_agent.recommend import call_priority

def main():
    d = Data()
    if "--calllist" in sys.argv:
        print(call_priority(d).head(20).to_string(index=False)); return
    rid = next((a for a in sys.argv[1:] if a.startswith("R")), "R005")
    s = CallSession(d, rid); g = s.start()
    if g is None: print(f"[BLOCKED] {rid} is Do-Not-Call - not dialled."); return
    print("AI :", g)
    script = ["Haan bataiye. Parachute ka stock thoda kam hai.", "500 ml ke 15 aur 200 ml ke 10 de dijiye", "Haan, 10 litre bhej dena", "Haan, confirm kar dijiye"] if "--sample" in sys.argv else None
    while not s.ended:
        try: u = script.pop(0) if script else input("YOU: ")
        except (EOFError, IndexError): break
        if script is not None: print("YOU:", u)
        print("AI :", s.handle(u))
    import json; print(json.dumps(s.record(), indent=2, ensure_ascii=False))

if __name__ == "__main__": main()
