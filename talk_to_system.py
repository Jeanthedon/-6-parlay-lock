#!/usr/bin/env python3
"""
TALK TO YOUR SYSTEM - Conversational Betting Interface
Type "what's hittin today NFL" and get your 6 parlay locks
"""

import os
import sys
import pandas as pd
from dotenv import load_dotenv
from datetime import datetime

# Import your core system
from optimized_6_parlay_system import OptimizedSixParlaySystem

# Import local modules
from core_nlp import parse_intent
from core_style import tone_wrap
from core_memory import load_memory, save_memory, log_result
from typing import Any, Dict, List
from parlay_builder import Leg
import parlay_builder
from live_data_providers import LivePropsAggregator

def normalize_league(league_str: str) -> str:
    """Normalize league input"""
    if not league_str:
        return "NFL"
    
    league_map = {
        'mlb': 'MLB', 'baseball': 'MLB',
        'nfl': 'NFL', 'football': 'NFL',
        'nba': 'NBA', 'basketball': 'NBA',
        'nhl': 'NHL', 'hockey': 'NHL'
    }
    return league_map.get(league_str.lower(), league_str.upper())

def get_bankroll_status() -> Dict[str, Any]:
    """Get current bankroll info"""
    memory = load_memory()
    bankroll = memory.get('bankroll', 1500.0)
    wins = memory.get('total_wins', 0)
    losses = memory.get('total_losses', 0)
    
    return {
        'bankroll': bankroll,
        'wins': wins,
        'losses': losses,
        'record': f"{wins}W-{losses}L"
    }

def format_6_parlays_response(parlays: List[Dict[str, Any]]) -> str:
    """Format 6 parlays in your voice"""
    lines: List[str] = []
    lines.append("\n" + "🔒"*50)
    lines.append("YOUR 6 PARLAY LOCKS ARE READY")
    lines.append("🔒"*50)
    
    total_stake = sum(p['stake'] for p in parlays)
    lines.append(f"\n💰 Total Investment: ${total_stake:.2f}")
    lines.append(f"📊 Zero Overlap | Confidence-Weighted Stakes\n")
    
    for i, parlay in enumerate(parlays, 1):
        lines.append(f"\n{'='*60}")
        lines.append(f"🎯 LOCK {i}: {parlay['parlay_name']}")
        lines.append(f"{'='*60}")
        lines.append(f"Stake: ${parlay['stake']:.2f} | Hit Rate: {parlay['combined_probability']}%")
        lines.append("")
        
        for j, play in enumerate(parlay['plays'], 1):
            conf_str = str(play['confidence']).replace('%', '')
            pred = play.get('prediction', 'OVER')
            lines.append(f"  {j}. {play['player']:<25} {play['market']:<15} {pred} {play['line']:<6} ({conf_str}%)")
        
        lines.append("")
    
    lines.append("\n" + "🔒"*50)
    lines.append("💡 REMEMBER YOUR PHILOSOPHY:")
    lines.append("   'Bet your 85% BIGGER than your 71%'")
    lines.append("   Lock 1 is your CONVICTION play. Lock 5-6 are VALUE.")
    lines.append("🔒"*50 + "\n")
    
    return "\n".join(lines)

def help_text():
    """Show available commands"""
    return tone_wrap("""
🎯 COMMANDS:
  what's hittin today mlb       -> Generate 6 locks for MLB
  what's hittin nfl              -> Generate 6 locks for NFL
  build nfl parlays              -> Build EV-ranked NFL parlays (3-5 legs)
  pix6 / build pix6              -> Build 6-leg Anchor-Skill-Trigger parlay
  bankroll                       -> Show current bankroll status
  log win 250 / log loss 50      -> Record bet result
  kelly on / kelly off           -> Toggle Kelly sizing
  help                           -> Show this menu
  quit                           -> Exit💡 EXAMPLES:
  > what's hittin today
  > build me 6 locks for NBA
  > show me the plays for NFL
""")

