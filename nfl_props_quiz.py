#!/usr/bin/env python3
"""
NFL Player Props Quiz - Training Tool for Confidence Calibration
Interactive quiz to test and improve prop prediction skills
"""

import json
import random
from datetime import datetime
from typing import List, Dict, Tuple

class NFLPropsQuiz:
    def __init__(self):
        self.questions = self._load_questions()
        self.current_question = 0
        self.answers = []
        self.quiz_started = False
        
    def _load_questions(self) -> List[Dict]:
        """Load 100 NFL player prop questions"""
        return [
            {"player": "Patrick Mahomes", "stat": "Passing Yards", "line": 275.5, "correct": "over"},
            {"player": "Josh Allen", "stat": "Passing Yards", "line": 265.5, "correct": "over"},
            {"player": "Lamar Jackson", "stat": "Rushing Yards", "line": 65.5, "correct": "over"},
            {"player": "Joe Burrow", "stat": "Passing TDs", "line": 1.5, "correct": "over"},
            {"player": "Jalen Hurts", "stat": "Rushing Yards", "line": 45.5, "correct": "over"},
            {"player": "Justin Herbert", "stat": "Passing Yards", "line": 255.5, "correct": "over"},
            {"player": "Dak Prescott", "stat": "Passing Yards", "line": 260.5, "correct": "over"},
            {"player": "Tua Tagovailoa", "stat": "Passing Yards", "line": 245.5, "correct": "over"},
            {"player": "Brock Purdy", "stat": "Passing TDs", "line": 1.5, "correct": "over"},
            {"player": "Jared Goff", "stat": "Passing Yards", "line": 240.5, "correct": "over"},
            {"player": "Christian McCaffrey", "stat": "Rushing Yards", "line": 85.5, "correct": "over"},
            {"player": "Tyreek Hill", "stat": "Receiving Yards", "line": 85.5, "correct": "over"},
            {"player": "CeeDee Lamb", "stat": "Receiving Yards", "line": 80.5, "correct": "over"},
            {"player": "Amon-Ra St. Brown", "stat": "Receptions", "line": 6.5, "correct": "over"},
            {"player": "Travis Kelce", "stat": "Receiving Yards", "line": 65.5, "correct": "over"},
            {"player": "Stefon Diggs", "stat": "Receiving Yards", "line": 70.5, "correct": "over"},
            {"player": "Justin Jefferson", "stat": "Receiving Yards", "line": 75.5, "correct": "over"},
            {"player": "Davante Adams", "stat": "Receptions", "line": 6.5, "correct": "over"},
            {"player": "A.J. Brown", "stat": "Receiving Yards", "line": 75.5, "correct": "over"},
            {"player": "Derrick Henry", "stat": "Rushing Yards", "line": 75.5, "correct": "over"},
            {"player": "Saquon Barkley", "stat": "Rushing Yards", "line": 70.5, "correct": "over"},
            {"player": "Josh Jacobs", "stat": "Rushing Yards", "line": 65.5, "correct": "over"},
            {"player": "Tony Pollard", "stat": "Rushing Yards", "line": 60.5, "correct": "under"},
            {"player": "Nick Chubb", "stat": "Rushing Yards", "line": 75.5, "correct": "under"},
            {"player": "Breece Hall", "stat": "Rushing Yards", "line": 65.5, "correct": "over"},
            {"player": "Jonathan Taylor", "stat": "Rushing Yards", "line": 70.5, "correct": "under"},
            {"player": "Travis Etienne", "stat": "Rushing Yards", "line": 60.5, "correct": "over"},
            {"player": "Kenneth Walker III", "stat": "Rushing Yards", "line": 65.5, "correct": "under"},
            {"player": "Alvin Kamara", "stat": "Rushing Yards", "line": 55.5, "correct": "over"},
            {"player": "Najee Harris", "stat": "Rushing Yards", "line": 60.5, "correct": "under"},
            {"player": "Cooper Kupp", "stat": "Receiving Yards", "line": 75.5, "correct": "under"},
            {"player": "Garrett Wilson", "stat": "Receiving Yards", "line": 65.5, "correct": "over"},
            {"player": "Chris Olave", "stat": "Receiving Yards", "line": 65.5, "correct": "over"},
            {"player": "DeVonta Smith", "stat": "Receiving Yards", "line": 60.5, "correct": "over"},
            {"player": "Jaylen Waddle", "stat": "Receptions", "line": 5.5, "correct": "over"},
            {"player": "DK Metcalf", "stat": "Receiving Yards", "line": 65.5, "correct": "under"},
            {"player": "Calvin Ridley", "stat": "Receiving Yards", "line": 60.5, "correct": "over"},
            {"player": "Amari Cooper", "stat": "Receiving Yards", "line": 60.5, "correct": "over"},
            {"player": "Mike Evans", "stat": "Receiving Yards", "line": 65.5, "correct": "over"},
            {"player": "Keenan Allen", "stat": "Receptions", "line": 5.5, "correct": "over"},
            {"player": "DJ Moore", "stat": "Receiving Yards", "line": 60.5, "correct": "over"},
            {"player": "Terry McLaurin", "stat": "Receiving Yards", "line": 60.5, "correct": "over"},
            {"player": "George Kittle", "stat": "Receiving Yards", "line": 55.5, "correct": "over"},
            {"player": "Mark Andrews", "stat": "Receiving Yards", "line": 50.5, "correct": "over"},
            {"player": "T.J. Hockenson", "stat": "Receptions", "line": 5.5, "correct": "under"},
            {"player": "Dallas Goedert", "stat": "Receiving Yards", "line": 50.5, "correct": "over"},
            {"player": "Kyle Pitts", "stat": "Receiving Yards", "line": 45.5, "correct": "over"},
            {"player": "Evan Engram", "stat": "Receptions", "line": 5.5, "correct": "over"},
            {"player": "Sam LaPorta", "stat": "Receiving Yards", "line": 50.5, "correct": "over"},
            {"player": "David Njoku", "stat": "Receiving Yards", "line": 45.5, "correct": "over"},
            {"player": "C.J. Stroud", "stat": "Passing Yards", "line": 250.5, "correct": "over"},
            {"player": "Jordan Love", "stat": "Passing Yards", "line": 245.5, "correct": "over"},
            {"player": "Baker Mayfield", "stat": "Passing TDs", "line": 1.5, "correct": "over"},
            {"player": "Kirk Cousins", "stat": "Passing Yards", "line": 240.5, "correct": "over"},
            {"player": "Trevor Lawrence", "stat": "Passing Yards", "line": 235.5, "correct": "over"},
            {"player": "Matthew Stafford", "stat": "Passing Yards", "line": 230.5, "correct": "over"},
            {"player": "Geno Smith", "stat": "Passing Yards", "line": 225.5, "correct": "over"},
            {"player": "Russell Wilson", "stat": "Passing Yards", "line": 220.5, "correct": "under"},
            {"player": "Deshaun Watson", "stat": "Passing Yards", "line": 215.5, "correct": "under"},
            {"player": "Aaron Rodgers", "stat": "Passing Yards", "line": 225.5, "correct": "under"},
            {"player": "Kyler Murray", "stat": "Rushing Yards", "line": 35.5, "correct": "over"},
            {"player": "Anthony Richardson", "stat": "Rushing Yards", "line": 40.5, "correct": "over"},
            {"player": "Justin Fields", "stat": "Rushing Yards", "line": 50.5, "correct": "over"},
            {"player": "Daniel Jones", "stat": "Rushing Yards", "line": 30.5, "correct": "over"},
            {"player": "Bryce Young", "stat": "Passing Yards", "line": 200.5, "correct": "over"},
            {"player": "Puka Nacua", "stat": "Receiving Yards", "line": 70.5, "correct": "over"},
            {"player": "Zay Flowers", "stat": "Receiving Yards", "line": 55.5, "correct": "over"},
            {"player": "Rashee Rice", "stat": "Receiving Yards", "line": 55.5, "correct": "over"},
            {"player": "Jordan Addison", "stat": "Receiving Yards", "line": 50.5, "correct": "over"},
            {"player": "Tank Dell", "stat": "Receiving Yards", "line": 50.5, "correct": "over"},
            {"player": "Jakobi Meyers", "stat": "Receptions", "line": 5.5, "correct": "over"},
            {"player": "Courtland Sutton", "stat": "Receiving Yards", "line": 55.5, "correct": "over"},
            {"player": "Diontae Johnson", "stat": "Receptions", "line": 5.5, "correct": "over"},
            {"player": "Brandon Aiyuk", "stat": "Receiving Yards", "line": 65.5, "correct": "over"},
            {"player": "Deebo Samuel", "stat": "Receiving Yards", "line": 60.5, "correct": "over"},
            {"player": "Christian Kirk", "stat": "Receiving Yards", "line": 50.5, "correct": "over"},
            {"player": "Michael Pittman Jr", "stat": "Receiving Yards", "line": 60.5, "correct": "over"},
            {"player": "Drake London", "stat": "Receiving Yards", "line": 55.5, "correct": "over"},
            {"player": "Jaxon Smith-Njigba", "stat": "Receiving Yards", "line": 55.5, "correct": "over"},
            {"player": "Tyler Lockett", "stat": "Receiving Yards", "line": 50.5, "correct": "under"},
            {"player": "Marquise Brown", "stat": "Receiving Yards", "line": 50.5, "correct": "under"},
            {"player": "Deebo Samuel", "stat": "Rushing Yards", "line": 15.5, "correct": "under"},
            {"player": "James Cook", "stat": "Rushing Yards", "line": 60.5, "correct": "over"},
            {"player": "Rachaad White", "stat": "Rushing Yards", "line": 60.5, "correct": "over"},
            {"player": "Isiah Pacheco", "stat": "Rushing Yards", "line": 65.5, "correct": "over"},
            {"player": "De'Von Achane", "stat": "Rushing Yards", "line": 55.5, "correct": "over"},
            {"player": "Jahmyr Gibbs", "stat": "Rushing Yards", "line": 60.5, "correct": "over"},
            {"player": "David Montgomery", "stat": "Rushing Yards", "line": 50.5, "correct": "over"},
            {"player": "Rhamondre Stevenson", "stat": "Rushing Yards", "line": 55.5, "correct": "under"},
            {"player": "Javonte Williams", "stat": "Rushing Yards", "line": 45.5, "correct": "under"},
            {"player": "Kyren Williams", "stat": "Rushing Yards", "line": 65.5, "correct": "over"},
            {"player": "Zack Moss", "stat": "Rushing Yards", "line": 50.5, "correct": "under"},
            {"player": "Jerome Ford", "stat": "Rushing Yards", "line": 45.5, "correct": "over"},
            {"player": "Gus Edwards", "stat": "Rushing Yards", "line": 50.5, "correct": "under"},
            {"player": "Alexander Mattison", "stat": "Rushing Yards", "line": 45.5, "correct": "under"},
            {"player": "Dalton Kincaid", "stat": "Receiving Yards", "line": 45.5, "correct": "over"},
            {"player": "Jake Ferguson", "stat": "Receptions", "line": 4.5, "correct": "over"},
            {"player": "Cole Kmet", "stat": "Receiving Yards", "line": 40.5, "correct": "over"},
            {"player": "Chigoziem Okonkwo", "stat": "Receiving Yards", "line": 35.5, "correct": "over"}
        ]
    
    def start_quiz(self, randomize: bool = False):
        """Start the quiz"""
        self.quiz_started = True
        self.current_question = 0
        self.answers = []
        
        if randomize:
            random.shuffle(self.questions)
        
        print("\n" + "="*60)
        print("🏈 NFL PLAYER PROPS QUIZ")
        print("="*60)
        print("\n📊 Test your NFL betting knowledge!")
        print("You'll see 100 player props with a line.")
        print("Decide if the player will go OVER or UNDER that stat.\n")
        print("Includes: Passing yards, rushing yards, receiving yards,")
        print("          TDs, and receptions\n")
        input("Press ENTER to start...")
        
    def ask_question(self) -> bool:
        """Ask current question and get answer. Returns True if quiz continues."""
        if self.current_question >= len(self.questions):
            return False
            
        q = self.questions[self.current_question]
        progress = ((self.current_question + 1) / len(self.questions)) * 100
        
        print("\n" + "="*60)
        print(f"Question {self.current_question + 1} of {len(self.questions)} ({progress:.0f}% Complete)")
        print("="*60)
        print(f"\n🎯 Player: {q['player']}")
        print(f"📈 Stat: {q['stat']}")
        print(f"🔢 Line: {q['line']}")
        print("\nWill they go OVER or UNDER this line?")
        
        while True:
            answer = input("\n👉 Your answer (O/U): ").strip().lower()
            if answer in ['o', 'over', 'u', 'under']:
                choice = 'over' if answer in ['o', 'over'] else 'under'
                break
            print("❌ Invalid input. Enter 'O' for OVER or 'U' for UNDER")
        
        is_correct = choice == q['correct']
        self.answers.append({
            'question': self.current_question,
            'choice': choice,
            'is_correct': is_correct
        })
        
        # Immediate feedback
        if is_correct:
            print("✅ CORRECT!")
        else:
            print(f"❌ INCORRECT - Correct answer was {q['correct'].upper()}")
        
        self.current_question += 1
        return self.current_question < len(self.questions)
    
    def show_results(self):
        """Display quiz results"""
        score = sum(1 for a in self.answers if a['is_correct'])
        percentage = score  # Already out of 100
        
        # Determine grade
        if percentage >= 90:
            grade, grade_emoji = 'A', '🌟'
        elif percentage >= 80:
            grade, grade_emoji = 'B', '👍'
        elif percentage >= 70:
            grade, grade_emoji = 'C', '😐'
        elif percentage >= 60:
            grade, grade_emoji = 'D', '😕'
        else:
            grade, grade_emoji = 'F', '💀'
        
        print("\n" + "="*60)
        print("🎉 QUIZ COMPLETE!")
        print("="*60)
        print(f"\n{grade_emoji} Your Score: {score}/100 ({percentage}%)")
        print(f"📊 Grade: {grade}")
        print("\n" + "█" * int(percentage * 0.6) + "░" * (60 - int(percentage * 0.6)))
        
        # Breakdown by stat type
        self._show_breakdown()
        
        # Save results
        self._save_results(score, percentage, grade)
        
        # Review option
        print("\n" + "="*60)
        review = input("Review your answers? (y/n): ").strip().lower()
        if review == 'y':
            self._review_answers()
    
    def _show_breakdown(self):
        """Show performance breakdown by stat type"""
        stats = {}
        for answer in self.answers:
            q = self.questions[answer['question']]
            stat = q['stat']
            if stat not in stats:
                stats[stat] = {'correct': 0, 'total': 0}
            stats[stat]['total'] += 1
            if answer['is_correct']:
                stats[stat]['correct'] += 1
        
        print("\n📊 Performance by Stat Type:")
        print("-" * 60)
        for stat, data in sorted(stats.items()):
            pct = (data['correct'] / data['total'] * 100) if data['total'] > 0 else 0
            print(f"{stat:20} {data['correct']:3}/{data['total']:3} ({pct:5.1f}%)")
    
    def _review_answers(self):
        """Review all answers"""
        print("\n" + "="*60)
        print("📝 ANSWER REVIEW")
        print("="*60)
        
        for i, answer in enumerate(self.answers):
            q = self.questions[answer['question']]
            status = "✅" if answer['is_correct'] else "❌"
            
            print(f"\nQ{i+1}: {status} {q['player']} - {q['stat']} {q['line']}")
            print(f"   Your answer: {answer['choice'].upper()}", end="")
            if not answer['is_correct']:
                print(f" | Correct: {q['correct'].upper()}")
            else:
                print()
    
    def _save_results(self, score: int, percentage: int, grade: str):
        """Save quiz results to file"""
        result = {
            'timestamp': datetime.now().isoformat(),
            'score': score,
            'total': len(self.questions),
            'percentage': percentage,
            'grade': grade,
            'answers': self.answers
        }
        
        filename = f"data/quiz_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        try:
            with open(filename, 'w') as f:
                json.dump(result, f, indent=2)
            print(f"\n💾 Results saved to: {filename}")
        except Exception as e:
            print(f"\n⚠️  Could not save results: {e}")


def main():
    """Run the quiz"""
    quiz = NFLPropsQuiz()
    
    # Welcome screen
    quiz.start_quiz(randomize=True)
    
    # Run through questions
    while quiz.ask_question():
        pass
    
    # Show results
    quiz.show_results()
    
    print("\n" + "="*60)
    print("Thanks for playing! Use this to calibrate your prop intuition.")
    print("="*60 + "\n")


if __name__ == '__main__':
    main()
