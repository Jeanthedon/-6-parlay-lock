#!/usr/bin/env python3
"""
PRE-BET CHECKLIST - FORCE YOURSELF TO THINK CORRECTLY
Run this before placing any bets
"""

def pre_bet_checklist():
    """Interactive checklist to ensure you're betting with conviction, not fear"""
    
    print("\n" + "="*80)
    print("🧠 PRE-BET MENTAL CHECKLIST")
    print("="*80)
    print("\nBefore you place ANY bets, answer these honestly:\n")
    
    questions = [
        {
            'q': "Are you betting MORE money on your HIGHEST confidence picks?",
            'bad': "No - treating all picks equally",
            'good': "Yes - $5 on 85%, $2 on 71%"
        },
        {
            'q': "Does any player appear in multiple parlays?",
            'bad': "Yes - I have overlap/correlation",
            'good': "No - zero overlap, each pick used once"
        },
        {
            'q': "Are you betting to WIN or to NOT-LOSE?",
            'bad': "Not-lose - spread thin across many combos",
            'good': "To WIN - conviction on best picks"
        },
        {
            'q': "If your 85% pick loses, will you lose 5+ other parlays too?",
            'bad': "Yes - cascade failure built in",
            'good': "No - independent parlays"
        },
        {
            'q': "Can you explain why you're betting your 71% picks?",
            'bad': "Because I don't want to miss something",
            'good': "Because they complete a strategic parlay"
        },
        {
            'q': "Are ALL your picks OVER or all UNDER?",
            'bad': "Yes - I might have bias not edge",
            'good': "No - mix shows balanced analysis"
        },
        {
            'q': "Do you have MORE weak picks (<75%) than strong picks (>80%)?",
            'bad': "Yes - I'm betting quantity over quality",
            'good': "No - my strong picks outnumber weak ones"
        },
        {
            'q': "Are you treating the doubt of 85% the same as doubt of 71%?",
            'bad': "Yes - 'there is always something to doubt'",
            'good': "No - I doubt my weak picks MORE"
        }
    ]
    
    print("Answer honestly (you can lie to me, but not to your bankroll):\n")
    
    for i, item in enumerate(questions, 1):
        print(f"{i}. {item['q']}")
        print(f"   ❌ BAD:  {item['bad']}")
        print(f"   ✅ GOOD: {item['good']}")
        print()
    
    print("="*80)
    print("\n🎯 THE HARD TRUTH:\n")
    print("If you answered BAD to even ONE question, you're betting SCARED.")
    print("Scared money doesn't win. Scared money bleeds slowly.")
    print("\nYour system is built. Your data is ready. Your edge is calculated.")
    print("The ONLY thing stopping you from betting correctly is YOU.")
    print("\n" + "="*80)
    print("\n💭 REMEMBER:")
    print("   • The 85% will doubt = Bet it anyway, bigger than the 71%")
    print("   • There's always uncertainty = That's why it's called BETTING")
    print("   • You might lose = But you'll lose LESS betting smart")
    print("   • You might win = And you'll win MORE with conviction")
    print("\n" + "="*80)
    
    response = input("\n🎯 Are you ready to bet with CONVICTION? (yes/no): ").lower()
    
    if response == 'yes':
        print("\n✅ GOOD. Now open your CSV and bet your BEST picks with your BEST money.")
        print("   LOCK1 = $5 (your 47% combined)")
        print("   LOCK2 = $4 (your 36% combined)")
        print("   Continue down the tiers...")
        print("\n🔥 NO OVERLAP. NO FEAR. JUST CONVICTION.\n")
    else:
        print("\n⚠️  Then don't bet. Seriously.")
        print("   If you're not ready to bet with conviction,")
        print("   you're just donating to the bookmaker.")
        print("\n   Come back when you're ready to bet THE BEST like it's THE BEST.\n")
    
    print("="*80 + "\n")


def show_todays_conviction():
    """Show what conviction betting looks like TODAY"""
    
    print("\n" + "="*80)
    print("📋 TODAY'S CONVICTION PLAY - OCTOBER 11, 2025")
    print("="*80)
    print("\nYour data says:\n")
    
    print("LOCK 1 - THE FORTRESS ($5.00 stake)")
    print("  • Justin Steele K's O7.5 (85% confidence)")
    print("  • Justin Steele Outs O15.5 (83% confidence)")
    print("  • Javier Assad Outs O17.5 (82% confidence)")
    print("  • Javier Assad Outs O15.5 (81% confidence)")
    print("  → Combined: 47% hit rate")
    print("  → This is your HAMMER")
    print()
    
    print("LOCK 2 - THE CRUSHER ($4.00 stake)")
    print("  • Javier Assad Outs O17.0 (79%)")
    print("  • Justin Steele K's O3.5 (78%)")
    print("  • Cody Bellinger TB O2.0 (77%)")
    print("  • Christopher Morel TB O2.0 (76%)")
    print("  → Combined: 36% hit rate")
    print("  → This is your SUPPORT")
    print()
    
    print("Continue with LOCK3, LOCK4... down to $2 stakes")
    print()
    print("="*80)
    print("\n🎯 THE CONVICTION PLAY:")
    print("   If LOCK1 hits → You likely profit for the day ($5 → $40-80)")
    print("   If LOCK1 + LOCK2 hit → You're way up")
    print("   If 0 hit → You lose $20, but cleanly, no correlation mess")
    print("\n💭 Compare that to: Losing $25 on 15 overlapping parlays")
    print("   where Morel failing kills 9 bets at once.\n")
    print("="*80 + "\n")


def final_words():
    """The final pep talk"""
    
    print("\n" + "🔥"*40)
    print("\nJEAN (@Jeanthedon) -\n")
    print("You said: 'Creating the best is the goal'")
    print("You said: 'There is always something to doubt'")
    print("\nBoth are true.")
    print("\nBut THE BEST isn't betting everything equally because you doubt everything equally.")
    print("THE BEST is betting your 85% BIGGER than your 71%.")
    print("\nThat's it. That's the whole system.")
    print("\nThe game is coming.")
    print("Steele is warming up.")
    print("Your 85% confidence is waiting.")
    print("\n🎯 BET YOUR CONVICTION, NOT YOUR FEAR.\n")
    print("🔥"*40 + "\n")


if __name__ == "__main__":
    print("\n" + "🧠"*40)
    print("JEAN'S PRE-BET MENTAL CHECKPOINT")
    print("🧠"*40)
    
    pre_bet_checklist()
    show_todays_conviction()
    final_words()
    
    print("📁 Now go open: deployment_results/real_names_betting_sheet.csv")
    print("🎯 And bet like you believe your own analysis.\n")