def main():
    """Main conversational loop"""
    load_dotenv()
    
    # Initialize system
    system = OptimizedSixParlaySystem(total_bankroll=20.0)
    use_kelly = False
    
    print(tone_wrap("""
╔════════════════════════════════════════════════════════════╗
║     TALK TO YOUR SYSTEM - 6 PARLAY LOCK GENERATOR        ║
╚════════════════════════════════════════════════════════════╝

Yo. I'm locked in. What do you want to cook?
(Type 'help' for commands)
"""))
    
    while True:
        try:
            q = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nStay disciplined. Exiting.")
            break
        
        if not q:
            continue
        
        # Parse intent
        intent, slots = parse_intent(q)
        
        if intent == "quit":
            print(tone_wrap("Stay disciplined. Lock in your picks. Exiting."))
            break
        
        if intent == "help":
            print(help_text())
            continue
        
        if intent == "bankroll":
            br = get_bankroll_status()
            print(tone_wrap(f"""
💰 BANKROLL STATUS:
   Current: ${br['bankroll']:.2f}
   Record: {br['record']}
   Unit Size: ${system.base_unit:.2f} (5% of bankroll)
   Kelly Sizing: {'ON' if use_kelly else 'OFF'}
"""))
            continue
        
        if intent == "log_win":
            amt = float(slots.get("amount", 0))
            log_result("win", amt)
            print(tone_wrap(f"✅ Logged win: ${amt:.2f}. Nice work. Keep that discipline."))
            continue
        
        if intent == "log_loss":
            amt = float(slots.get("amount", 0))
            log_result("loss", amt)
            print(tone_wrap(f"📉 Logged loss: ${amt:.2f}. We learn. We adjust. Stay locked in."))
            continue
        
        # Toggle Kelly
        if "kelly on" in q.lower():
            use_kelly = True
            system.use_kelly_sizing = True
            print(tone_wrap("🎯 Kelly sizing ACTIVATED. Stakes now based on edge."))
            continue
        
        if "kelly off" in q.lower():
            use_kelly = False
            system.use_kelly_sizing = False
            print(tone_wrap("🎯 Kelly sizing DISABLED. Using fixed stakes."))
            continue
        
        # Build NFL EV parlays via parlay_builder
        if intent == "build_nfl_parlays":
            print(tone_wrap("\n🏈 Building EV-ranked NFL parlays (3-5 legs)..."))
            try:
                # Fetch NFL props via aggregator
                aggregator = LivePropsAggregator()
                df = aggregator.fetch_all_props("NFL")
                if df.empty:
                    print(tone_wrap("❌ No NFL props available (providers/CSV)."))
                    continue

                # Build legs using system's override engine
                system_local = OptimizedSixParlaySystem()
                legs = []
                for _, row in df.iterrows():
                    try:
                        # Basic field validation
                        player = row.get('player')
                        market = row.get('market')
                        line_val = row.get('line')
                        if not player or not market or line_val is None:
                            continue
                        market = str(market)
                        try:
                            line_f = float(line_val)
                        except Exception:
                            continue
                        player_data = {
                            'name': player,
                            'team': row.get('team', ''),
                            'game_id': row.get('game_id', ''),
                            'stadium': row.get('stadium', '')
                        }
                        override = system_local.override_engine.evaluate(
                            player=player_data,
                            prop_type=market,
                            line=line_f,
                            model_projection=float(row.get('projection', line_f)),
                            venice_confidence=float(row.get('confidence', 70.0))
                        )
                        if override == 'RED':
                            continue
                        # Determine trust tier using override engine trust list if available
                        try:
                            is_cert = system_local.override_engine._is_certified(player, market)  # type: ignore[attr-defined]
                        except Exception:
                            is_cert = False
                        trust_tier = 'CERTIFIED' if is_cert else 'PROVEN'
                        leg = Leg(
                            player=player,
                            team=row.get('team', ''),
                            game_id=row.get('game_id', ''),
                            prop_type=market,
                            side=str(row.get('prediction', 'OVER')).upper(),
                            line=line_f,
                            venice_conf=float(row.get('confidence', 70.0)),
                            model_projection=float(row.get('projection', line_f)),
                            edge=float(row.get('edge', 0.0)),
                            book_diff=float(row.get('book_diff', 0.0)),
                            override=override,
                            variance='medium',
                            trust_tier=trust_tier,
                            flags=tuple(),
                            stadium=row.get('stadium', ''),
                            opponent=row.get('opponent', '')
                        )
                        legs.append(leg)
                    except Exception as e:
                        # Skip malformed rows
                        continue

                if not legs:
                    print(tone_wrap("❌ No valid legs after override filtering."))
                    continue

                parlays_ev = parlay_builder.build_parlays(legs, parlay_sizes=[3,4,5], max_parlays=10, mode='auto')
                if not parlays_ev:
                    print(tone_wrap("❌ No parlays constructed (correlation/anchor rules)."))
                    continue

                # Save outputs similar to script
                os.makedirs('deployment_results', exist_ok=True)
                ts = datetime.now().strftime('%Y%m%d_%H%M%S')
                out_json = f"deployment_results/nfl_parlays_{ts}.json"
                out_txt = f"deployment_results/nfl_parlays_{ts}.txt"

                import json
                serializable = []
                for p in parlays_ev:
                    serializable.append({
                        'size': p['size'],
                        'type': p['type'],
                        'ev': p['ev'],
                        'avg_confidence': p['avg_confidence'],
                        'legs': [leg.__dict__ for leg in p['legs']]
                    })
                with open(out_json, 'w') as f:
                    json.dump({'parlays': serializable, 'generated_at': datetime.now().isoformat()}, f, indent=2)
                with open(out_txt, 'w') as f:
                    for i, p in enumerate(parlays_ev[:5], 1):
                        f.write(f"PARLAY #{i} - {p['type']} {p['size']}-LEG | EV: ${p['ev']:.2f} | Avg: {p['avg_confidence']:.1f}%\n")
                        for j, leg in enumerate(p['legs'], 1):
                            f.write(f"  {j}. {leg.player} {leg.prop_type} {leg.side} {leg.line}\n")
                        f.write("\n")

                # Print concise summary to console
                print(tone_wrap(f"✅ Built {len(parlays_ev)} NFL parlays. Top 3:"))
                for i, p in enumerate(parlays_ev[:3], 1):
                    print(tone_wrap(f"  {i}) {p['type']} {p['size']}-LEG | EV ${p['ev']:.2f} | Avg {p['avg_confidence']:.1f}%"))
                print(tone_wrap(f"\n💾 Saved NFL parlays to:\n   - {out_json}\n   - {out_txt}"))

            except Exception as e:
                print(tone_wrap(f"❌ Error building NFL parlays: {e}"))
            continue

        # Build PIX6 parlay (Anchor-Skill-Trigger)
        if intent == "build_pix6":
            print(tone_wrap("\n🎯 Building PIX6 parlay (Anchor-Skill-Trigger)..."))
            try:
                from pix6_builder import build_pix6_parlay, add_tags_to_props, format_pix6_output
                from confidence_override_engine import ConfidenceOverrideEngine
                
                # Get league or default to NFL
                league = normalize_league(slots.get("league", "NFL"))
                
                # Load props
                csv_file = f"data/{league.lower()}_props.csv"
                if not os.path.exists(csv_file):
                    csv_file = "data/nfl_props.csv"  # Fallback
                
                df = pd.read_csv(csv_file)
                print(tone_wrap(f"✅ Loaded {len(df)} props from {csv_file}"))
                
                # Convert to dict format
                props = df.to_dict('records')
                
                # Initialize override engine
                override_engine = ConfidenceOverrideEngine()
                
                # Add strategic tags
                props_with_tags = add_tags_to_props(props, override_engine=override_engine)
                
                # Build pix6
                result = build_pix6_parlay(props_with_tags)
                
                if 'error' in result:
                    print(tone_wrap(f"❌ {result['error']}"))
                    continue
                
                # Display result
                output = format_pix6_output(result)
                print(output)
                
                # Save to file
                os.makedirs('deployment_results', exist_ok=True)
                ts = datetime.now().strftime('%Y%m%d_%H%M%S')
                out_file = f"deployment_results/pix6_parlay_{ts}.txt"
                with open(out_file, 'w') as f:
                    f.write(output)
                
                print(tone_wrap(f"\n💾 Saved PIX6 parlay to: {out_file}"))
                
            except Exception as e:
                print(tone_wrap(f"❌ Error building PIX6: {e}"))
                import traceback
                traceback.print_exc()
            continue

        # Main flow: Generate parlays
        if any(word in q.lower() for word in ['hittin', 'locks', 'plays', 'build', 'show', 'generate']):
            league = normalize_league(slots.get("league", "MLB"))
            use_live = "live" in q.lower()
            
            print(tone_wrap(f"\n🔄 Generating 6 locks for {league}..."))
            print(tone_wrap(f"   Data Source: {'Live API' if use_live else 'CSV'}"))
            print(tone_wrap(f"   Stake Mode: {'Kelly (edge-based)' if use_kelly else 'Fixed'}"))
            
            try:
                # Load data
                if use_live:
                    print(tone_wrap(f"\n📡 Fetching live {league} props..."))
                    aggregator = LivePropsAggregator()
                    df = aggregator.fetch_all_props(league)
                    
                    if df.empty:
                        print(tone_wrap("❌ No live data available. Using existing CSV."))
                        df = system.load_data("deployment_results/sample_input.csv")
                else:
                    df = system.load_data("deployment_results/sample_input.csv")
                
                if df.empty:
                    print(tone_wrap("❌ No data loaded. Check your CSV or API keys."))
                    continue
                
                # Build parlays
                parlays = system.build_six_parlays(df)
                
                if not parlays:
                    print(tone_wrap("❌ Couldn't build parlays. Insufficient data."))
                    continue
                
                # Format and display
                response = format_6_parlays_response(parlays)
                print(response)
                
                # Save results
                csv_file, json_file, txt_file = system.save_results(parlays)
                print(tone_wrap(f"\n💾 Results saved:"))
                print(tone_wrap(f"   CSV: {csv_file}"))
                print(tone_wrap(f"   JSON: {json_file}"))
                print(tone_wrap(f"   Summary: {txt_file}"))
                
            except Exception as e:
                print(tone_wrap(f"❌ Error: {e}"))
                import traceback
                traceback.print_exc()
            
            continue
        
        # Fallback
        print(tone_wrap("❓ Didn't catch that. Try:"))
        print(tone_wrap("   'what's hittin today MLB'"))
        print(tone_wrap("   'help' for all commands"))

if __name__ == "__main__":
    main()
